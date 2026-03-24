#!/usr/bin/env python3
"""
═══════════════════════════════════════════════════════════════════════════════
SKILL MATCHER v2.0 — OPUS EDITION
Интеллектуальный маршрутизатор запросов по 144 системам
═══════════════════════════════════════════════════════════════════════════════

Логика приоритетов:
1. ДЕЙСТВИЯ на сайте → PinchTab (клики, формы, логин, скачивание)
2. ПОИСК информации → Perplexity (research, анализ, "что известно")
3. ЧТЕНИЕ страницы → web_fetch (просто получить текст)
4. Остальное → специализированные skills

"""

import re
from typing import List, Dict, Tuple

# ═══════════════════════════════════════════════════════════════════════════════
# КАТЕГОРИИ SKILLS С ПРИОРИТЕТАМИ И ТРИГГЕРАМИ
# ═══════════════════════════════════════════════════════════════════════════════

SKILLS = {
    # ─────────────────────────────────────────────────────────────────────────
    # 🌐 WEB: Три разных инструмента для разных задач
    # ─────────────────────────────────────────────────────────────────────────
    
    'pinchtab': {
        'priority': 100,  # Высший приоритет для действий
        'category': 'browser_action',
        'description': 'Браузерная автоматизация — ДЕЙСТВИЯ на сайтах',
        'triggers': {
            # Действия (высокий вес)
            'action': [
                'зайди на', 'залогинься', 'войди на', 'авторизуйся',
                'кликни', 'нажми', 'клик', 'click', 'press',
                'заполни форму', 'введи в поле', 'fill', 'submit', 'отправь форму',
                'скачай с сайта', 'download', 'загрузи файл',
                'скриншот', 'screenshot', 'сделай скриншот',
                'прокрути', 'scroll', 'листай',
                'выбери из списка', 'select', 'dropdown',
                'поставь галочку', 'checkbox', 'отметь',
                'закрой вкладку', 'открой вкладку', 'tab',
            ],
            # Контекст логина
            'login': [
                'личный кабинет', 'аккаунт', 'профиль',
                'баланс', 'заказы', 'корзина', 'checkout',
                'подписка', 'subscription', 'premium',
            ],
        },
        # anti_triggers убраны — приоритет по score
    },
    
    'perplexity': {
        'priority': 90,
        'category': 'search',
        'description': 'Глубокий поиск и анализ информации',
        'triggers': {
            'search': [
                'найди информацию', 'поищи', 'что известно о',
                'исследуй', 'проанализируй', 'research',
                'что говорят о', 'какие отзывы', 'сравни',
                'обзор', 'review', 'рейтинг',
                'новости о', 'последние новости',
                'статистика', 'данные о', 'факты о',
                'как работает', 'что такое', 'объясни',
                'тренды', 'trends', 'популярное',
                'лучшие', 'топ', 'рекомендации',
            ],
            'deep': [
                'глубокий анализ', 'детальный анализ',
                'подробно изучи', 'всё что известно',
            ],
        },
        'anti_triggers': ['кликни', 'заполни форму', 'залогинься', 'нажми кнопку', 'скачай с сайта'],
    },
    
    'web_fetch': {
        'priority': 80,
        'category': 'read',
        'description': 'Просто прочитать страницу (без действий)',
        'triggers': {
            'read': [
                'прочитай страницу', 'что написано на',
                'содержимое страницы', 'текст страницы',
                'открой и прочитай', 'посмотри что там',
            ],
        },
    },
    
    # ─────────────────────────────────────────────────────────────────────────
    # 💻 CODE & DEV
    # ─────────────────────────────────────────────────────────────────────────
    
    'spec-workflow': {
        'priority': 85,
        'category': 'dev',
        'description': 'TDD workflow: Plan → Implement → Verify',
        'triggers': {
            'feature': [
                'реализуй', 'добавь функционал', 'создай фичу',
                'implement', 'feature', 'добавь возможность',
                'напиши модуль', 'разработай', 'сделай систему',
            ],
            'tdd': ['с тестами', 'tdd', 'test driven', 'покрой тестами'],
        },
    },
    
    'code-search': {
        'priority': 75,
        'category': 'dev',
        'description': 'Поиск по кодовой базе',
        'triggers': {
            'search': [
                'найди в коде', 'где используется', 'найди функцию',
                'grep', 'поиск по коду', 'как реализовано',
                'где определено', 'usage', 'implementation',
            ],
        },
    },
    
    'code-diagnostics': {
        'priority': 70,
        'category': 'dev',
        'description': 'Линтинг и проверка типов',
        'triggers': {
            'lint': [
                'проверь код', 'lint', 'линт',
                'ошибки в коде', 'typecheck', 'mypy', 'ruff', 'eslint',
                'проверь типы', 'статический анализ',
            ],
        },
    },
    
    'git-hooks': {
        'priority': 65,
        'category': 'dev',
        'description': 'Git hooks для проекта',
        'triggers': {
            'git': ['git hook', 'pre-commit', 'настрой git', 'хуки'],
        },
    },
    
    'project-rules': {
        'priority': 60,
        'category': 'dev',
        'description': 'Генерация AGENTS.md для проекта',
        'triggers': {
            'rules': ['agents.md', 'правила проекта', 'conventions', 'code style'],
        },
    },
    
    # ─────────────────────────────────────────────────────────────────────────
    # 🎨 FRONTEND & DESIGN
    # ─────────────────────────────────────────────────────────────────────────
    
    'frontend-aesthetics': {
        'priority': 80,
        'category': 'frontend',
        'description': 'Качественный UI без generic AI aesthetic',
        'triggers': {
            'ui': [
                'html', 'css', 'frontend', 'фронтенд',
                'лендинг', 'landing', 'страница',
                'дизайн', 'ui', 'интерфейс', 'верстка',
                'react', 'vue', 'tailwind', 'стили',
                'красивый сайт', 'современный дизайн',
            ],
        },
    },
    
    'openai-image-gen': {
        'priority': 75,
        'category': 'media',
        'description': 'Генерация изображений',
        'triggers': {
            'image': [
                'сгенерируй картинку', 'нарисуй', 'создай изображение',
                'generate image', 'dall-e', 'картинка', 'иллюстрация',
            ],
        },
    },
    
    # ─────────────────────────────────────────────────────────────────────────
    # 🐙 GITHUB
    # ─────────────────────────────────────────────────────────────────────────
    
    'github': {
        'priority': 80,
        'category': 'github',
        'description': 'GitHub операции (PR, branches, commits)',
        'triggers': {
            'git': [
                'github', 'pull request', 'pr', 'merge',
                'branch', 'ветка', 'коммит', 'commit',
                'репозиторий', 'repo', 'clone',
            ],
        },
    },
    
    'gh-issues': {
        'priority': 75,
        'category': 'github',
        'description': 'GitHub Issues',
        'triggers': {
            'issues': [
                'issue', 'создай задачу', 'баг', 'bug',
                'тикет', 'ticket', 'feature request',
            ],
        },
    },
    
    # ─────────────────────────────────────────────────────────────────────────
    # 📱 MESSENGERS
    # ─────────────────────────────────────────────────────────────────────────
    
    'wacli': {
        'priority': 85,
        'category': 'messenger',
        'description': 'WhatsApp',
        'triggers': {'wa': ['whatsapp', 'ватсап', 'вотсап', 'wa']},
    },
    
    'discord': {
        'priority': 85,
        'category': 'messenger',
        'description': 'Discord',
        'triggers': {'discord': ['discord', 'дискорд']},
    },
    
    'slack': {
        'priority': 85,
        'category': 'messenger',
        'description': 'Slack',
        'triggers': {'slack': ['slack', 'слак']},
    },
    
    'imsg': {
        'priority': 85,
        'category': 'messenger',
        'description': 'iMessage',
        'triggers': {'imsg': ['imessage', 'imsg', 'сообщение apple']},
    },
    
    # ─────────────────────────────────────────────────────────────────────────
    # 🎤 AUDIO & VOICE
    # ─────────────────────────────────────────────────────────────────────────
    
    'openai-whisper': {
        'priority': 90,
        'category': 'audio',
        'description': 'Транскрипция аудио в текст',
        'triggers': {
            'transcribe': [
                'транскрибируй', 'распознай речь', 'whisper',
                'аудио в текст', 'голос в текст', 'speech to text',
            ],
        },
    },
    
    'qwen-tts': {
        'priority': 85,
        'category': 'audio',
        'description': 'Озвучка текста',
        'triggers': {
            'tts': [
                'озвучь', 'tts', 'text to speech',
                'голосом скажи', 'прочитай вслух',
            ],
        },
    },
    
    'voice-call': {
        'priority': 90,
        'category': 'audio',
        'description': 'Голосовые звонки',
        'triggers': {
            'call': ['позвони', 'голосовой звонок', 'call', 'набери'],
        },
    },
    
    # ─────────────────────────────────────────────────────────────────────────
    # 📝 NOTES & DOCS
    # ─────────────────────────────────────────────────────────────────────────
    
    'notion': {
        'priority': 80,
        'category': 'notes',
        'description': 'Notion',
        'triggers': {'notion': ['notion', 'ноушен', 'ноушн']},
    },
    
    'obsidian': {
        'priority': 80,
        'category': 'notes',
        'description': 'Obsidian',
        'triggers': {'obsidian': ['obsidian', 'обсидиан']},
    },
    
    'apple-notes': {
        'priority': 80,
        'category': 'notes',
        'description': 'Apple Notes',
        'triggers': {'notes': ['apple notes', 'заметки apple', 'заметка']},
    },
    
    'apple-reminders': {
        'priority': 85,
        'category': 'notes',
        'description': 'Напоминания',
        'triggers': {'remind': ['напоминание', 'reminder', 'напомни']},
    },
    
    'trello': {
        'priority': 75,
        'category': 'notes',
        'description': 'Trello',
        'triggers': {'trello': ['trello', 'трелло', 'доска задач']},
    },
    
    # ─────────────────────────────────────────────────────────────────────────
    # 🏠 SMART HOME
    # ─────────────────────────────────────────────────────────────────────────
    
    'openhue': {
        'priority': 90,
        'category': 'smarthome',
        'description': 'Philips Hue освещение',
        'triggers': {
            'light': [
                'свет', 'лампа', 'hue', 'освещение',
                'включи свет', 'выключи свет', 'яркость',
            ],
        },
    },
    
    'spotify-player': {
        'priority': 90,
        'category': 'smarthome',
        'description': 'Spotify музыка',
        'triggers': {
            'music': [
                'spotify', 'спотифай', 'музыка', 'музыку',
                'плейлист', 'трек', 'песня', 'включи музыку',
            ],
        },
    },
    
    'sonoscli': {
        'priority': 85,
        'category': 'smarthome',
        'description': 'Sonos колонки',
        'triggers': {'sonos': ['sonos', 'колонка', 'динамик']},
    },
    
    # ─────────────────────────────────────────────────────────────────────────
    # 🧠 MEMORY & KNOWLEDGE
    # ─────────────────────────────────────────────────────────────────────────
    
    'memos-memory-guide': {
        'priority': 85,
        'category': 'memory',
        'description': 'Поиск в памяти прошлых разговоров',
        'triggers': {
            'recall': [
                'помнишь', 'мы обсуждали', 'прошлый раз',
                'вчера говорили', 'раньше', 'ты говорил',
                'мы решили', 'договорились',
            ],
        },
    },
    
    'ontology': {
        'priority': 75,
        'category': 'memory',
        'description': 'Граф знаний — связи между сущностями',
        'triggers': {
            'graph': [
                'граф знаний', 'ontology', 'связи между',
                'что я знаю о', 'запомни связь',
                'кто работает над', 'какие задачи у',
            ],
        },
    },
    
    'summarize': {
        'priority': 70,
        'category': 'memory',
        'description': 'Суммаризация текста',
        'triggers': {
            'summary': [
                'суммаризируй', 'кратко', 'выжимка',
                'summary', 'резюме', 'итог',
            ],
        },
    },
    
    # ─────────────────────────────────────────────────────────────────────────
    # 🤖 MULTI-AGENT & AUTOMATION
    # ─────────────────────────────────────────────────────────────────────────
    
    'multi-agent-patterns': {
        'priority': 70,
        'category': 'automation',
        'description': 'Паттерны multi-agent работы',
        'triggers': {
            'multi': [
                'сложная задача', 'много частей', 'параллельно',
                'несколько агентов', 'разбей на части',
            ],
        },
    },
    
    'coding-agent': {
        'priority': 80,
        'category': 'automation',
        'description': 'Делегирование в Codex/Claude Code',
        'triggers': {
            'delegate': [
                'запусти codex', 'claude code', 'делегируй',
                'в фоне сделай', 'большая задача',
            ],
        },
    },
    
    # ─────────────────────────────────────────────────────────────────────────
    # 🛡️ CONFIG & SECURITY
    # ─────────────────────────────────────────────────────────────────────────
    
    'config-guardian': {
        'priority': 90,
        'category': 'config',
        'description': 'Безопасное изменение конфигов',
        'triggers': {
            'config': [
                'конфиг openclaw', 'настройки openclaw',
                'измени конфиг', 'обнови настройки',
            ],
        },
    },
    
    'healthcheck': {
        'priority': 85,
        'category': 'config',
        'description': 'Проверка здоровья системы',
        'triggers': {
            'health': [
                'healthcheck', 'проверка систем', 'статус сервера',
                'всё работает', 'диагностика',
            ],
        },
    },
    
    # ─────────────────────────────────────────────────────────────────────────
    # 📊 INSTAGRAM
    # ─────────────────────────────────────────────────────────────────────────
    
    'instagram_manager': {
        'priority': 85,
        'category': 'instagram',
        'description': 'Instagram операции',
        'triggers': {
            'ig': [
                'instagram', 'инстаграм', 'инста',
                'reels', 'stories', 'пост инста',
            ],
        },
    },
    
    # ─────────────────────────────────────────────────────────────────────────
    # ✨ QUALITY & SELF-IMPROVEMENT
    # ─────────────────────────────────────────────────────────────────────────
    
    'self-improving': {
        'priority': 95,  # Высокий — ошибки важны
        'category': 'quality',
        'description': 'Самообучение на ошибках',
        'triggers': {
            'error': [
                'неправильно', 'ошибка', 'не так',
                'переделай', 'исправь', 'wrong',
            ],
        },
    },
    
    'evaluator-optimizer': {
        'priority': 70,
        'category': 'quality',
        'description': 'Self-review перед отправкой',
        'triggers': {
            'review': [
                'проверь себя', 'self review', 'оцени',
                'перепроверь', 'точно ли',
            ],
        },
    },
    
    'find-skills': {
        'priority': 75,
        'category': 'quality',
        'description': 'Поиск новых skills',
        'triggers': {
            'find': [
                'есть скилл', 'найди скилл', 'как сделать',
                'умеешь ли', 'можешь ли',
            ],
        },
    },
    
    'gsd-workflow': {
        'priority': 70,
        'category': 'quality',
        'description': 'Get Shit Done — структурированный workflow',
        'triggers': {
            'gsd': [
                'get shit done', 'gsd', 'сделай быстро',
                'без лишнего', 'по делу',
            ],
        },
    },
}


