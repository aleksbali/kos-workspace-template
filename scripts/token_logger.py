#!/usr/bin/env python3
"""
Логгер токенов для KOS
Записывает использование токенов в JSON файл
"""
import json
import os
from datetime import datetime

LOG_FILE = os.path.expanduser('~/.openclaw/workspace/data/token_usage.json')

def ensure_dir():
    os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)
    if not os.path.exists(LOG_FILE):
        with open(LOG_FILE, 'w') as f:
            json.dump({'usage': [], 'totals': {}}, f)

def log_usage(provider: str, model: str, input_tokens: int, output_tokens: int):
    """Логирует использование токенов"""
    ensure_dir()
    
    with open(LOG_FILE, 'r') as f:
        data = json.load(f)
    
    entry = {
        'ts': datetime.now().isoformat(),
        'date': datetime.now().strftime('%Y-%m-%d'),
        'provider': provider,
        'model': model,
        'input': input_tokens,
        'output': output_tokens,
        'total': input_tokens + output_tokens
    }
    
    data['usage'].append(entry)
    
    # Обновляем totals
    date = entry['date']
    if date not in data['totals']:
        data['totals'][date] = {'anthropic': 0, 'openai': 0, 'google': 0, 'total': 0}
    
    data['totals'][date][provider] = data['totals'][date].get(provider, 0) + entry['total']
    data['totals'][date]['total'] += entry['total']
    
    # Храним только последние 1000 записей
    if len(data['usage']) > 1000:
        data['usage'] = data['usage'][-1000:]
    
    with open(LOG_FILE, 'w') as f:
        json.dump(data, f, indent=2)
    
    return entry

def get_stats(days: int = 7):
    """Получает статистику за N дней"""
    ensure_dir()
    
    with open(LOG_FILE, 'r') as f:
        data = json.load(f)
    
    return data.get('totals', {})

if __name__ == '__main__':
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == 'stats':
        stats = get_stats()
        for date, totals in sorted(stats.items())[-7:]:
            print(f"{date}: {totals}")
    else:
        print("Usage: token_logger.py stats")
