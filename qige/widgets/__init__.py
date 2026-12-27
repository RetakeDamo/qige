"""L2 可插拔组件。一个目录 = 一个插件，含 manifest.json + 入口文件。

新增组件不需要改主窗口（v3 第 06 页）：
    1 建目录与 manifest.json
    2 实现界面（QML / QWidget，根节点响应尺寸变化）
    3 按需提供 service.py（可复用的逻辑提升到 services/）
    4 放进 widgets/ 即被 WidgetRegistry 扫描到
    5 组件库出现「+」，由 WidgetHost 实例化

manifest 是组件与宿主之间唯一的契约；权限只申请真正用到的能力。
"""

WIDGET_IDS: tuple[str, ...] = ("clock_weather", "today_rhythm", "inbox", "work_box")