def calculate_score(prompt: str, skill_config: dict) -> Tuple[int, List[str]]:
    """Подсчёт релевантности skill для промпта"""
    prompt_lower = prompt.lower()
    score = 0
    matched = []
    
    # Проверяем anti-triggers (исключения)
    anti_triggers = skill_config.get('anti_triggers', [])
    for anti in anti_triggers:
        if anti in prompt_lower:
            return 0, []  # Этот skill не подходит
    
    # Считаем совпадения
    triggers = skill_config.get('triggers', {})
    for category, keywords in triggers.items():
        for kw in keywords:
            if kw in prompt_lower:
                # Больше вес для точных совпадений
                if ' ' in kw:  # Фраза
                    score += 3
                else:  # Одно слово
                    score += 1
                matched.append(kw)
    
    # Добавляем приоритет skill
    if score > 0:
        score += skill_config.get('priority', 50) // 10
    
    return score, matched


def match_skills(prompt: str, top_n: int = 5) -> List[Dict]:
    """Найти наиболее релевантные skills"""
    results = []
    
    for skill_name, config in SKILLS.items():
        score, matched = calculate_score(prompt, config)
        if score > 0:
            results.append({
                'skill': skill_name,
                'score': score,
                'category': config.get('category', 'other'),
                'description': config.get('description', ''),
                'matched': matched[:5],  # Топ 5 совпадений
            })
    
    # Сортируем по score
    results.sort(key=lambda x: x['score'], reverse=True)
    
    return results[:top_n]


