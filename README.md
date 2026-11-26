# Транслятор учебного конфигурационного языка в XML (вариант 22)

## 1. Общее описание

Инструмент командной строки, который переводит текст на учебном
конфигурационном языке в XML. Текст принимается из стандартного ввода,
результат выводится в стандартный вывод. Синтаксические ошибки и ошибки
вычисления выводятся в стандартный поток ошибок с номером строки,
программа завершается с кодом 1.

Язык реализации — Python 3. Синтаксический разбор выполняется
специализированной библиотекой **pyparsing**: каждое правило языка
описано элементом грамматики (`src/grammar.py`), а действия разбора
строят синтаксическое дерево (`src/nodes.py`). Константы и выражения
вычисляются на этапе трансляции (`src/evaluator.py`), после чего
результат записывается в XML (`src/xml_writer.py`).

```
текст --> pyparsing (grammar.py) --> дерево (nodes.py)
      --> вычисление констант и выражений (evaluator.py)
      --> XML (xml_writer.py) --> stdout
```

## 2. Описание языка и функций

### Конструкции языка

| Конструкция | Синтаксис | Пример |
|---|---|---|
| Комментарий | `#` до конца строки | `# настройки сервера` |
| Число | `[+-]?([1-9][0-9]*\|0)` | `8080`, `-2`, `+5`, `0` |
| Строка | `q(текст)` | `q(localhost)` |
| Словарь | `$[ имя : значение, ... ]` | `$[ port : 80, host : q(a) ]` |
| Имя | `[a-zA-Z]+` | `basePort` |
| Объявление константы | `(def имя значение)` | `(def base 8000)` |
| Константное выражение | `^{...}` в постфиксной форме | `^{base 80 +}` |

Значение — число, строка, словарь или константное выражение. Словари
вкладываются друг в друга на любую глубину, после последнего элемента
допускается запятая, пустой словарь — `$[]`. Строка не может содержать
символ `)`, так как он завершает строку. Числа с ведущими нулями (`007`)
и имена с цифрами (`co2`) — синтаксические ошибки.

Файл конфигурации — последовательность объявлений констант и значений.
Объявления в XML не попадают; каждое значение верхнего уровня становится
отдельным элементом `<value>`.

### Константные выражения

Выражение `^{...}` записывается в постфиксной (обратной польской) форме и
вычисляется при трансляции: числа, строки и имена констант кладутся
на стек, операция снимает со стека операнды и кладёт результат.
После вычисления на стеке должно остаться ровно одно значение.

| Операция | Действие | Пример | Результат |
|---|---|---|---|
| `+` | сложение чисел или объединение строк | `^{2 3 +}`, `^{q(a) q(b) +}` | `5`, `ab` |
| `-` | вычитание | `^{10 4 -}` | `6` |
| `*` | умножение | `^{6 7 *}` | `42` |
| `sqrt` или `sqrt()` | квадратный корень | `^{16 sqrt}`, `^{2 sqrt()}` | `4`, `1.4142135623730951` |

Выражение `(3 + 4) * 2` записывается как `^{3 4 + 2 *}`. Константа
используется в выражении по имени: `^{base}` — значение константы
`base`. Целый результат `sqrt` выводится без дробной части.

### Формат XML

```xml
<?xml version="1.0" encoding="UTF-8"?>
<config>
  <value type="dict">
    <port type="number">8080</port>
    <host type="string">localhost</host>
    <db type="dict">
      <pool type="dict" />
    </db>
  </value>
</config>
```

- `<config>` — корневой элемент;
- `<value>` — значение верхнего уровня;
- элемент словаря называется по имени ключа;
- атрибут `type` — тип значения: `number`, `string` или `dict`;
- символы `<`, `>`, `&` в строках экранируются.

### Ошибки

| Ошибка | Пример | Сообщение |
|---|---|---|
| Синтаксическая | `$[ a 1 ]` | `syntax error: line 1, column 6: Expected ':'` и указатель `^` |
| Неизвестная константа | `^{x}` | `error: line 1: constant 'x' is not defined` |
| Повторное объявление | `(def a 1) (def a 2)` | `constant 'a' is already defined` |
| Повтор ключа в словаре | `$[ a : 1, a : 2 ]` | `duplicate key 'a' in dictionary` |
| Не хватает операндов | `^{1 +}` | `'+' needs 2 operand(s), stack has 1` |
| Лишние значения | `^{1 2}` | `expression must give exactly one value, got 2` |
| Неверные типы | `^{q(a) 1 +}` | `cannot add string and number` |
| Корень из отрицательного | `^{-4 sqrt}` | `sqrt of negative number -4` |

### Модули и функции

