# 栖格 QIGE · Python 工程骨架

对应《栖格-模块化架构与技术路线 v3.0》的五层架构。**桌面与业务功能仍处于骨架阶段**：窗口和业务服务尚未实现；P0.1 的路径/日志基础设施以及 P0.2 的 SQLite、迁移和基础仓储已实现。运行 `python -m qige.main` 只做分层自检并打印骨架清单，不会创建窗口或初始化用户数据库。

## 1. 技术选型（为什么是这几样）

| 用途 | 库 | 说明 |
| --- | --- | --- |
| GUI 与 QML 引擎 | `PySide6`（Qt Quick / Qt Widgets） | 透明无边框窗口、QML 组件、QAbstractListModel 都在这一套里，v3 正式主线 |
| 文件系统监听 | `watchdog` | 桌面 / `InBox` 变化监听，只投递事件不做重活（P1 收纳闭环） |
| 缩略图与图像 | `Pillow` | 图标与 PDF 预览图生成、缩略图缓存 |
| 模糊匹配 | `rapidfuzz` | 全局搜索的模糊与相似度打分 |
| 拼音首字母 | `pypinyin` | 搜索支持拼音首字母命中 |
| 结构化日志 | `loguru` | 滚动日志、模块化耗时与重试记录（`%LOCALAPPDATA%\Qige\logs`） |
| Win32 深度集成 | `pywin32`（**可选**） | 优先用 `ctypes` 直连 user32/dwmapi；pywin32 只在需要 COM 时作为补位 |
| SQLite FTS5 | 标准库 `sqlite3` | 全文检索、`WAL`、`busy_timeout`、`foreign_keys` 均用内置能力，不引第三方 ORM |
| 打包 | `PyInstaller`（开发依赖） | P4 分发阶段出免安装包与升级脚本 |

**明确不引入**：ORM（SQLAlchemy）、事件框架（Qt 信号之外不需要）、Web 框架。L5 适配层只用 `ctypes` + 标准库，避免把平台差异渗进业务层。

## 2. 五层与目录映射

```
qige/
├── main.py                  # 唯一进程入口（参数解析 → bootstrap）
├── app/                     # L1 之上：应用装配
│   ├── bootstrap.py         #   启动流水线，见下方 6 个阶段
│   └── application.py       #   QApplication 封装：单实例、托盘、DPI、主题
├── shell/                   # L1 桌面壳层（固定外壳 + 浮层）
│   ├── overlay_window.py    #   透明分层窗口（Frameless + WS_EX_LAYERED）
│   ├── topbar.py            #   问候 / 搜索 / 新建收纳盒 / 整理布局
│   ├── left_rail.py         #   左侧导航（不参与自由拖动）
│   ├── dashboard_canvas.py  #   12×16 网格、拖动缩放、吸附、撤销
│   ├── widget_host.py       #   单个组件的宿主容器（QML 装载 + 生命周期）
│   ├── edit_bar.py          #   编辑态顶部工具栏
│   ├── selection_frame.py   #   选中框 + 8 个控制点
│   └── library_drawer.py    #   右侧组件库抽屉
├── widgets/                 # L2 可插拔组件（每个目录 = 一个插件）
│   ├── clock_weather/       #   manifest.json + ClockWeather.qml
│   ├── today_rhythm/        #   含 service.py（组件私有逻辑）
│   ├── inbox/
│   └── work_box/
├── services/                # L3 应用服务（一个能力一个入口）
│   ├── desktop_scanner.py   #   桌面扫描
│   ├── app_catalog.py       #   应用目录
│   ├── organizer_service.py #   收纳引擎（一次拖入，六步完成）
│   ├── rules_engine.py      #   规则判定
│   ├── inbox_service.py     #   临时中转
│   ├── journal_service.py   #   日志 / 打卡 / 随手记
│   ├── search_service.py    #   全局搜索
│   ├── widget_registry.py   #   组件注册与校验
│   ├── layout_service.py    #   布局与网格
│   ├── reminder_service.py  #   提醒与重复规则
│   └── undo_service.py      #   撤销 / 恢复
├── data/                    # L4 数据与仓储（本地优先）
│   ├── db.py                #   SQLite 连接、PRAGMA、迁移入口
│   ├── schema.sql           #   SQLite 初始表结构
│   └── repositories.py      #   每张核心表一个仓储
├── core/                    # 跨层公共物（唯一的“横向依赖”）
│   ├── contracts.py         #   DTO + Protocol + 事件主题（层间唯一契约）
│   ├── event_bus.py         #   强类型事件总线
│   ├── workers.py           #   QThreadPool 工作池
│   ├── paths.py             #   %LOCALAPPDATA% / %USERPROFILE% 目录约定
│   └── log.py               #   loguru 统一装配
├── platform/                # L5 平台适配（Windows 差异只在这一层）
│   ├── win32.py             #   user32：分层、点击穿透、置顶
│   ├── dwm.py               #   dwmapi：DWM 亚克力 / 材质回退
│   ├── file_watcher.py      #   watchdog 封装
│   ├── shell_link.py        #   .lnk 解析
│   ├── known_folders.py     #   桌面 / 公共桌面定位
│   └── notifications.py     #   Toast 通知
└── resources/               # 字体、图标、QML 主题（不含逻辑）
```

依赖方向（只允许向下，禁止跨层访问）：
`shell / widgets → services → data`，`platform` 只被 `shell` 与 `services` 调用，`core` 谁都可以用但不依赖任何上层。

## 3. 入口

```bash
pip install -e .          # 或 pip install -r requirements.txt
python -m qige.main       # 分层自检 + 打印骨架清单（当前不启动界面）
python -m qige.main --dry-run      # 只校验依赖与目录，不进入 bootstrap
python -m qige.main --safe-mode    # 跳过 L5 透明/穿透，普通窗口启动（v3 P0 降级方案）
python -m qige.main --recover      # 恢复上次未完成事务（undo_log 重放）
```

`qige = "qige.main:main"` 已注册为 console script，安装后可直接 `qige`。

## 4. 启动流水线（bootstrap.py 的 6 个阶段）

1. `paths` 准备 `%LOCALAPPDATA%\Qige`（db / settings / icons / thumbs / logs / plugins）
2. `data.db` 建连接与 PRAGMA（`journal_mode=WAL`、`busy_timeout`、`foreign_keys`），跑迁移
3. `layout_service` 读默认布局，`widget_registry` 扫 `widgets/` 校验 manifest
4. `shell.overlay_window` 显示透明窗口
5. 后台预热：扫描桌面、刷新缩略图、建立索引（全部走 `workers`）
6. 增量信号更新 UI（`EventBus` 广播）

数据库写入通过 `DBWriter.submit()` 返回的 `Future` 串行执行；调用方应在工作线程中等待结果，不能在 UI 线程阻塞等待。

## 5. 待办（骨架之外的实现顺序）

按 v3 路线：P0 透明外壳 + 基础扫描 → P1 收纳闭环 → P2 今日节奏 → P3 布局引擎与组件系统 → P4 分发。每个阶段的验收标准见 PDF 第 11 页。

## 6. 一致性校验

`qige.core.contracts.DEFAULT_LAYOUT` 是 v3 默认布局的唯一坐标来源；各组件 `manifest.json` 的 `default_size` 必须等于它在默认布局中的跨度。修改布局或组件尺寸后运行：

```bash
python -m unittest discover -s tests -v
```
