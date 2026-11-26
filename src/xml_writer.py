"""Преобразование вычисленных значений в XML.

Корневой элемент — <config>. Каждое значение верхнего уровня
записывается элементом <value>, элемент словаря — элементом с именем
ключа. Тип значения указывается атрибутом type:

    <config>
      <value type="dict">
        <port type="number">8080</port>
        <host type="string">localhost</host>
      </value>
    </config>
"""

import xml.etree.ElementTree as ET

from evaluator import is_number

ROOT_TAG = "config"
VALUE_TAG = "value"
INDENT = "  "
DECLARATION = '<?xml version="1.0" encoding="UTF-8"?>'


def fill(element, value):
    """Записывает значение в элемент: тип в атрибут, данные внутрь."""
    if isinstance(value, dict):
        element.set("type", "dict")
        for name, item in value.items():
            fill(ET.SubElement(element, name), item)
    elif is_number(value):
        element.set("type", "number")
        element.text = repr(value)
    else:
        element.set("type", "string")
        element.text = value


def to_xml(values):
    """Возвращает XML-документ для списка значений верхнего уровня."""
    root = ET.Element(ROOT_TAG)
    for value in values:
        fill(ET.SubElement(root, VALUE_TAG), value)
    ET.indent(root, space=INDENT)
    return DECLARATION + "\n" + ET.tostring(root, encoding="unicode")
