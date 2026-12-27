# Сравнение библиотек

XuanQiao — полноценный фреймворк для Discord на Python: он объединяет в одном пакете
ядро Discord API, встроенную систему команд с внедрением зависимостей и голосовой стек.
Эта страница объясняет, как он сравнивается с другими Python-библиотеками для Discord.
XuanQiao — независимый проект и не связан с ними.

## Область применения

| Проект | Ядро Discord API | Система команд | Голос |
|---|---|---|---|
| **XuanQiao** | Самостоятельное ядро в `xuanqiao` | Встроена как `xuanqiao.command` | Встроен: Voice Gateway v8, Opus/RTP, приём аудио и DAVE E2EE (`libdave` / `davey`) |
| [discord.py](https://github.com/Rapptz/discord.py) | Собственное ядро | Встроенное расширение `commands` | Встроен |
| [disnake](https://github.com/DisnakeDev/disnake), [pycord](https://github.com/Pycord-Development/pycord), [nextcord](https://github.com/nextcord/nextcord) | Форки discord.py | Встроена | Унаследован от discord.py; детали зависят от форка |
| [interactions.py](https://github.com/interactions-py/interactions.py) | Собственное ядро | Встроена | v4 |

## Сводка возможностей

В таблице сравниваются Python-библиотеки из
[libs.advaith.io](https://libs.advaith.io) с XuanQiao. Столбец XuanQiao отражает
[аудит покрытия API](index.md) и тесты этого репозитория; остальные столбцы взяты из
[данных libs.advaith.io](https://github.com/advaith1/libs/blob/main/libs.ts) на 2026-12-27.
Оценки описывают покрытие возможностей, а не качество кода или зрелость проекта.

| Проект | API / Gateway | Голос | Монетизация | Опросы | Пересылка сообщений | Components V2 |
|---|---|---|---|---|---|---|
| **XuanQiao** | 10 / 10 | v8 + DAVE E2EE | Yes | Yes | Yes | Yes |
| [discord.py](https://github.com/Rapptz/discord.py) | 10 / 10 | E2EE | Yes | Yes | Yes | Yes |
| [disnake](https://github.com/DisnakeDev/disnake) | 10 / 10 | E2EE | Yes | Yes | Yes | Yes |
| [pycord](https://github.com/Pycord-Development/pycord) | 10 / 10 | E2EE | Yes | Yes | Yes | Yes |
| [nextcord](https://github.com/nextcord/nextcord) | 10 / 10 | E2EE | PR planned | No | Yes | Yes |
| [interactions.py](https://github.com/interactions-py/interactions.py) | 10 / 10 | v4 | Partial | Yes | No | Yes |

## Возможности XuanQiao

XuanQiao предоставляет:

- **Полную голосовую подсистему** — управляющую плоскость Voice Gateway v8, медиаплоскость
  UDP/RTP, AEAD-шифрование транспорта, воспроизведение и приём Opus, а также DAVE E2EE с
  привязками к официальному `libdave` и бэкендом `davey`.
- **Широкое покрытие API** — звуковая панель, подписки, целевые пользователи приглашений,
  профили идентичности приложений, эндпоинты вычисляемых разрешений, публичные виджеты
  гильдий, `THREAD_MEMBER_UPDATE`, `VOICE_CHANNEL_EFFECT_SEND` и опкод шлюза 31. Полная
  матрица с источниками и тестами — в
  [`API_COVERAGE.md`](https://github.com/tangsan1337/XuanQiao/blob/master/API_COVERAGE.md).
- **Интегрированную систему команд** — слэш-команды, команды сообщений и пользователей,
  внедрение зависимостей, хуки, проверки, локализацию, плагины и расширения через
  `xuanqiao.command`.
- **Инструменты** — строгую типизацию, CLI с горячей перезагрузкой, конструкторы
  компонентов и отдельный визуальный Components Builder.

Многие из этих возможностей есть и в других библиотеках; список описывает рамки XuanQiao,
а не утверждает, что каждый пункт уникален.

## Как выбрать

- **discord.py или форк** — самая большая экосистема примеров, руководств и сторонних
  расширений с API-обёрткой «из коробки».
- **XuanQiao** — самостоятельный строго типизированный фреймворк со встроенной системой
  команд, голосовым стеком с DAVE и широкой матрицей покрытия API в одном пакете. Это более
  молодой проект с меньшим сообществом, поэтому оцените его зрелость для продакшена.

XuanQiao — независимый проект: его публичные модули импортируются из `xuanqiao`,
`xuanqiao.command` и `xuanqiao.di`.
