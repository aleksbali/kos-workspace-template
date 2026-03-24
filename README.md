# KOS Workspace Template

Эталонный шаблон workspace для AI агента на базе OpenClaw.

## Структура

```
├── AGENTS.md          # Правила работы агента
├── SOUL.md            # Личность агента
├── USER.md            # Информация о пользователе
├── IDENTITY.md        # Идентификация агента
├── MEMORY.md          # Долгосрочная память
├── HEARTBEAT.md       # Периодические задачи
├── BOOTSTRAP.md       # Начальная настройка
├── memory/            # Дневные логи
├── scripts/           # Python/Bash утилиты
├── skills/            # Workspace skills
├── agents/            # Конфигурации агентов
├── projects/          # Проектная документация
└── docs/              # Документация
```

## Быстрый старт

1. Скопируй `.env.example` в `.env`
2. Заполни API ключи
3. Отредактируй `USER.md` и `IDENTITY.md`
4. Запусти OpenClaw

## Скрипты

- `redis_utils.py` — координация multi-agent через Redis
- `skill_matcher.py` — автоматический выбор skills
- `token_logger.py` — логирование токенов
- `protected_files.py` — защита секретных файлов

## Лицензия

MIT
