from dataclasses import dataclass
from typing import Dict, Any


@dataclass
class BaseObject:
    """Базовий клас для всіх об'єктів"""
    name: str
    світ: str
    абстракція: str
    фізичний: str
