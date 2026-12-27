"""L5 平台适配：Windows 差异全部收敛在这里。

上层只看到 Python 函数与 Protocol，看不到 ctypes / Win32 常量。
非 Windows 平台（未来 macOS / Linux）在这一层做等价实现，业务层一行不改。
"""

from qige.platform.win32 import is_windows  # noqa: F401
