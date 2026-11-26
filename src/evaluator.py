"""Вычисления на этапе трансляции: константы и постфиксные выражения."""

import math

from nodes import (Definition, Dictionary, Expression, Operator,
                   Reference)

SQRT = "sqrt"
UNARY_OPERATORS = {SQRT: 1}
BINARY_ARITY = 2
SINGLE_RESULT = 1
MIN_SQRT_ARGUMENT = 0


class TranslationError(Exception):
    """Ошибка трансляции с номером строки исходного текста."""

    def __init__(self, message, line):
        """Сохраняет сообщение и номер строки."""
        super().__init__(f"line {line}: {message}")
        self.line = line


def is_number(value):
    """Проверяет, что значение — число (int или float)."""
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def describe(value):
    """Возвращает название типа значения для сообщений об ошибках."""
    if is_number(value):
        return "number"
    if isinstance(value, str):
        return "string"
    return "dictionary"


def normalize(number):
    """Целый результат sqrt (4.0) записывается как целое число (4)."""
    if isinstance(number, float) and number.is_integer():
        return int(number)
    return number


def add(left, right, line):
    """Сложение чисел или объединение двух строк."""
    if is_number(left) and is_number(right):
        return left + right
    if isinstance(left, str) and isinstance(right, str):
        return left + right
    raise TranslationError(
        f"cannot add {describe(left)} and {describe(right)}", line)


def arithmetic(symbol, left, right, line):
    """Вычитание и умножение — только для чисел."""
    if not (is_number(left) and is_number(right)):
        raise TranslationError(
            f"operator '{symbol}' needs numbers, got {describe(left)} "
            f"and {describe(right)}", line)
    return left - right if symbol == "-" else left * right


def square_root(value, line):
    """Квадратный корень из неотрицательного числа."""
    if not is_number(value):
        raise TranslationError(f"sqrt needs a number, got {describe(value)}",
                               line)
    if value < MIN_SQRT_ARGUMENT:
        raise TranslationError(f"sqrt of negative number {value}", line)
    return normalize(math.sqrt(value))


class Evaluator:
    """Вычисляет значения, запоминая объявленные константы."""

    def __init__(self):
        """Создаёт пустую таблицу констант."""
        self.constants = {}

    def run(self, statements):
        """Выполняет объявления и возвращает вычисленные значения."""
        values = []
        for statement in statements:
            if isinstance(statement, Definition):
                self.define(statement)
            else:
                values.append(self.evaluate(statement))
        return values

    def define(self, definition):
        """Объявляет константу; повторное объявление — ошибка."""
        if definition.name in self.constants:
            raise TranslationError(
                f"constant '{definition.name}' is already defined",
                definition.line)
        self.constants[definition.name] = self.evaluate(definition.value)

    def evaluate(self, node):
        """Вычисляет значение: число, строку, словарь или выражение."""
        if isinstance(node, Dictionary):
            return self.evaluate_dictionary(node)
        if isinstance(node, Expression):
            return self.compute(node)
        return node

    def evaluate_dictionary(self, node):
        """Вычисляет словарь; повторяющиеся имена — ошибка."""
        result = {}
        for entry in node.entries:
            if entry.name in result:
                raise TranslationError(
                    f"duplicate key '{entry.name}' in dictionary", entry.line)
            result[entry.name] = self.evaluate(entry.value)
        return result

    def lookup(self, reference):
        """Возвращает значение константы по имени."""
        if reference.name not in self.constants:
            raise TranslationError(
                f"constant '{reference.name}' is not defined", reference.line)
        return self.constants[reference.name]

    def compute(self, expression):
        """Вычисляет постфиксное выражение с помощью стека."""
        stack = []
        for item in expression.items:
            if isinstance(item, Reference):
                stack.append(self.lookup(item))
            elif isinstance(item, Operator):
                stack.append(self.apply(item, stack))
            else:
                stack.append(item)
        if len(stack) != SINGLE_RESULT:
            raise TranslationError(
                f"expression must give exactly one value, got {len(stack)}",
                expression.line)
        return stack[0]

    def apply(self, operator, stack):
        """Снимает операнды со стека и применяет операцию."""
        arity = UNARY_OPERATORS.get(operator.symbol, BINARY_ARITY)
        if len(stack) < arity:
            raise TranslationError(
                f"'{operator.symbol}' needs {arity} operand(s), "
                f"stack has {len(stack)}", operator.line)
        if operator.symbol == SQRT:
            return square_root(stack.pop(), operator.line)
        right, left = stack.pop(), stack.pop()
        if operator.symbol == "+":
            return add(left, right, operator.line)
        return arithmetic(operator.symbol, left, right, operator.line)
