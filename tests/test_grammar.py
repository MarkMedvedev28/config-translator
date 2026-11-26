"""Тесты синтаксического разбора: числа, строки, словари, комментарии."""

import os
import sys
import unittest

import pyparsing as pp

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))

from grammar import parse  # noqa: E402
from nodes import Dictionary  # noqa: E402


def entries(node):
    """Возвращает элементы словаря в виде {имя: значение}."""
    return {entry.name: entry.value for entry in node.entries}


class NumberTest(unittest.TestCase):
    """Числа: [+-]?([1-9][0-9]*|0)."""

    def test_numbers(self):
        """Целые числа со знаком и без."""
        self.assertEqual(parse("0 7 42 -15 +3 -0"), [0, 7, 42, -15, 3, 0])

    def test_leading_zero(self):
        """Ведущие нули запрещены."""
        with self.assertRaises(pp.ParseBaseException):
            parse("007")

    def test_sign_without_digits(self):
        """Знак без цифр не является числом."""
        with self.assertRaises(pp.ParseBaseException):
            parse("-")


class StringTest(unittest.TestCase):
    """Строки: q(текст)."""

    def test_strings(self):
        """Строки с пробелами, пустые, со спецсимволами."""
        self.assertEqual(parse("q(hello world) q() q(a<b & c>d)"),
                         ["hello world", "", "a<b & c>d"])

    def test_unicode(self):
        """Строки могут содержать кириллицу."""
        self.assertEqual(parse("q(Привет)"), ["Привет"])

    def test_unclosed(self):
        """Незакрытая строка — синтаксическая ошибка."""
        with self.assertRaises(pp.ParseBaseException):
            parse("q(no end")


class DictionaryTest(unittest.TestCase):
    """Словари: $[ имя : значение, ... ]."""

    def test_flat(self):
        """Словарь с числом и строкой."""
        node = parse("$[ port : 8080, host : q(localhost) ]")[0]
        self.assertIsInstance(node, Dictionary)
        self.assertEqual(entries(node), {"port": 8080, "host": "localhost"})

    def test_empty_and_trailing_comma(self):
        """Пустой словарь и запятая после последнего элемента."""
        self.assertEqual(parse("$[]")[0].entries, [])
        self.assertEqual(entries(parse("$[ a : 1, ]")[0]), {"a": 1})

    def test_nested(self):
        """Словари вкладываются друг в друга на любую глубину."""
        node = parse("$[ a : $[ b : $[ c : 1 ] ] ]")[0]
        inner = entries(entries(node)["a"])["b"]
        self.assertEqual(entries(inner), {"c": 1})

    def test_line_numbers(self):
        """Для элементов запоминается номер строки."""
        node = parse("$[\n  a : 1,\n  b : 2\n]")[0]
        self.assertEqual([e.line for e in node.entries], [2, 3])

    def test_errors(self):
        """Ошибки указывают на место внутри словаря."""
        cases = {"$[ a 1 ]": (1, 6), "$[ a : 1 b : 2 ]": (1, 10),
                 "$[ a : 1": (1, 9), "$[\n a : ,\n]": (2, 6),
                 "$[ 1a : 2 ]": (1, 4)}
        for text, position in cases.items():
            with self.subTest(text=text):
                with self.assertRaises(pp.ParseBaseException) as error:
                    parse(text)
                self.assertEqual((error.exception.lineno,
                                  error.exception.col), position)


class CommentTest(unittest.TestCase):
    """Однострочные комментарии: # ..."""

    def test_comments(self):
        """Комментарии в начале, в конце и внутри словаря пропускаются."""
        text = "# header\n$[ a : 1, # first\n b : 2 ] # end\n# last"
        self.assertEqual(entries(parse(text)[0]), {"a": 1, "b": 2})

    def test_only_comments(self):
        """Файл из одних комментариев пуст."""
        self.assertEqual(parse("# one\n# two\n"), [])


if __name__ == "__main__":
    unittest.main()
