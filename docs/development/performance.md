# Performance and optimization

## Python optimization flags

XuanQiao is pure Python and runs with any CPython optimization level, but production
deployments should use at least optimization level 1. Pass `-O` to the interpreter or set
`PYTHONOPTIMIZE=1`:

```bash
python -O bot.py
PYTHONOPTIMIZE=1 python bot.py
```

Level 1 removes debug assertions (`assert`) and enables CPython bytecode optimizations.
XuanQiao validates external data — REST/HTTP response shapes, gateway and interaction
payloads, and deserializer inputs — with explicit checks, so those checks keep working
under `-O`. The remaining `assert` statements cover internal invariants only. Level 2
(`-OO`) also strips docstrings and is not recommended for normal use.

When the interpreter runs without `-O`, `GatewayBot` and `RESTBot` log a warning about
optimization level 0. Pass `suppress_optimization_warning=True` to silence it:

```python
import xuanqiao

bot = xuanqiao.GatewayBot("TOKEN", suppress_optimization_warning=True)
rest_bot = xuanqiao.RESTBot("TOKEN", suppress_optimization_warning=True)
```

The warning is emitted through the standard `logging` module under the `xuanqiao.ux`
logger and does not change runtime behavior.

## Optional speedups

Install the `speedups` extra to enable `orjson`, `ciso8601`, `zstd` and `aiohttp[speedups]`:

```bash
python -m pip install "xuanqiao[speedups]"
```

## Native acceleration

XuanQiao currently ships as a pure-Python wheel and has no native extensions or
compiler-specific optimization flags. A future optional native accelerator is planned as
a separate, opt-in build so the portable pure-Python package stays the default.
