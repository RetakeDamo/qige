"""L3 应用服务层：一个能力一个入口，全部无 UI。

规则（v3 第 04 页）：
- 服务不 import shell / widgets；
- 不直接 import shutil / sqlite3，动文件走 platform.FileMover，读写走 data 仓储；
- 对外只抛领域异常，UI 只负责翻译成人话；
- 所有长任务委托给 core.workers，自己保持同步签名 + 可取消。
"""

from qige.core.contracts import SERVICE_NAMES  # noqa: F401
