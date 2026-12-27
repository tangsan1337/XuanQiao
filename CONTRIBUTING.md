# Contributing to XuanQiao (玄桥)

**Author & Maintainer: TangSan**

- **GitHub:** https://github.com/tangsan1337
- **Discord:** tangsan1337
- **Telegram:** [@tangsan1337](https://t.me/tangsan1337)
- **Email:** [danya.fominix@yandex.ru](mailto:danya.fominix@yandex.ru)

Thank you for contributing. XuanQiao is a strictly typed Discord framework with an
integrated core, command framework and dependency injection. Please keep the existing
architecture intact.

## Before you start

- Search existing issues before opening a new one.
- For a large change, open an issue or contact the maintainer first so the design can be
  agreed before implementation.
- Security issues must be reported privately by email, not in a public issue.

## Development workflow

```bash
python -m venv .venv
.venv/Scripts/python -m pip install -U pip
.venv/Scripts/python -m pip install -e ".[voice]" pytest pytest-asyncio pytest-timeout pytest-cov pyright ruff
.venv/Scripts/python -m pytest tests
.venv/Scripts/ruff check xuanqiao tests examples
.venv/Scripts/ruff format --check xuanqiao tests examples
.venv/Scripts/pyright
.venv/Scripts/mypy
```

On Linux/macOS use `.venv/bin/python`.

## Pull request checklist

- [ ] The change has tests, or an explanation why tests are not possible.
- [ ] `pytest tests` passes.
- [ ] `ruff check xuanqiao tests examples` and `ruff format --check xuanqiao tests examples` pass.
- [ ] `pyright` and `mypy` pass without errors.
- [ ] `API_COVERAGE.md` is updated when a Discord API surface changes.
- [ ] Public APIs have complete type annotations and docstrings.
- [ ] New and modified files use the `Copyright (c) 2026-present, TangSan` header.
- [ ] No unrelated refactoring is mixed into the pull request.

## Releases

The release and PyPI publishing process is documented in
[`RELEASING.md`](RELEASING.md).

## Licence headers

XuanQiao is an independent project distributed under the MIT licence. New and modified
files use the `Copyright (c) 2026-present, TangSan` header. Do not remove copyright or
licence headers from files that still carry them.

## Code style

- Python 3.11+ syntax, `from __future__ import annotations` where appropriate.
- Pyright `strict` and mypy `strict` for all code.
- Ruff `ALL` with the repository configuration.
- Prefer small, typed interfaces over deep inheritance.
- Do not add `Any` or `# type: ignore` to silence errors. Isolate a narrow ignore with a
  comment only when a third-party stub is demonstrably wrong.

## Contact

Use Telegram for quick questions and GitHub issues for tracked work. There is no official
Discord server; the Discord username is a contact handle only.
