# HiWiFi C526A LEDE 固件

面向极路由 X（HiWiFi C526A）的 LEDE 固件构建工程。项目自动写入设备支持、无线校准数据和网络配置，并集成 MaoFan、Argon、iStore 及常用网络插件。可以直接通过 GitHub Actions 在线编译，也可以在 WSL2 Ubuntu 中本地构建。

## 功能特点

- **完整设备支持**：自动添加 C526A 的 DTS、网络端口、MAC 地址、IPQ4019 无线校准数据及 MT7615 相关修复。
- **MaoFan 默认界面**：集成 MaoFan 主题、家庭网络仪表盘、数据后端和 STUN NAT 探测工具。
- **保留 Argon**：同时编译 Argon 及其配置插件，可在 LuCI 中切换主题。
- **简体中文界面**：LuCI 与 iStore 默认使用简体中文，并处理 iStore 在新版 LuCI 下的翻译兼容问题。
- **常用网络组件**：集成 iStore、Passwall、OpenClash、`nlbwmon` 流量统计等软件。
- **自动构建检查**：编译前检查设备、ucode LuCI、核心软件包和中文语言包，缺少必要组件时停止构建。
- **两种编译方式**：支持 GitHub Actions 和 WSL2 Ubuntu，编译完成后自动整理固件及校验文件。
- **自动发布 Releases**：GitHub Actions 编译成功后自动创建正式 Release，并上传固件和 SHA256 校验文件。

## 默认配置

| 项目 | 默认值 |
| --- | --- |
| LAN 地址 | `192.168.10.1` |
| 管理页面 | [http://192.168.10.1](http://192.168.10.1) |
| 用户名 | `root` |
| 密码 | `password` |
| 界面语言 | 简体中文 |
| 默认主题 | MaoFan |
| 备用主题 | Argon |

电脑连接路由器的 LAN1、LAN2 或 LAN3，并设置为自动获取 IP，即可打开管理页面。

如需使用上述默认配置，刷机时不要保留原配置。保留配置刷写可能继续沿用旧的管理地址、密码和语言设置。

## 主要集成组件

| 组件 | 用途 |
| --- | --- |
| `luci-theme-maofan` | MaoFan LuCI 主题 |
| `luci-app-maofan` | 家庭网络状态仪表盘 |
| `maofan-data` | MaoFan 数据采集与 RPC 后端 |
| `maofan-stun` | STUN NAT 类型探测 |
| `luci-theme-argon` | Argon 备用主题 |
| `luci-app-argon-config` | Argon 主题设置 |
| `luci-app-store` | iStore 应用商店 |
| `luci-app-passwall` | Passwall 网络代理 |
| `luci-app-openclash` | OpenClash 网络代理 |
| `nlbwmon` | 按终端统计网络流量 |

## 方法一：GitHub Actions 编译

1. 将本目录中的全部文件上传到 GitHub 仓库，包括 `.github`、`.gitignore` 和 `.gitattributes`。
2. 推送到 `main` 分支后会自动触发 **Build lede for HiWiFi C526A** 工作流。
3. 也可以进入仓库的 **Actions** 页面，选择该工作流并点击 **Run workflow** 手动编译。
4. 编译成功后，工作流会自动创建正式 **Release**，标签格式为 `c526a-日期-构建编号`，并上传全部 C526A 固件和 `sha256sums`。
5. 可以在仓库的 **Releases** 页面下载已发布固件，也可以在工作流运行页面下载保留 30 天的 `lede-c526a-firmware` 构件。
6. 如果编译失败，可下载 `build-log` 构件查看完整日志；工作流也会尝试创建包含错误摘要的 Issue。

## 方法二：WSL2 Ubuntu 本地编译

在 WSL2 Ubuntu 中进入项目目录后执行：

```bash
bash build.sh
```

脚本会自动安装编译依赖、获取 LEDE 源码、更新 feeds、生成配置并编译固件。可以通过环境变量调整源码目录和并行任务数：

```bash
JOBS=8 LEDE_DIR="$HOME/lede" bash build.sh
```

编译结果保存在 `output/`，完整编译日志保存在 `build.log`。这两个位置已加入 `.gitignore`，不会被误提交到仓库。

## 项目结构

```text
.
├── .github/workflows/build-c526a.yml  # GitHub Actions 构建流程
├── device/                           # DTS、无线校准数据和设备脚本
├── build.sh                          # WSL2 本地构建入口
├── config.seed                       # 固件软件包与语言配置
├── feeds.extra                       # 第三方软件源
├── prepare_device.py                 # 自动写入 C526A 设备支持
├── .gitattributes                    # 文本换行与二进制文件规则
├── .gitignore                        # 编译产物和临时文件忽略规则
└── README.md                         # 项目说明
```

## 常用自定义入口

| 修改内容 | 对应文件 |
| --- | --- |
| 默认 IP 和界面语言 | `device/target/linux/ipq40xx/base-files/etc/uci-defaults/96-c526a-defaults` |
| 默认 LuCI 主题 | `device/target/linux/ipq40xx/base-files/etc/uci-defaults/95-luci-theme-maofan` |
| 编译的软件包和语言 | `config.seed` |
| 第三方 feeds | `feeds.extra` |
| 设备、端口和 MAC 配置 | `prepare_device.py` 与 `device/` |

## 使用说明

本工程仅用于 **HiWiFi C526A**。刷写前请确认设备型号并备份重要配置，不要将生成的固件用于其他型号。首次登录后建议及时修改默认 root 密码。

## 上游项目

- [coolsnowwolf/lede](https://github.com/coolsnowwolf/lede)
- [MaoFan 主题与仪表盘](https://github.com/huladabang/luci-theme-maofan)
- [Argon 主题](https://github.com/jerrykuku/luci-theme-argon)
- [iStore](https://github.com/linkease/istore)
