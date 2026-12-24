# c526a

极路由 X（HiWiFi C526A）的 LEDE 固件构建配置。

固件默认集成并启用 [MaoFan 主题与家庭网络仪表盘](https://github.com/huladabang/luci-theme-maofan)，包含 `luci-theme-maofan`、`luci-app-maofan`、`maofan-data`、`maofan-stun` 和 `nlbwmon`，同时保留 Argon 及其配置插件作为备用主题。构建脚本会检查 ucode LuCI，避免在不兼容的旧版 Lua LEDE 上生成不可用的管理界面。

在 WSL2 Ubuntu 中运行 `bash build.sh`，或通过 GitHub Actions 的 `Build lede for HiWiFi C526A` 工作流构建。
