# 性能与优化

## Python 优化标志

XuanQiao 使用纯 Python 编写，可在任意 CPython 优化级别下运行，但生产环境建议至少使用
优化级别 1。向解释器传入 `-O` 或设置 `PYTHONOPTIMIZE=1`：

```bash
python -O bot.py
PYTHONOPTIMIZE=1 python bot.py
```

级别 1 会移除调试断言（`assert`）并启用 CPython 字节码优化。XuanQiao 使用显式检查验证
外部数据——REST/HTTP 响应结构、网关和交互载荷以及反序列化器输入——因此这些检查在 `-O`
下仍然有效。剩余的 `assert` 仅用于内部不变量。级别 2（`-OO`）还会移除文档字符串，因此
不建议在常规环境中使用。

当解释器未使用 `-O` 运行时，`GatewayBot` 和 `RESTBot` 会记录关于优化级别 0 的警告。
传入 `suppress_optimization_warning=True` 可关闭该警告：

```python
import xuanqiao

bot = xuanqiao.GatewayBot("TOKEN", suppress_optimization_warning=True)
rest_bot = xuanqiao.RESTBot("TOKEN", suppress_optimization_warning=True)
```

该警告通过标准 `logging` 模块的 `xuanqiao.ux` 记录器输出，不会改变运行时行为。

## 可选加速包

安装 `speedups` extra 可启用 `orjson`、`ciso8601`、`zstd` 和 `aiohttp[speedups]`：

```bash
python -m pip install "xuanqiao[speedups]"
```

## 原生加速

XuanQiao 目前以纯 Python wheel 形式发布，不包含原生扩展或编译器特定的优化标志。未来
可选的原生加速器计划作为独立的 opt-in 构建提供，使可移植的纯 Python 包继续作为默认
选择。
