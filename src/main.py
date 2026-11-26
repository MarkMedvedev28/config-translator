"""Транслятор учебного конфигурационного языка в XML (вариант 22).

Текст конфигурации читается из стандартного ввода, результат на языке
XML выводится в стандартный вывод, ошибки — в стандартный поток ошибок.
"""

import argparse
import sys

import pyparsing as pp

from evaluator import Evaluator, TranslationError
from grammar import parse
from xml_writer import to_xml

UTF8 = "utf-8"


def translate(text):
    """Переводит текст конфигурации в XML."""
    return to_xml(Evaluator().run(parse(text)))


def format_syntax_error(error):
    """Формирует сообщение о синтаксической ошибке с указателем места."""
    pointer = " " * (error.col - 1) + "^"
    return (f"syntax error: line {error.lineno}, column {error.col}: "
            f"{error.msg}\n  {error.line}\n  {pointer}")


def use_utf8():
    """Включает UTF-8 для ввода и вывода (кириллица в Windows)."""
    for stream in (sys.stdin, sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding=UTF8)


def main(argv=None):
    """Точка входа: stdin -> XML -> stdout. Возвращает код завершения."""
    argparse.ArgumentParser(
        prog="main.py",
        description="Транслятор учебного конфигурационного языка в XML. "
                    "Читает stdin, пишет stdout.").parse_args(argv)
    use_utf8()
    try:
        print(translate(sys.stdin.read()))
    except pp.ParseBaseException as error:
        print(format_syntax_error(error), file=sys.stderr)
        return 1
    except TranslationError as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
