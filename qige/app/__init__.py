"""应用装配层：把各层拼起来，自己不含业务。

bootstrap = 启动流水线；application = Qt 应用对象与进程级状态（单实例、托盘）。
"""

from qige.app.bootstrap import run  # noqa: F401
