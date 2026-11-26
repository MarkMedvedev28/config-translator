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


@dataclass
class Definition:
    """Объявление константы: (def имя значение)."""

    name: str
    value: object
    line: int


@dataclass
class Reference:
    """Имя константы внутри выражения ^{...}."""

    name: str
    line: int


@dataclass
class Operator:
    """Операция или функция внутри выражения: +, -, *, sqrt."""

    symbol: str
    line: int


@dataclass
class Expression:
    """Константное выражение в постфиксной форме: ^{элементы}."""

    items: list
    line: int
