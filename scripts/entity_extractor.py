#!/usr/bin/env python3
"""
Entity Extractor — beads-style memory enhancement
Извлекает сущности из текста и связывает между сессиями
"""

import re
import json
from datetime import datetime
from pathlib import Path

ENTITIES_FILE = Path.home() / ".openclaw/workspace/memory/entities.json"

# Паттерны для извлечения сущностей
ENTITY_PATTERNS = {
    'server': r'(\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})',
    'url': r'(https?://[^\s]+)',
    'path': r'(/[\w/.-]+(?:\.\w+)?)',
    'email': r'([\w.-]+@[\w.-]+\.\w+)',
    'port': r':(\d{2,5})\b',
    'project': r'(?:проект|project)[:\s]+([^\s,]+)',
    'command': r'`([^`]+)`',
    'credential_key': r'([\w_]*(key|token|secret|password)[\w_]*)',
}

def load_entities() -> dict:
    """Загрузить существующие сущности"""
    if ENTITIES_FILE.exists():
        with open(ENTITIES_FILE) as f:
            return json.load(f)
    return {'servers': {}, 'urls': {}, 'projects': {}, 'commands': {}}

def save_entities(entities: dict):
    """Сохранить сущности"""
    ENTITIES_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(ENTITIES_FILE, 'w') as f:
        json.dump(entities, f, ensure_ascii=False, indent=2)

def extract_entities(text: str) -> dict:
    """Извлечь сущности из текста"""
    found = {}
    
    for entity_type, pattern in ENTITY_PATTERNS.items():
        matches = re.findall(pattern, text, re.IGNORECASE)
        if matches:
            found[entity_type] = list(set(matches))
    
    return found

def update_entity_memory(text: str, context: str = "") -> dict:
    """Обновить память сущностей"""
    entities = load_entities()
    found = extract_entities(text)
    timestamp = datetime.now().isoformat()
    
    updates = []
    
    for entity_type, values in found.items():
        if entity_type not in entities:
            entities[entity_type] = {}
        
        for value in values:
            if value not in entities[entity_type]:
                entities[entity_type][value] = {
                    'first_seen': timestamp,
                    'last_seen': timestamp,
                    'mentions': 1,
                    'contexts': [context] if context else []
                }
                updates.append(f"NEW: {entity_type}={value}")
            else:
                entities[entity_type][value]['last_seen'] = timestamp
                entities[entity_type][value]['mentions'] += 1
                if context and context not in entities[entity_type][value]['contexts']:
                    entities[entity_type][value]['contexts'].append(context)
                updates.append(f"UPDATE: {entity_type}={value}")
    
    save_entities(entities)
    return {'found': found, 'updates': updates}

def get_related_entities(query: str) -> list:
    """Найти связанные сущности"""
    entities = load_entities()
    related = []
    query_lower = query.lower()
    
    for entity_type, values in entities.items():
        for value, data in values.items():
            if query_lower in value.lower():
                related.append({
                    'type': entity_type,
                    'value': value,
                    'mentions': data['mentions'],
                    'last_seen': data['last_seen']
                })
            # Проверяем контексты
            for ctx in data.get('contexts', []):
                if query_lower in ctx.lower():
                    related.append({
                        'type': entity_type,
                        'value': value,
                        'mentions': data['mentions'],
                        'context_match': ctx
                    })
                    break
    
    return related

if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        text = ' '.join(sys.argv[1:])
        result = update_entity_memory(text, "CLI test")
        print(json.dumps(result, ensure_ascii=False, indent=2))
