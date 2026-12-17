# 刷机说明

本仓库产物是实验性的 `boot-los24-7x.img`，仅适用于已安装 LineageOS 24.0 官方 apollon 系统的设备。

## 刷入前

1. 解锁 bootloader。
2. 备份当前 `boot`、`vbmeta` 和用户数据。
3. 保持 LOS24 的 `super`、`vendor`、`dtbo`、`modem`、`bluetooth`、`persist` 不变。
4. 确认已安装与当前 ROM 匹配的 MIUI 14 / Android 12 固件。

## 刷入

```sh
fastboot --disable-verity --disable-verification flash vbmeta vbmeta.img
fastboot flash boot out/boot-los24-7x.img
fastboot reboot
```

不要刷 `dtbo.img`，不要擦除 `super`、`vendor`、`persist` 或 modem 分区。

## 失败恢复

```sh
fastboot flash boot boot.img.bak
fastboot flash vbmeta vbmeta.img.bak
fastboot reboot
```

## 风险

- Linux 7.x 无法加载 LOS24 的 4.19 vendor 模块，很多硬件功能会失效。
- 该镜像没有经过实机启动验证，不作为日常固件。
