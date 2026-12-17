# 状态

## 当前目标

LineageOS 24.0 + Linux 7.x 实验内核，不做快充修改。

## 已知限制

- LOS24 的 vendor 模块按 4.19 ABI 构建，7.x 内核不能加载；camera、音频、指纹、NFC、传感器、Wi-Fi 等功能很可能失效。
- 当前构建结果只证明内核和 boot.img 能被生成，不证明实机完整可用。
- 快充补丁未包含在本仓库中。

## 构建验证

- 8 个 apollo 内核补丁已在 `sm8250-7.3.0` 源码上通过 dry-run 和真实应用验证。
- CI 会下载并校验最新 LOS24 官方 `boot.img`，再替换 kernel 与 DTB。
- 编译状态以 GitHub Actions 最新运行为准。
