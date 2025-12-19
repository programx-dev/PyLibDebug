# Лабораторная работа №5: Отладка кодовой базы проекта на Python с помощью средств отладки

## Цель работы:
- Закрепление навыков работы с отладчиком
- Формирование понимания типовых логических и runtime-ошибок
- Освоение методики поиска, анализа и устранения ошибок
- Развитие умения объяснять причину некорректного поведения программы

## Исходный проект:
Используется модифицированная версия кода из лабораторной работы №4 с намеренно внесенными ошибками. [https://github.com/programx-dev/PyLib.git](https://github.com/programx-dev/PyLib.git). Также я приложил файлы `main.py` и `book_collection.py` в которых в комментариях со строкой "BUG" указаны блоки кода с ошибками, если нужно будет протестировать, что ошибки достигаются, то следует проделать следующие шаги:
1. Скопировать репозиторий из лабораторной работы №4:
    ```bash
    git clone https://github.com/programx-dev/PyLib.git
    ```
2. Перейти в скопированную директорию
3. Заменить файлы `main.py` и `book_collection.py`, расположенные в папке `src/` на те, которые предоставлены в этой лабораторной работе
4. Заменить работающие строки кода, на те, которые предложены в комментариях с "BUG"
5. Использую команды по запуску из инструкции `README.md` лабораторной работы №4, запустить проект и наблюдать за ошибками

## Скриншоты:
Все скриншоты для доказательств лежат в папке `screenshots/`, в них показаны точки останова, значения локальных переменных и стек вызовов. Именовались по шаблону `error<НОМЕР_ОШИБКИ>_<locals/breakpoint>.png`.

---

## Ошибка 1 - Ошибка границы цикла

**Место:** `main.py`, функция `run_simulation`, цикл `for step in range(1, steps + 2)`

**Симптом:** Симуляция выполняется на один шаг больше, чем указано пользователем.

**Как воспроизвести:** 
1. В `main.py` изменить строку `for step in range(1, steps + 1):` на `for step in range(1, steps + 2):`.
2. Запустить симуляцию с `steps=5`.
3. В логе будет 6 строк `[Шаг N]`.

**Отладка:**
1. Установите точку останова на строке `for step in range(1, steps + 2):` в файле `main.py`.
2. Запустите отладку с параметрами `steps=5`, `seed=42`.
3. В панели отладчика наблюдать за переменной `steps`.
4. При пошаговом выполнении видно, что `range(1, 7)` генерирует 6 итераций (1, 2, 3, 4, 5, 6), но требовалось 5 шагов (1, 2, 3, 4, 5).

**Причина:**
Использовано `range(1, steps + 2)` вместо `range(1, steps + 1)`, что приводит к выполнению на один шаг больше.

**Исправление:**
Заменить на `for step in range(1, steps + 1):`.

**Проверка:**
После исправления при `steps=5` симуляция выполняет ровно 5 шагов.

**Доказательства:**
- `error1_breakpoint.png`
- `error1_locals.png`

---

## Ошибка 2 - Изменение пользовательской коллекции во время итерации

**Место:** `book_collection.py`, метод `_notify_listeners`

**Симптом:** Один из слушателей (`listener_B`) не срабатывает, если другой слушатель (`listener_A`) удаляет его из списка во время итерации.

**Как воспроизвести:**
1. В `book_collection.py` изменить строку `for fn in list(self._listeners):` на `for fn in self._listeners:`.
2. В `main.py` добавить в функцию `run_simulation` следующий код перед `initial = rng.sample(pool, k=5)`:
   ```python
   notified_entities = {"A": False, "B": False}

   def listener_A(action: str, book: Book):
       logger.info("Сработал listener_A (должен сработать)")
       notified_entities["A"] = True
       if listener_B in lib.books._listeners:
           logger.info("listener_A удаляет listener_B")
           lib.books._listeners.remove(listener_B)

   def listener_B(action: str, book: Book):
       logger.info("Сработал listener_B (может быть пропущен)")
       notified_entities["B"] = True

   lib.books.add_listener(listener_A)
   lib.books.add_listener(listener_B)
   ```
3. Запустить симуляцию с любыми параметрами.

**Отладка:**
1. Установлена точка останова на строке `for fn in self._listeners:` в `book_collection.py`.
2. В отладчике видно, что `self._listeners` содержит `[listener_A, listener_B]`.
3. При выполнении `listener_A` в логе печатается сообщение "listener_A удаляет listener_B".
4. `listener_B` не срабатывает, и в конце симуляции переменная `notified_entities['B']` остаётся `False`.

**Причина:**
Итерация происходит по изменяемому списку `self._listeners`. Когда `listener_A` удаляет `listener_B` из списка во время итерации, итератор не находит следующий элемент, и `listener_B` не будет вызван.

**Исправление:**
Заменено на `for fn in list(self._listeners):`, чтобы итерироваться по копии списка.

**Проверка:**
После исправления `listener_B` срабатывает, и `notified_entities['B']` становится `True`.

**Доказательства:**
- `error2_locals.png`
- `error2.1_breakpoint.png`
- `error2.2_breakpoint.png`

## Ошибка 3 - Использование изменяемого значения по умолчанию

**Место:** `book_collection.py`, метод `__init__`.

**Симптом:** Все экземпляры `BookCollection`, созданные без аргумента `books`, разделяют одну и ту же коллекцию книг.

**Как воспроизвести:**
1. В `book_collection.py` изменить строку `def __init__(self, books: Iterable[Book] | None = None):` на `def __init__(self, books: list[Book] | None = []):`.
2. Также изменить `self._books: list[Book] = list(books) if books is not None else []` на `self._books: list[Book] = books if books is not None else []`.
3. Запустить симуляцию или создать два экземпляра `BookCollection` вручную:
    ```python
    c1 = BookCollection()
    c2 = BookCollection()

    c1.add(Book("Test", "Author", 2023, "Test", "0"))

    print(len(c2))  # выведет 1, а не 0
    ```

**Отладка:**
1. Установить точку останова сразу после создания `c1` и `c2`.
2. В окне отладчика сравнить `c1._books` и `c2._books`.
3. ID объектов совпадают, значит, используется один и тот же объект списка.

**Причина:**
Использование изменяемого объекта `[]` в качестве значения по умолчанию приводит к его использованию между всеми вызовами функции. Присваивание `self._books = books` без копирования делает все экземпляры зависимыми от одного списка.

**Исправление:**
Заменено на `def __init__(self, books: Iterable[Book] | None = None):` и `self._books: list[Book] = list(books) if books is not None else []`.

**Проверка:**
После исправления `c1` и `c2` имеют независимые списки.

**Доказательства:**
- `error3_locals.png`
- `error3.1_breakpoint.png`
- `error3.2_breakpoint.png`

---

## Ошибка 4 - Сравнение через `is` вместо `==`

**Место:** `book_collection.py`, метод `remove`.

**Симптом:** Удаление книги по объекту может не сработать даже если объекты эквивалентны.

**Как воспроизвести:**
1. В `book_collection.py` изменить строку `if b == book_or_isbn:` на `if b is book_or_isbn:`.
2. Запустить симуляцию или создать код:
    ```python
    b1 = Book("Test", "Author", 2023, "Test", "0")
    b2 = Book("Test", "Author", 2023, "Test", "0")

    collection = BookCollection()

    collection.add(b1)
    removed = collection.remove(b2)  # попытка удалить b2

    print(removed)  # выведет None
    print(len(collection))  # выведет 1, а не 0
    ```

**Отладка:**
1. Установить точку останова в методе `remove` на строке `if b is book_or_isbn:`.
2. Запустите отладку.
3. В окне отладчика проверьте `b is book_or_isbn` и `b == book_or_isbn`.
4. `b is book_or_isbn` вернёт `False`, а `b == book_or_isbn` - `True`.

**Причина:**
Использование оператора `is` проверяет идентичность объектов, а не их равенство. Две разные инстанции `Book` с одинаковыми данными не будут равны через `is`.

**Исправление:**
Заменено на `if b == book_or_isbn:`.

**Проверка:**
Удаление по эквивалентному объекту теперь работает.

**Доказательства:**
- `error4_locals.png`
- `error4.1_breakpoint.png`
- `error4.2_breakpoint.png`

---

## Ошибка 5 - Бесконечная рекурсия

**Место:** `book_collection.py`, метод `__contains__`.

**Симптом:** Программа аварийно завершается с `RecursionError: maximum recursion depth exceeded`.

**Как воспроизвести:**
1. В `book_collection.py` изменить строку `return any(b.isbn == item.isbn for b in self._books)` в `__contains__` (для случая `isinstance(item, Book)`) на `return self.__contains__(item)`.
2. Запустить симуляцию. При первой попытке добавить книгу (`lib.add_book(b)`) сработает `if book in self:`, что вызовет `__contains__`, что вызовет рекурсию.

**Отладка:**
1. Установить точку останова на строке `return self.__contains__(item)`.
2. Запустить отладку.
3. Следить за стеком вызовов, пока `__contains__` растёт до `RecursionError`.

**Причина:**
Метод `__contains__` вызывает себя, создавая бесконечную рекурсию, вместо выполнения логики проверки.

**Исправление:**
Вернуть оригинальный код: `return any(...)`.

**Проверка:**
После исправления симуляция завершается без ошибки.

**Доказательства:**
- `error5_locals.png`
- `error5_breakpoint.png`
- Вывод ошибки в консоль:
    ```bash
    File "/home/pc/labs_py/laba_5/src/book_collection.py", line 43, in __contains__
        return self.__contains__(item) #return any(b.isbn == item.isbn for b in self._books) # BUG: 
            ^^^^^^^^^^^^^^^^^^^^^^^
    File "/home/pc/labs_py/laba_5/src/book_collection.py", line 43, in __contains__
        return self.__contains__(item) #return any(b.isbn == item.isbn for b in self._books) # BUG: 
            ^^^^^^^^^^^^^^^^^^^^^^^
    File "/home/pc/labs_py/laba_5/src/book_collection.py", line 43, in __contains__
        return self.__contains__(item) #return any(b.isbn == item.isbn for b in self._books) # BUG: 
            ^^^^^^^^^^^^^^^^^^^^^^^
    [Previous line repeated 991 more times]
    RecursionError: maximum recursion depth exceeded
    ```

---

## Заключение

В ходе лабораторной работы были успешно:
- Внесены 5 различных типовых ошибок в код.
- Проанализированы ошибки с использованием отладчика VS Code.
- Применены различные методы отладки: точки останова, пошаговое выполнение, анализ переменных и стека вызовов.
- Ошибки исправлены, и поведение программы стало корректным.
