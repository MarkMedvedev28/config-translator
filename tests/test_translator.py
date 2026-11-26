"""Тесты вывода XML и консольной программы (stdin -> stdout)."""

import os
import subprocess
import sys
import unittest
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAIN = os.path.join(ROOT, "src", "main.py")
sys.path.insert(0, os.path.join(ROOT, "src"))

from main import translate  # noqa: E402

SUCCESS, FAILURE = 0, 1


def run_cli(text):
    """Запускает программу, подавая text на стандартный ввод."""
    return subprocess.run([sys.executable, MAIN], input=text.encode("utf-8"),
                          capture_output=True, check=False)


class XmlTest(unittest.TestCase):
    """Структура выходного XML."""

    def test_types(self):
        """Тип значения записывается в атрибут type."""
        root = ET.fromstring(translate("$[ n : 1, s : q(x), d : $[] ]"))
        value = root.find("value")
        self.assertEqual(value.get("type"), "dict")
        self.assertEqual([(child.tag, child.get("type"), child.text)
                          for child in value],
                         [("n", "number", "1"), ("s", "string", "x"),
                          ("d", "dict", None)])

    def test_nested(self):
        """Вложенные словари — вложенные элементы."""
        root = ET.fromstring(translate("$[ a : $[ b : $[ c : 7 ] ] ]"))
        self.assertEqual(root.find("value/a/b/c").text, "7")

    def test_several_values(self):
        """Каждое значение верхнего уровня — отдельный <value>."""
        root = ET.fromstring(translate("1 q(two) $[]"))
        self.assertEqual([v.get("type") for v in root], ["number", "string",
                                                         "dict"])

    def test_escaping(self):
        """Спецсимволы XML экранируются, текст не теряется."""
        root = ET.fromstring(translate("q(<a> & \"b\")"))
        self.assertEqual(root.find("value").text, "<a> & \"b\"")

    def test_expression_result(self):
        """В XML попадает результат выражения."""
        root = ET.fromstring(translate("(def a 2) $[ x : ^{a 3 *} ]"))
        self.assertEqual(root.find("value/x").text, "6")

    def test_empty_input(self):
        """Пустой ввод — пустой <config>."""
        self.assertEqual(len(ET.fromstring(translate("# nothing"))), 0)


class ExamplesTest(unittest.TestCase):
    """Примеры из папки examples переводятся в сохранённый XML."""

    def test_examples(self):
        """Результат совпадает с examples/<имя>.xml."""
        for name in ("web_server", "greenhouse"):
            with self.subTest(example=name):
                base = os.path.join(ROOT, "examples", name)
                with open(base + ".conf", encoding="utf-8") as file:
                    source = file.read()
                with open(base + ".xml", encoding="utf-8") as file:
                    expected = file.read().strip()
                self.assertEqual(translate(source), expected)


class CliTest(unittest.TestCase):
    """Консольная программа."""

    def test_stdin_to_stdout(self):
        """Конфигурация из stdin, XML в stdout, код 0."""
        result = run_cli("$[ name : q(Сервер) ]")
        self.assertEqual(result.returncode, SUCCESS)
        root = ET.fromstring(result.stdout.decode("utf-8"))
        self.assertEqual(root.find("value/name").text, "Сервер")

    def test_syntax_error(self):
        """Синтаксическая ошибка — сообщение в stderr и код 1."""
        result = run_cli("$[\n  a : 1,\n  b 2\n]")
        self.assertEqual(result.returncode, FAILURE)
        self.assertEqual(result.stdout, b"")
        self.assertIn("line 3, column 5", result.stderr.decode("utf-8"))

    def test_translation_error(self):
        """Ошибка вычисления — сообщение в stderr и код 1."""
        result = run_cli("^{x}")
        self.assertEqual(result.returncode, FAILURE)
        self.assertIn("constant 'x' is not defined",
                      result.stderr.decode("utf-8"))


if __name__ == "__main__":
    unittest.main()
