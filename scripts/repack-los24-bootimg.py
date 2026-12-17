#!/usr/bin/env python3
"""Repack an Android boot image while preserving its header and ramdisk.

The script is intentionally based on AOSP's unpack_bootimg.py field order and
supports boot image header versions 1 and 2.
"""

import argparse
from pathlib import Path
import struct

MAGIC = b"ANDROID!"
NAME_OFF = 48
CMDLINE_OFF = 64
SHA_OFF = 576
EXTRA_OFF = 608
RECOVERY_SIZE_OFF = 1632
RECOVERY_OFFSET_OFF = 1636
HEADER_SIZE_OFF = 1644
DTB_SIZE_OFF = 1648
DTB_ADDR_OFF = 1652


def align(value, page_size):
    return (value + page_size - 1) // page_size * page_size


def u32(data, offset):
    return struct.unpack_from("<I", data, offset)[0]


def u64(data, offset):
    return struct.unpack_from("<Q", data, offset)[0]


def put_u32(data, offset, value):
    struct.pack_into("<I", data, offset, value)


def put_u64(data, offset, value):
    struct.pack_into("<Q", data, offset, value)


def parse_boot_image(path):
    data = Path(path).read_bytes()
    if data[:8] != MAGIC:
        raise SystemExit(f"{path}: not an Android boot image")
    fields = struct.unpack_from("<10I", data, 8)
    info = {
        "kernel_size": fields[0],
        "kernel_addr": fields[1],
        "ramdisk_size": fields[2],
        "ramdisk_addr": fields[3],
        "second_size": fields[4],
        "second_addr": fields[5],
        "tags_addr": fields[6],
        "page_size": fields[7],
        "header_version": fields[8],
        "os_version": fields[9],
        "name": data[NAME_OFF:NAME_OFF + 16].rstrip(b"\0"),
        "cmdline": data[CMDLINE_OFF:CMDLINE_OFF + 512].rstrip(b"\0").decode("utf-8", "replace"),
        "sha": data[SHA_OFF:SHA_OFF + 32],
        "extra": data[EXTRA_OFF:EXTRA_OFF + 1024],
    }
    if info["header_version"] >= 1:
        info["recovery_dtbo_size"] = u32(data, RECOVERY_SIZE_OFF)
        info["recovery_dtbo_offset"] = u64(data, RECOVERY_OFFSET_OFF)
        info["header_size"] = u32(data, HEADER_SIZE_OFF)
    else:
        info["recovery_dtbo_size"] = 0
        info["recovery_dtbo_offset"] = 0
        info["header_size"] = 0
    if info["header_version"] >= 2:
        info["dtb_size"] = u32(data, DTB_SIZE_OFF)
        info["dtb_addr"] = u64(data, DTB_ADDR_OFF)
    else:
        info["dtb_size"] = 0
        info["dtb_addr"] = 0

    page = info["page_size"]
    kernel_off = page
    ramdisk_off = kernel_off + align(info["kernel_size"], page)
    second_off = ramdisk_off + align(info["ramdisk_size"], page)
    recovery_size = info["recovery_dtbo_size"]
    recovery_off = info["recovery_dtbo_offset"]
    dtb_off = second_off + align(info["second_size"], page) + align(recovery_size, page)

    def slice_at(offset, size):
        return data[offset:offset + size]

    info["kernel"] = slice_at(kernel_off, info["kernel_size"])
    info["ramdisk"] = slice_at(ramdisk_off, info["ramdisk_size"])
    info["second"] = slice_at(second_off, info["second_size"])
    info["recovery_dtbo"] = slice_at(recovery_off, recovery_size)
    info["dtb"] = slice_at(dtb_off, info["dtb_size"])
    return info


def write_padded(handle, data, page_size):
    handle.write(data)
    padding = (-len(data)) % page_size
    if padding:
        handle.write(b"\0" * padding)


def repack(info, kernel, ramdisk, dtb, cmdline_append, output):
    page = info["page_size"]
    header = bytearray(info["raw_header"])

    put_u32(header, 8, len(kernel))
    put_u32(header, 16, len(ramdisk))
    put_u32(header, 24, len(info["second"]))
    if info["header_version"] >= 1:
        put_u32(header, RECOVERY_SIZE_OFF, len(info["recovery_dtbo"]))
        if info["recovery_dtbo"]:
            recovery_off = page + align(len(kernel), page) + align(len(ramdisk), page) + align(len(info["second"]), page)
            put_u64(header, RECOVERY_OFFSET_OFF, recovery_off)
        else:
            put_u64(header, RECOVERY_OFFSET_OFF, 0)
    if info["header_version"] >= 2:
        put_u32(header, DTB_SIZE_OFF, len(dtb))
        put_u64(header, DTB_ADDR_OFF, info["dtb_addr"])

    if cmdline_append:
        cmdline = (info["cmdline"] + " " + cmdline_append).strip()
        encoded = cmdline.encode("utf-8")[:511]
        header[CMDLINE_OFF:CMDLINE_OFF + 512] = encoded.ljust(512, b"\0")

    with open(output, "wb") as out:
        out.write(header.ljust(page, b"\0"))
        write_padded(out, kernel, page)
        write_padded(out, ramdisk, page)
        write_padded(out, info["second"], page)
        write_padded(out, info["recovery_dtbo"], page)
        write_padded(out, dtb, page)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--stock", required=True, help="stock LOS24 boot.img")
    parser.add_argument("--kernel", help="replacement kernel Image")
    parser.add_argument("--ramdisk", help="optional replacement ramdisk")
    parser.add_argument("--dtb", help="replacement DTB")
    parser.add_argument("--cmdline-append", default="", help="text appended to stock cmdline")
    parser.add_argument("--output", required=True)
    parser.add_argument("--verify", action="store_true", help="repack stock components and compare to stock")
    args = parser.parse_args()

    info = parse_boot_image(args.stock)
    info["raw_header"] = Path(args.stock).read_bytes()[:info["page_size"]]
    kernel = Path(args.kernel).read_bytes() if args.kernel else info["kernel"]
    ramdisk = Path(args.ramdisk).read_bytes() if args.ramdisk else info["ramdisk"]
    dtb = Path(args.dtb).read_bytes() if args.dtb else info["dtb"]

    repack(info, kernel, ramdisk, dtb, args.cmdline_append, args.output)

    if args.verify:
        original = Path(args.stock).read_bytes()
        rebuilt = Path(args.output).read_bytes()
        if original != rebuilt:
            raise SystemExit("verify failed: rebuilt boot.img differs from stock")
        print(f"verify OK: {args.output}")
    else:
        print(f"wrote {args.output}")
        print(f"  kernel: {len(kernel)} bytes")
        print(f"  ramdisk: {len(ramdisk)} bytes")
        print(f"  dtb: {len(dtb)} bytes")
        print(f"  cmdline: {(info['cmdline'] + ' ' + args.cmdline_append).strip()}")


if __name__ == "__main__":
    main()