| Модуль | Функции |
|---|---|
| `grammar.py` | `make_number`, `make_string`, `make_name`, `make_dictionary`, `make_operator`, `make_expression`, `make_definition` — правила pyparsing; `build_grammar` — грамматика файла; `parse(text)` — разбор текста в дерево |
| `nodes.py` | узлы дерева: `Entry`, `Dictionary`, `Definition`, `Reference`, `Operator`, `Expression` |
| `evaluator.py` | `Evaluator.run` — выполнение объявлений и вычисление значений; `compute` — вычисление выражения на стеке; `apply` — применение операции; `add`, `arithmetic`, `square_root` — операции; `TranslationError` — ошибка с номером строки |
| `xml_writer.py` | `to_xml(values)` — XML-документ; `fill` — запись значения в элемент |
| `main.py` | `translate(text)` — текст в XML; `main` — чтение stdin, вывод stdout, обработка ошибок |

## 3. Установка, запуск и тесты

Нужен Python 3.9+ и библиотека pyparsing:

```
pip install -r requirements.txt
```

Запуск (конфигурация из файла через перенаправление ввода):

```
run.bat < examples\web_server.conf                  Windows
./run.sh < examples/web_server.conf                 Linux/macOS
python src/main.py < examples/greenhouse.conf > out.xml
```

Тесты (покрывают все конструкции языка, их вложенность и ошибки):

```
python -m unittest discover -s tests -v
```

| Файл | Что проверяется |
|---|---|
| `tests/test_grammar.py` | числа, строки, словари и их вложенность, комментарии, позиции синтаксических ошибок |
| `tests/test_evaluator.py` | объявления констант, операции `+ - * sqrt`, выражения во вложенных словарях, ошибки вычисления |
| `tests/test_translator.py` | структура XML, экранирование, примеры из `examples`, запуск программы через stdin/stdout |

## 4. Примеры использования

### Пример 1. Веб-сервер интернет-магазина

`examples/web_server.conf`:

```
# Конфигурация веб-сервера интернет-магазина
(def basePort 8000)
(def domain q(shop.example.ru))
(def workers 4)

$[
    server : $[
        host : ^{domain},
        port : ^{basePort 80 +},
        adminPort : ^{basePort 443 +},
        workers : ^{workers},
        threads : ^{workers 8 *},      # потоков на всех воркерах
    ],
    database : $[
        url : ^{q(postgres://db.) domain +},
        pool : $[ min : 2, max : ^{workers 5 *} ],
        timeout : 30,
    ],
    cache : $[
        enabled : 1,
        sizeMb : 512,
        ttl : ^{60 60 *},              # один час в секундах
    ],
    logging : $[
        level : q(INFO),
        format : q(%time% [%level%] %message%),
    ],
]
```

`run.bat < examples\web_server.conf` (полный результат —
`examples/web_server.xml`):

```xml
<?xml version="1.0" encoding="UTF-8"?>
<config>
  <value type="dict">
    <server type="dict">
      <host type="string">shop.example.ru</host>
      <port type="number">8080</port>
      <adminPort type="number">8443</adminPort>
      <workers type="number">4</workers>
      <threads type="number">32</threads>
    </server>
    <database type="dict">
      <url type="string">postgres://db.shop.example.ru</url>
      <pool type="dict">
        <min type="number">2</min>
        <max type="number">20</max>
      </pool>
      <timeout type="number">30</timeout>
    </database>
    ...
  </value>
</config>
```

### Пример 2. Контроллер умной теплицы

`examples/greenhouse.conf`:

```
# Конфигурация контроллера умной теплицы
(def side 12)                  # сторона квадратной теплицы, м
(def area ^{side side *})      # площадь, м2
(def sensorsPerZone 3)

$[
    greenhouse : $[
        name : q(Теплица №1 — томаты),
        areaM : ^{area},
        diagonalM : ^{side side * side side * + sqrt},
        zones : 4,
        sensors : ^{4 sensorsPerZone *},
    ],
    climate : $[
        temperature : $[ day : 24, night : 18, delta : ^{24 18 -} ],
        humidity : $[ min : 60, max : 80 ],
        carbonPpm : 800,
    ],
    irrigation : $[
        litersPerM : 5,
        totalLiters : ^{area 5 *},
        schedule : q(06:00, 18:00),
        sensorOffset : -2,
    ],
]
```

`run.bat < examples\greenhouse.conf` (полный результат —
`examples/greenhouse.xml`):

```xml
<?xml version="1.0" encoding="UTF-8"?>
<config>
  <value type="dict">
    <greenhouse type="dict">
      <name type="string">Теплица №1 — томаты</name>
      <areaM type="number">144</areaM>
      <diagonalM type="number">16.97056274847714</diagonalM>
      <zones type="number">4</zones>
      <sensors type="number">12</sensors>
    </greenhouse>
    ...
  </value>
</config>
```

### Пример 3. Сообщение об ошибке

```
> echo $[ port : 80 host : q(a) ] | run.bat
syntax error: line 1, column 14: Expected ']'
  $[ port : 80 host : q(a) ]
               ^
```

## Структура репозитория

```
src/          исходный код транслятора
tests/        модульные тесты
examples/     примеры конфигураций и результаты в XML
run.bat       запуск в Windows
run.sh        запуск в Linux/macOS
requirements.txt
```
