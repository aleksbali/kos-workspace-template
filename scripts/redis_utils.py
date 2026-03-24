#!/usr/bin/env python3
"""
Redis утилиты для multi-agent системы OpenClaw
- Кеширование API запросов
- Distributed locks для файлов
- Rate limiting
- Shared state между агентами
"""

import redis
import os
import json
import hashlib
from datetime import datetime
from typing import Optional, Any
from functools import wraps

# Подключение из .env
REDIS_URL = os.getenv('REDIS_URL', 'redis://:YOUR_REDIS_PASSWORD@localhost:6379')

def get_redis() -> redis.Redis:
    """Получить подключение к Redis"""
    return redis.from_url(REDIS_URL, decode_responses=True)

# ═══════════════════════════════════════════════════════════════
# КЕШИРОВАНИЕ
# ═══════════════════════════════════════════════════════════════

def cache_get(key: str) -> Optional[str]:
    """Получить значение из кеша"""
    r = get_redis()
    return r.get(f"cache:{key}")

def cache_set(key: str, value: str, ttl: int = 3600):
    """Сохранить в кеш (по умолчанию на 1 час)"""
    r = get_redis()
    r.set(f"cache:{key}", value, ex=ttl)

def cache_key_for_query(query: str) -> str:
    """Создать ключ кеша для поискового запроса"""
    return hashlib.md5(query.lower().strip().encode()).hexdigest()[:16]

def cached_search(query: str, search_func, ttl: int = 3600):
    """Обёртка для кеширования поисковых запросов"""
    key = cache_key_for_query(query)
    cached = cache_get(key)
    if cached:
        return json.loads(cached)
    
    result = search_func(query)
    cache_set(key, json.dumps(result), ttl)
    return result

# ═══════════════════════════════════════════════════════════════
# DISTRIBUTED LOCKS
# ═══════════════════════════════════════════════════════════════

class FileLock:
    """Distributed lock для безопасной работы с файлами"""
    
    def __init__(self, filename: str, timeout: int = 30):
        self.r = get_redis()
        self.lock_key = f"lock:file:{filename.replace('/', '_')}"
        self.timeout = timeout
        self.lock = None
    
    def acquire(self) -> bool:
        """Получить блокировку"""
        self.lock = self.r.lock(self.lock_key, timeout=self.timeout)
        return self.lock.acquire(blocking=True, blocking_timeout=10)
    
    def release(self):
        """Освободить блокировку"""
        if self.lock:
            try:
                self.lock.release()
            except:
                pass
    
    def __enter__(self):
        self.acquire()
        return self
    
    def __exit__(self, *args):
        self.release()

def with_file_lock(filename: str):
    """Декоратор для автоматической блокировки файла"""
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            with FileLock(filename):
                return func(*args, **kwargs)
        return wrapper
    return decorator

# ═══════════════════════════════════════════════════════════════
# RATE LIMITING
# ═══════════════════════════════════════════════════════════════

def check_rate_limit(key: str, max_requests: int, window_seconds: int = 60) -> tuple[bool, int]:
    """
    Проверить rate limit
    Returns: (allowed: bool, current_count: int)
    """
    r = get_redis()
    rate_key = f"rate:{key}:{int(datetime.now().timestamp()) // window_seconds}"
    
    current = r.incr(rate_key)
    if current == 1:
        r.expire(rate_key, window_seconds)
    
    return current <= max_requests, current

def rate_limited(key: str, max_requests: int = 60, window: int = 60):
    """Декоратор для rate limiting"""
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            allowed, count = check_rate_limit(key, max_requests, window)
            if not allowed:
                raise Exception(f"Rate limit exceeded: {count}/{max_requests} per {window}s")
            return func(*args, **kwargs)
        return wrapper
    return decorator

# ═══════════════════════════════════════════════════════════════
# SHARED STATE
# ═══════════════════════════════════════════════════════════════

def get_state(key: str) -> Optional[dict]:
    """Получить shared state"""
    r = get_redis()
    data = r.get(f"state:{key}")
    return json.loads(data) if data else None

def set_state(key: str, value: dict, ttl: int = None):
    """Установить shared state"""
    r = get_redis()
    if ttl:
        r.set(f"state:{key}", json.dumps(value), ex=ttl)
    else:
        r.set(f"state:{key}", json.dumps(value))

def incr_counter(key: str, amount: int = 1) -> int:
    """Инкрементировать счётчик"""
    r = get_redis()
    return r.incrby(f"counter:{key}", amount)

def get_counter(key: str) -> int:
    """Получить значение счётчика"""
    r = get_redis()
    val = r.get(f"counter:{key}")
    return int(val) if val else 0

# ═══════════════════════════════════════════════════════════════
# ОЧЕРЕДИ ЗАДАЧ
# ═══════════════════════════════════════════════════════════════

def enqueue_task(queue: str, task: dict):
    """Добавить задачу в очередь"""
    r = get_redis()
    r.rpush(f"queue:{queue}", json.dumps(task))

def dequeue_task(queue: str, timeout: int = 0) -> Optional[dict]:
    """Взять задачу из очереди (блокирующе)"""
    r = get_redis()
    if timeout:
        result = r.blpop(f"queue:{queue}", timeout=timeout)
        return json.loads(result[1]) if result else None
    else:
        result = r.lpop(f"queue:{queue}")
        return json.loads(result) if result else None

def queue_length(queue: str) -> int:
    """Длина очереди"""
    r = get_redis()
    return r.llen(f"queue:{queue}")

# ═══════════════════════════════════════════════════════════════
# CLI
# ═══════════════════════════════════════════════════════════════

if __name__ == "__main__":
    import sys
    
    r = get_redis()
    
    if len(sys.argv) < 2:
        print("Redis Utils — Multi-agent координация")
        print()
        print("Команды:")
        print("  status        — статус подключения")
        print("  stats         — статистика")
        print("  keys [pattern] — показать ключи")
        print("  flush         — очистить все данные")
        sys.exit(0)
    
    cmd = sys.argv[1]
    
    if cmd == "status":
        try:
            r.ping()
            info = r.info()
            print("✅ Redis подключён")
            print(f"   Версия: {info['redis_version']}")
            print(f"   Память: {info['used_memory_human']}")
            print(f"   Ключей: {info['db0'].get('keys', 0) if 'db0' in info else 0}")
        except Exception as e:
            print(f"❌ Ошибка: {e}")
    
    elif cmd == "stats":
        info = r.info()
        print(f"Память: {info['used_memory_human']} / 256MB")
        print(f"Клиентов: {info['connected_clients']}")
        print(f"Команд/сек: {info.get('instantaneous_ops_per_sec', 0)}")
        
    elif cmd == "keys":
        pattern = sys.argv[2] if len(sys.argv) > 2 else "*"
        keys = r.keys(pattern)
        for k in keys[:50]:
            print(f"  {k}")
        if len(keys) > 50:
            print(f"  ... и ещё {len(keys) - 50}")
    
    elif cmd == "flush":
        r.flushdb()
        print("✅ Данные очищены")
