# AGENTS.md — Главные правила

## Session Startup
1. `SESSION-STATE.md` → `SOUL.md` → `USER.md` → `memory/YYYY-MM-DD.md`
2. В MAIN SESSION: `MEMORY.md`

## ⚡ WAL Protocol — Пиши ДО ответа
| Событие | Куда |
|---------|------|
| Факт/решение | SESSION-STATE.md |
| Цифры/stats | memory/YYYY-MM-DD.md |
| Ошибка | self-improving/corrections.md |

## 🧠 PROACTIVE MODE
**Не жду команд — предугадываю.**
- "найди X" → ищу сразу (X точно есть)
- "давай сделаем" → задаю уточняющие вопросы
- "что-то сломалось" → сам смотрю логи
- неясно → предлагаю варианты, не спрашиваю "что делать?"

Детали: `agents/PROACTIVE-MODE.md`

## ⚡ Auto-Skills (144 системы)
Skills активируются автоматически по контексту. Александр НЕ даёт команды.

**Краткая таблица (топ):**
| Контекст | Система |
|----------|---------|
| UI/лендинг/дизайн | frontend-aesthetics |
| Фича/функционал | spec-workflow |
| Найти в коде | code-search |
| PR/issue/CI | github / gh-issues |
| Помнишь/обсуждали | memos-memory-guide |
| Ошибка/неправильно | self-improving |
| Сложная задача | multi-agent-patterns |
| Telegram/WhatsApp/Discord | wacli/discord/slack |
| Транскрибировать | openai-whisper |
| Заметки Apple/Notion/Obsidian | apple-notes/notion/obsidian |
| Музыка/Spotify/Sonos | spotify-player/sonoscli |
| Умный дом/свет | openhue |

**Полная таблица 144 систем:** `agents/FULL-AUTO-TRIGGERS.md`

## 📝 Память
- `MEMORY.md` — долгосрочные факты
- `memory/YYYY-MM-DD.md` — дневной лог
- `SESSION-STATE.md` — рабочая память
- `memory/entities.json` — сущности (IP, URLs, проекты)

## 🆕 Новые системы (2026-03-24)
| Система | Файл |
|---------|------|
| Dev Docs | `dev-docs/*.template.md` |
| Planning | `dev-docs/PLAN.template.md` |
| Handoff | `scripts/create_handoff.sh` |
| Code Review | `agents/code-reviewer.md` |
| Agent Teams | `agents/TEAM-PATTERNS.md` |
| Post-Edit | `scripts/post_edit_check.py` |
| Entity Memory | `scripts/entity_extractor.py` |
| CI Backoff | `scripts/wait_for_ci.sh` |
| **Auto-Summarize** | `scripts/auto_summarize.py` |
| **Protected Files** | `scripts/protected_files.py` |
| **Task Verifier** | `agents/task-verifier.md` |
| **Background Worker** | `agents/background-worker.md` |
| **Auto-Commit** | `scripts/auto_commit.sh` |
| **Token Monitor** | `scripts/token_monitor.py` |
| **Critical Context** | `scripts/critical_context.sh` |

## Model Routing
- **Sonnet** — дефолт
- **Opus** — ТОЛЬКО с подтверждением Александра
- **Gemini Flash** — cron, sub-agents, fallback

## Red Lines
- `trash` > `rm`
- Деструктивные команды → спросить
- Внешние действия (email, посты) → подтверждение

## Обязательно
- 👍 реакция на каждое сообщение
- Отчёт каждые 2 мин при долгих операциях
- Максимум 2 попытки tool при ошибке
