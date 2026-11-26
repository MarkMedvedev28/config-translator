"""Грамматика учебного конфигурационного языка (вариант 22).

Синтаксический разбор выполняется библиотекой pyparsing: каждое правило
языка описано отдельным элементом грамматики, а действия разбора
(parse actions) превращают найденный текст в узлы дерева из nodes.py.
"""

import pyparsing as pp

from nodes import Dictionary, Entry

NUMBER_PATTERN = r"[+-]?(?:[1-9][0-9]*|0)(?![0-9])"
NAME_PATTERN = r"[a-zA-Z]+"
STRING_PATTERN = r"q\((?P<text>[^)]*)\)"


def make_number():
    """Число: [+-]?([1-9][0-9]*|0)."""
    number = pp.Regex(NUMBER_PATTERN).set_name("number")
    number.set_parse_action(lambda tokens: int(tokens[0]))
    return number


def make_string():
    """Строка: q(текст)."""
    string = pp.Regex(STRING_PATTERN).set_name("string q(...)")
    string.set_parse_action(lambda tokens: tokens.text)
    return string


def make_name():
    """Имя: [a-zA-Z]+."""
    return pp.Regex(NAME_PATTERN).set_name("name")


def make_dictionary(value, name):
    """Словарь: $[ имя : значение, ... ] (допускается запятая в конце).

    Оператор '-' запрещает откат после '$[' и ':', поэтому ошибка
    указывает на место внутри словаря, а не на его начало.
    """
    entry = name - pp.Suppress(":") - value
    entry.set_parse_action(
        lambda text, loc, tokens: Entry(tokens[0], tokens[1],
                                        pp.lineno(loc, text)))
    entries = pp.Opt(pp.DelimitedList(entry, allow_trailing_delim=True))
    dictionary = pp.Suppress("$[") - pp.Group(entries) - pp.Suppress("]")
    dictionary.set_name("dictionary $[...]")
    dictionary.set_parse_action(
        lambda text, loc, tokens: Dictionary(list(tokens[0]),
                                             pp.lineno(loc, text)))
    return dictionary


def build_grammar():
    """Строит грамматику всего файла конфигурации.

    Файл — последовательность значений. Однострочные комментарии
    (# до конца строки) пропускаются в любом месте.
    """
    name = make_name()
    value = pp.Forward().set_name("value")
    value <<= (make_number() | make_string()
               | make_dictionary(value, name)).set_name("value")
    program = pp.ZeroOrMore(~pp.StringEnd() - value) + pp.StringEnd()
    program.ignore(pp.python_style_comment)
    return program


GRAMMAR = build_grammar()


def parse(text):
    """Разбирает текст конфигурации и возвращает список узлов верхнего уровня.

    При синтаксической ошибке выбрасывает pyparsing.ParseBaseException.
    """
    return list(GRAMMAR.parse_string(text, parse_all=True))