def format_result(matches: List[Dict]) -> str:
    """Форматирование результата"""
    if not matches:
        return "Нет специфичных skills для этого промпта."
    
    lines = ["🎯 РЕКОМЕНДУЕМЫЕ SKILLS:"]
    for i, m in enumerate(matches, 1):
        lines.append(f"  {i}. {m['skill']} (score: {m['score']})")
        lines.append(f"     [{m['category']}] {m['description']}")
        lines.append(f"     Триггеры: {', '.join(m['matched'])}")
    
    return '\n'.join(lines)


def get_primary_skill(prompt: str) -> str:
    """Получить главный skill для промпта"""
    matches = match_skills(prompt, top_n=1)
    if matches:
        return matches[0]['skill']
    return None


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        prompt = ' '.join(sys.argv[1:])
        matches = match_skills(prompt)
        print(format_result(matches))
    else:
        print(f"═══════════════════════════════════════════════════════")
        print(f"  SKILL MATCHER v2.0 — OPUS EDITION")
        print(f"  {len(SKILLS)} skills в базе")
        print(f"═══════════════════════════════════════════════════════")
        print()
        print("Использование: skill_matcher.py <промпт>")
        print()
        print("Категории:")
        categories = {}
        for name, config in SKILLS.items():
            cat = config.get('category', 'other')
            categories[cat] = categories.get(cat, 0) + 1
        for cat, count in sorted(categories.items()):
            print(f"  • {cat}: {count}")
