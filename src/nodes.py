"""Узлы синтаксического дерева учебного конфигурационного языка."""

from dataclasses import dataclass


@dataclass
class Entry:
    """Элемент словаря: имя : значение."""

    name: str
    value: object
    line: int


@dataclass
class Dictionary:
    """Словарь $[ имя : значение, ... ]."""

    entries: list
    line: int
