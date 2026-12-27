"""core —— 跨层公共物。

这里是整个工程唯一的“横向依赖”。规则：
- 只有这里允许被 L1~L5 同时 import；
- core 不 import 任何上层（不 import shell / services / data / platform）；
- 层与层之间传递的对象、Protocol、事件主题，全部定义在 contracts.py。
"""

from qige.core.contracts import EventTopic, WidgetManifest  # noqa: F401
