#!/usr/bin/env python3
import os
import sys

# Добавляем текущую директорию в путь Python
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '.'))

from src.server.main import serve

if __name__ == '__main__':
    serve()