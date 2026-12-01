# 个人侧载软件源

AltStore / SideStore / LiveContainer 兼容的自用软件源，当前收录：

| App | 版本 | Bundle ID | 最低系统 | 说明 |
| ---- | ---- | ---- | ---- | ---- |
| Reloc | 1.0.7 | `dev.reloc.ios` | iOS / iPadOS 16.0+ | 本机虚拟外设级定位模拟 |
| iPadn | 2.3.5 | `app.local.iPadn` | iOS / iPadOS 16.0+ | 搜索/下载/安装已购 App，历史版本与已下架应用备份 |
| WQ Files | 0.9.31 | `cz.kolbi.wqfiles` | iOS 26.0+（27.3 beta 2 起失效） | 免越狱文件浏览器、应用数据管理与缓存清理 |
| WeBox | 0.2.0 | `com.zhangx16.WeBox` | iOS / iPadOS 17.0+ | 自定义 JS 内容源播放器（WeBox Android 版原生移植预览） |

## 文件清单

| 文件 | 作用 |
| ---- | ---- |
| `source.json` | 源清单（AltStore 标准格式），含 Bundle ID、版本、IPA 直链、体积、更新说明 |
| `icon.png` | 源图标（App Store 风格）；Reloc 条目图标为 `reloc-icon.png`，WeBox 条目图标为 `webox-icon.png`，iPadn / WQ Files 直接引用其官方仓库地址 |
| `update_source.py` | 监控脚本：自动轮询 `Reukix/Reloc`、`mengangs/ipadn`、`kolbicz/WQFiles`、`zhangx16/WeBox-for-IOS` 最新 Release 并刷新对应条目 |
| `.github/workflows/update-source.yml` | GitHub Actions：每 6 小时跑一次脚本 |

## 一、源地址（已部署到本仓库 Pages）

- 软件源：`https://chuhuifeng.github.io/sideload-source/source.json`
- 源图标：`https://chuhuifeng.github.io/sideload-source/icon.png`
- Reloc 图标：`https://chuhuifeng.github.io/sideload-source/reloc-icon.png`
- WeBox 图标：`https://chuhuifeng.github.io/sideload-source/webox-icon.png`

> 仓库已从 `reloc-source` 更名为 `sideload-source`，源地址随之变化。若之前添加过旧地址 `https://chuhuifeng.github.io/reloc-source/source.json`，请删除后重新添加新地址（旧地址已失效）。

## 二、添加到侧载工具

在 LiveContainer / SideStore / AltStore 的「软件源 / Sources」页面，点加号，粘贴上面的 `source.json` 地址即可。刷新后即可看到 Reloc、iPadn、WQ Files 与 WeBox，点安装（IPA 本身未签名，需要侧载工具完成签名后安装）。

## 三、版本与签名说明

- **Reloc**：未签名包，蜂窝网络下可单机运行，无需电脑、配对文件或 VPN 回环；最低 iOS / iPadOS 16.0。
- **iPadn 标准版**：含灵动岛/锁屏进度与桌面小组件扩展，签名需要 **2 个 App ID**；另有精简版 lite（只需 1 个 App ID，功能一致，未列入本条目）；最低 iOS / iPadOS 16.0。
- **WQ Files**：仅支持 **iOS 26.0–26.7.2** 或 **iOS 27.0–27.3 beta 1**；**iOS 27.3 beta 2 及以后 Apple 已修补 worse_query，无法打开其他 App 目录**；不支持 iOS 18 及更早。签名必须保留 **App Group** 权限（AltStore / SideStore / Impactor；Sideloadly 会丢失该权限）。
- **WeBox**：未签名预览版，最低 **iOS / iPadOS 17.0**，支持 iPhone 与 iPad；不预装任何站点，需自行导入 JS 内容源脚本；真机视频解码、mpv HDR、AirPlay 与画中画仍在验证中。
- 各安装包均为**未签名**，必须经侧载签名工具安装，不能直接双击安装。
- 不要用 iOS Safari 直接下载 IPA（有概率截断损坏）；通过源安装由侧载工具拉取不受此影响。

## 四、自动监控更新

- Actions 每 6 小时分别检查四个仓库的最新 Release：`Reukix/Reloc`、`mengangs/ipadn`、`kolbicz/WQFiles`、`zhangx16/WeBox-for-IOS`；发现新版本自动改 `source.json` 对应条目并提交，手机端下拉刷新源即可看到更新。
- 脚本只刷新版本号、发布时间、IPA 直链、体积与更新说明；图标、Bundle ID、最低系统等固定字段保留不动。
- 也可在仓库 **Actions → Update Sideload Source → Run workflow** 手动触发一次。
- 新增被监控应用时，在 `update_source.py` 的 `MONITORS` 列表里按格式加一条（Bundle ID、仓库名、IPA 文件名正则）即可。

## 五、免责与使用边界

- Reloc 仅用于外设定位协议研究、开发调试与常规测试；iPadn、WQ Files 仅限个人合法备份、授权测试与技术研究；WeBox 仅限导入自己有权访问的内容源，用于技术研究与原生移植验证。
- 请勿用于规避打卡、平台风控等违反相关规定或目标平台条款的场景；因使用本工具产生的账号风控或数据风险由使用者自行承担。
