#!/usr/bin/env python3
"""
Protected Files Guard — блокирует редактирование опасных файлов
"""

import sys
import re

# Защищённые паттерны
PROTECTED_PATTERNS = [
    r'\.env$',
    r'\.env\.',
    r'credentials',
    r'\.pem$',
    r'\.key$',
    r'id_rsa',
    r'\.ssh/',
    r'config\.yaml$',  # OpenClaw config
    r'secrets',
    r'password',
    r'token\.json',
]

# Критичные системные файлы
CRITICAL_FILES = [
    '/etc/passwd',
    '/etc/shadow',
    '/etc/sudoers',
    '~/.bashrc',
    '~/.zshrc',
]

def is_protected(file_path: str) -> tuple:
    """Проверить защищён ли файл"""
    file_path_lower = file_path.lower()
    
    # Проверка паттернов
    for pattern in PROTECTED_PATTERNS:
        if re.search(pattern, file_path_lower):
            return True, f"Файл соответствует защищённому паттерну: {pattern}"
    
    # Проверка критичных файлов
    for critical in CRITICAL_FILES:
        if critical in file_path:
            return True, f"Критичный системный файл: {critical}"
    
    return False, ""

def main():
    if len(sys.argv) < 2:
        print("Usage: protected_files.py <file_path>")
        sys.exit(0)
    
    file_path = sys.argv[1]
    protected, reason = is_protected(file_path)
    
    if protected:
        print(f"🛑 BLOCKED: {file_path}")
        print(f"   Причина: {reason}")
        print(f"   Для редактирования нужно явное подтверждение Александра.")
        sys.exit(2)  # Exit 2 = блокировать
    else:
        sys.exit(0)  # Exit 0 = разрешить

if __name__ == "__main__":
    main()
