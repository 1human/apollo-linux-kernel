# 刷机前说明

本仓库当前只提供内核编译流程，不提供完整 rootfs。来源移植（Clap404/pmos-xiaomi-apollo）以 postmarketOS 为系统，刷机步骤参考资料：

1. 解锁 bootloader。
2. 手机先保持一个可用的 Android ROM，不要擦除 `super`、`modem`、`bluetooth`、`persist`、`dtbo`、`recovery`。
3. 用 ROM 自带的 `vbmeta.img` 禁用校验：
   ```sh
   fastboot --disable-verity --disable-verification flash vbmeta vbmeta.img
   ```
4. 完整 postmarketOS 镜像需通过 pmbootstrap 构建，不能用本仓库的 Actions 产物直接替代。
5. 内核产物中的 `Image.abl` 仅解决小米 ABL 对首四字节 `MZ` 的检查；还需要匹配的 initramfs、DTB 和根文件系统才能启动。

## 风险

- 刷机前备份 EFS/IMEI 和校准分区。
- 本仓库尚未做实机启动验证，不要作为日常主力机固件。
- 调制解调器 EFS 文件是每台机器唯一的，永远不要上传或公开。
