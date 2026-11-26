"""Тесты констант и постфиксных выражений на этапе трансляции."""

import os
import sys
import unittest

import pyparsing as pp

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))

from evaluator import Evaluator, TranslationError  # noqa: E402
from grammar import parse  # noqa: E402


def run(text):
    """Разбирает и вычисляет конфигурацию, возвращает список значений."""
    return Evaluator().run(parse(text))


class DefinitionTest(unittest.TestCase):
    """Объявление констант: (def имя значение)."""

    def test_definition_is_not_output(self):
        """Объявление само по себе значений не даёт."""
        self.assertEqual(run("(def a 1)"), [])

    def test_all_value_types(self):
        """Константой может быть число, строка, словарь и выражение."""
        text = ("(def n 5) (def s q(text)) (def d $[ x : 1 ]) "
                "(def e ^{n 2 *}) $[ n : ^{n}, s : ^{s}, d : ^{d}, e : ^{e} ]")
        self.assertEqual(run(text), [{"n": 5, "s": "text", "d": {"x": 1},
                                      "e": 10}])

    def test_redefinition(self):
        """Повторное объявление константы — ошибка."""
        with self.assertRaises(TranslationError):
            run("(def a 1)\n(def a 2)")

    def test_definition_syntax(self):
        """Неполное объявление — синтаксическая ошибка."""
        for text in ("(def a)", "(def 5 1)", "(def a 1"):
            with self.subTest(text=text):
                with self.assertRaises(pp.ParseBaseException):
                    parse(text)


class ExpressionTest(unittest.TestCase):
    """Константные выражения: ^{...} в постфиксной форме."""

    def test_operations(self):
        """Сложение, вычитание, умножение и sqrt."""
        cases = {"^{2 3 +}": 5, "^{10 4 -}": 6, "^{6 7 *}": 42,
                 "^{16 sqrt}": 4, "^{25 sqrt()}": 5, "^{5 -7 -}": 12}
        for text, expected in cases.items():
            with self.subTest(text=text):
                self.assertEqual(run(text), [expected])

    def test_sqrt_fraction(self):
        """Корень из неквадрата — дробное число."""
        self.assertAlmostEqual(run("^{2 sqrt}")[0], 1.41421356, places=6)

    def test_postfix_order(self):
        """(3 + 4) * 2 записывается как 3 4 + 2 *."""
        self.assertEqual(run("^{3 4 + 2 *}"), [14])

    def test_constants_in_expression(self):
        """Выражение использует константы, объявленные ранее."""
        self.assertEqual(run("(def a 3) (def b 4) ^{a a * b b * + sqrt}"),
                         [5])

    def test_string_concatenation(self):
        """+ объединяет две строки."""
        self.assertEqual(run("(def h q(host)) ^{h q(:80) +}"), ["host:80"])

    def test_nested_in_dictionary(self):
        """Выражения внутри вложенных словарей."""
        text = "(def k 2) $[ a : $[ b : ^{k 3 *}, c : $[ d : ^{k} ] ] ]"
        self.assertEqual(run(text), [{"a": {"b": 6, "c": {"d": 2}}}])

    def test_errors(self):
        """Ошибки вычисления сообщаются с номером строки."""
        cases = ["^{x}", "^{1 +}", "^{1 2}", "^{}", "^{-4 sqrt}",
                 "^{q(a) 1 +}", "(def s q(x)) ^{s 2 *}",
                 "(def d $[ a : 1 ]) ^{d 1 -}", "^{q(a) sqrt}"]
        for text in cases:
            with self.subTest(text=text):
                with self.assertRaises(TranslationError):
                    run(text)

    def test_error_line(self):
        """В ошибке указана строка выражения."""
        with self.assertRaises(TranslationError) as error:
            run("$[\n  a : 1,\n  b : ^{a}\n]")
        self.assertEqual(error.exception.line, 3)

    def test_unknown_operator(self):
        """Неизвестная операция — синтаксическая ошибка."""
        with self.assertRaises(pp.ParseBaseException):
            parse("^{1 2 /}")


class DictionaryValuesTest(unittest.TestCase):
    """Вычисление словарей."""

    def test_duplicate_key(self):
        """Повторяющееся имя в словаре — ошибка."""
        with self.assertRaises(TranslationError):
            run("$[ a : 1, a : 2 ]")

    def test_same_key_in_different_dictionaries(self):
        """Одинаковые имена в разных словарях допустимы."""
        self.assertEqual(run("$[ a : $[ a : 1 ] ]"), [{"a": {"a": 1}}])


if __name__ == "__main__":
    unittest.main()
