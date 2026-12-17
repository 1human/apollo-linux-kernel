# apollo-linux-kernel

面向小米 Redmi K30S Ultra / Mi 10T（`apollo`，SM8250 / Snapdragon 865）的 **LineageOS 24 + Linux 7.x 实验内核**。

## 目标

- 系统：LineageOS 24.0（Android 17）官方 apollon 版本
- 内核基线：`sm8250-7.3.0`（postmarketOS SM8250 主线 fork）
- 产物：`boot-los24-7x.img`
- 方式：保留 LOS24 官方 `boot.img` 的 ramdisk 和 cmdline，只替换 kernel 与 DTB
- 不做快充补丁，不修改 vendor 分区

## 重要限制

这是实验性组合，不能当成稳定日常内核：

1. LOS24 官方内核是 Linux 4.19，vendor 分区里的模块、HAL、camera/audio/Wi-Fi 相关闭源组件按 4.19 ABI 构建。
2. Linux 7.x 内核无法加载这些 4.19 vendor 模块，因此 camera、音频、指纹、NFC、传感器、Wi-Fi 等很可能失效。
3. 即使 `boot.img` 能启动到 Android，也不代表完整硬件功能可用。
4. 刷入前必须备份原 `boot.img`、`vbmeta.img` 和完整数据。

## 来源

- apollo 设备树与补丁：Clap404 的 [pmos-xiaomi-apollo](https://github.com/Clap404/pmos-xiaomi-apollo)
- SM8250 内核 fork：[postmarketOS SM8250 fork](https://gitlab.postmarketos.org/soc/qualcomm-sm8250/linux)
- LOS24 官方下载：[LineageOS apollon](https://download.lineageos.org/apollon)

## 构建

在 GitHub Actions 上推送即自动构建；也可在 Linux 环境执行：

```sh
bash ./scripts/build-kernel.sh
```

脚本会：

1. 拉取 `sm8250-7.3.0` 内核；
2. 应用 `patches/000*.patch`；
3. 复制 apollo DTS、面板驱动、调制解调器驱动；
4. 合并 `config-postmarketos-qcom-sm8250.aarch64` 和 `config-los24-android.fragment`；
5. 编译 `Image`、apollo DTB 和模块；
6. 生成 `Image.abl`（替换首字，规避小米 ABL 的 MZ magic 检查）；
7. 下载最新 LOS24 官方 `boot.img` 并校验 SHA-256；
8. 用 7.x `Image.abl` 和 apollo DTB 重打包为 `boot-los24-7x.img`。

默认给 cmdline 追加 `androidboot.selinux=permissive`。如需 enforcing：

```sh
CMDLINE_APPEND= bash ./scripts/build-kernel.sh
```

## 刷机

仅替换 `boot`：

```sh
fastboot --disable-verity --disable-verification flash vbmeta vbmeta.img
fastboot flash boot out/boot-los24-7x.img
fastboot reboot
```

不要刷入 `dtbo.img`；LOS24 的 dtbo 仍需保留。失败时刷回备份的 `boot.img` 和 `vbmeta.img`。

## GitHub Actions 免费额度

公开仓库标准 runner 分钟数免费；私有 Free 每月约 $12 计算额度（标准 Linux 约 2000 分钟）。
标准 Linux runner：4 vCPU / 16 GB RAM / 14 GB SSD；单 job 最长 6 小时；artifact 500 MB；cache 每仓库 10 GB。
Release 单文件上限 2 GiB；Git LFS 免费 10 GiB 存储 + 10 GiB/月流量。

## 许可

内核代码遵循 GPL-2.0-only；本仓库脚本和文档采用 GPL-2.0-only，除非单个文件另有声明。
