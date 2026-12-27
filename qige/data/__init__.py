"""L4 数据与仓储：本地优先，SQLite 一个文件（qige.db）。

只有这一层可以出现 SQL。上层拿到的都是 DTO，不拿到 cursor / row。
"""

from qige.data.db import connect  # noqa: F401
