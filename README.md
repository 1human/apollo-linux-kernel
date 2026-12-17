# apollo-linux-kernel

面向小米 Redmi K30S Ultra / Mi 10T（`apollo`，SM8250 / Snapdragon 865）的近主线 Linux 内核移植工作区。

## 当前目标

- 默认内核基线：`sm8250-7.3.0`（postmarketOS SM8250 主线 fork 的最新可用标签）
- 为什么不用裸主线：Clap404 的 apollo 补丁依赖 SM8250 fork 中尚未完全上游化的 SoC 设备树与驱动；kernel.org 的 7.3.9 仍缺 `arch/arm64/boot/dts/qcom/sm8250.dtsi`。该 fork 的 7.3.0 标签是可获得的最新 7.3 系列基线。
- 本仓库当前包含从既有 apollo 主线移植中提取的补丁、设备树、驱动、内核配置，以及用于 GitHub Actions 编译的脚本。
- **状态：移植中**。补丁来源基于 `linux-postmarketos-qcom-sm8250` 的 `7.2.0_git20261010` 分支；在 `sm8250-7.3.0` 上的编译与实机启动尚未验证通过，不能直接当日常固件使用。

## 来源与致谢

- 设备树、补丁、配置：Clap404 的 [pmos-xiaomi-apollo](https://github.com/Clap404/pmos-xiaomi-apollo)（AI 辅助完成、作者声明不会上游）
- 另一套 apollo 主线内核分支：[royka1/linux](https://gitlab.postmarketos.org/royka1/linux) 的 `apollo-7.1`
- SM8250 SoC 主线化：[postmarketOS SM8250 fork](https://gitlab.postmarketos.org/soc/qualcomm-sm8250/linux)
- 设备状态参考：[postmarketOS wiki: xiaomi-apollo](https://wiki.postmarketos.org/wiki/Xiaomi_Mi_10T_Pro_(xiaomi-apollopro))

上游移植已报告可用：显示、触摸、GPU、Wi-Fi、蓝牙、音频、电池、外部 SDX55M 调制解调器（LTE/5G、数据、短信、VoLTE）。
尚未可用：相机、硬件编解码、GPS、NFC、指纹、传感器、振动器、RTC。
这些状态属于来源分支，不代表本仓库在 `sm8250-7.3.0` 上已验证。

## 仓库结构

```text
patches/     apollo 板级/驱动补丁（0001-0008）
dts/         sm8250-xiaomi-apollo.dts 和 ABL 兼容设备树片段
driver/      需要复制进内核树的独立驱动源文件
config-postmarketos-qcom-sm8250.aarch64  来自来源移植的内核配置
scripts/     应用补丁、编译内核、产出制品的脚本
.github/workflows/   GitHub Actions 编译流程
```

## 本地或 CI 编译

需要 Linux 环境、clang/lld、flex、bison、libssl-dev、libelf-dev、bc、dtc 等。Windows 本机无交叉编译器且 WSL 被禁用时，请直接推送到 GitHub 由 Actions 编译。

```sh
bash ./scripts/build-kernel.sh
```

脚本会：

1. 拉取 postmarketOS SM8250 fork 的 `sm8250-7.3.0` 内核源码；
2. 按序应用 `patches/000*.patch`；
3. 复制 apollo 设备树、面板驱动和调制解调器驱动；
4. 使用 `config-postmarketos-qcom-sm8250.aarch64` 生成 `.config`；
5. 编译 `Image`、DTB 和模块；
6. 生成 `Image.abl`（替换首字为 nop，规避小米 ABL 对 MZ magic 的检查）及模块压缩包。

## GitHub Actions 与免费额度

公开仓库使用标准 GitHub 托管 runner 的运行分钟数免费；私有仓库 Free 套餐每月含 $12 计算额度（标准 Linux 约 2000 分钟）。
标准 Linux runner：4 vCPU / 16 GB RAM / 14 GB SSD；单个 job 最长 6 小时；artifact 存储 500 MB；cache 每仓库 10 GB。
Release 单文件上限 2 GiB；Git LFS 免费 10 GiB 存储 + 10 GiB/月流量。
内核 `Image`、DTB 和压缩模块通常可放进 artifact；完整 postmarketOS 根文件系统镜像大概率超过 500 MB，应放 Release 或外部存储，不要直接上传 artifact。

## 刷机前置条件

来源移植要求：已解锁 bootloader；手机上已有 Android ROM 提供 `super`、`recovery`、`dtbo`、`modem`、`bluetooth`、`persist` 分区；禁用 vbmeta 校验。
刷机步骤和固件复制逻辑见 `docs/FLASHING.md`（如存在）以及上文来源仓库 README。

## 许可

内核补丁与内核源码遵循 GPL-2.0-only；本仓库中脚本和文档采用 GPL-2.0-only，除非单个文件另有声明。
