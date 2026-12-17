#!/usr/bin/env bash
# Build the apollo kernel against a chosen Linux tree.
set -euo pipefail

ROOT=$(cd "$(dirname "$0")/.." && pwd)
KERNEL_VERSION=${KERNEL_VERSION:-sm8250-7.3.0}
KERNEL_URL=${KERNEL_URL:-https://gitlab.postmarketos.org/soc/qualcomm-sm8250/linux.git}
WORK=${WORK:-$ROOT/.work}
SRC="$WORK/linux"
OUT="$ROOT/out"

apt_get() {
	if command -v sudo >/dev/null 2>&1; then sudo apt-get "$@"; else apt-get "$@"; fi
}

missing_tool=0
for tool in clang lld llvm-readelf llvm-nm llvm-objcopy flex bison; do
	command -v "$tool" >/dev/null 2>&1 || missing_tool=1
done
if [ "$missing_tool" -eq 1 ]; then
	apt_get update
	apt_get install -y clang lld llvm flex bison libssl-dev libelf-dev bc cpio rsync device-tree-compiler xz-utils zstd
fi

mkdir -p "$WORK" "$OUT"
if [ ! -d "$SRC/.git" ]; then
	git clone --depth 1 --branch "$KERNEL_VERSION" "$KERNEL_URL" "$SRC"
fi

cd "$SRC"
git checkout -q "$KERNEL_VERSION"

for patch in "$ROOT"/patches/000*.patch; do
	echo "Applying $(basename "$patch")"
	patch -p1 --batch --forward < "$patch"
done

cp "$ROOT"/dts/sm8250-xiaomi-apollo.dts "$ROOT"/dts/sm8250-xiaomi-apollo-abl.dtsi arch/arm64/boot/dts/qcom/
grep -q 'sm8250-xiaomi-apollo.dtb' arch/arm64/boot/dts/qcom/Makefile || 	echo 'dtb-$(CONFIG_ARCH_QCOM) += sm8250-xiaomi-apollo.dtb' >> arch/arm64/boot/dts/qcom/Makefile

cp "$ROOT"/driver/panel-novatek-nt36675.c drivers/gpu/drm/panel/
cp "$ROOT"/driver/sdx55m-pon.c drivers/soc/qcom/
cp "$ROOT"/driver/mhi_sahara.c drivers/bus/mhi/host/
grep -q 'sdx55m-pon.o' drivers/soc/qcom/Makefile || echo 'obj-m += sdx55m-pon.o' >> drivers/soc/qcom/Makefile
grep -q 'mhi_sahara.o' drivers/bus/mhi/host/Makefile || echo 'obj-m += mhi_sahara.o' >> drivers/bus/mhi/host/Makefile

cp "$ROOT"/config-postmarketos-qcom-sm8250.aarch64 .config
make ARCH=arm64 LLVM=1 olddefconfig
make -j"$(nproc)" ARCH=arm64 LLVM=1

rm -rf "$OUT"/*
install -Dm644 arch/arm64/boot/Image "$OUT/Image"
cp arch/arm64/boot/Image "$OUT/Image.abl"
printf '\x1f\x20\x03\xd5' | dd of="$OUT/Image.abl" bs=4 count=1 conv=notrunc status=none
find arch/arm64/boot/dts/qcom -name '*.dtb' -exec cp {} "$OUT"/ \;
INSTALL_MOD_PATH="$OUT/modules" make ARCH=arm64 LLVM=1 INSTALL_MOD_STRIP=1 modules_install
rm -f "$OUT"/modules/lib/modules/*/build "$OUT"/modules/lib/modules/*/source
tar -C "$OUT/modules" -czf "$OUT/modules.tar.gz" lib
rm -rf "$OUT/modules"

echo "Build artifacts in $OUT"
