import logging
import random
import sys

from src.books import AudioBook, Book, EBook
from src.library import Library
# from src.book_collection import BookCollection # BUG:

# настройка логгирования
logger = logging.getLogger("LibraryLogger")
logger.setLevel(logging.INFO)
formatter = logging.Formatter("%(message)s")
console_handler = logging.StreamHandler(sys.stdout)
console_handler.setLevel(logging.INFO)
console_handler.setFormatter(formatter)
logger.addHandler(console_handler)


def _sample_books() -> list[Book]:
    """
    Возвращает список книг разных типов с русскими и международными авторами/названиями.
    """
    return [
        Book("Властелин колец", "Дж.Р.Р. Толкин", 1954, "Фэнтези", "978-5-17-000001"),
        EBook(
            "Python для начинающих",
            "Дэн Бадер",
            2017,
            "Программирование",
            "978-5-17-000002",
            2.5,
            "epub",
        ),
        AudioBook(
            "Глубокое обучение",
            "Иэн Гудфеллоу",
            2016,
            "AI",
            "978-5-17-000003",
            900,
            "Иван Петров",
        ),
        Book("1984", "Джордж Оруэлл", 1949, "Дистопия", "978-5-17-000004"),
        EBook(
            "Чистый код",
            "Роберт Мартин",
            2008,
            "Программирование",
            "978-5-17-000005",
            1.8,
            "pdf",
        ),
        AudioBook(
            "Сапиенс: Краткая история человечества",
            "Юваль Ной Харари",
            2011,
            "Нон-фикшн",
            "978-5-17-000006",
            1200,
            "Анна Иванова",
        ),
        Book(
            "Маленький принц",
            "Антуан де Сент-Экзюпери",
            1943,
            "Детская литература",
            "978-5-17-000007",
        ),
        Book(
            "Прекрасный новый мир", "Олдос Хаксли", 1932, "Дистопия", "978-5-17-000008"
        ),
        Book("Война и мир", "Лев Толстой", 1869, "Классика", "978-5-17-000009"),
        Book(
            "Преступление и наказание",
            "Фёдор Достоевский",
            1866,
            "Классика",
            "978-5-17-000010",
        ),
    ]


def run_simulation(steps: int = 20, seed: int | None = None) -> None:
    """
    Симулятор работы библиотеки с расширенным тестированием.
    """
    rng = random.Random(seed)
    lib = Library("Главная библиотека")
    pool = _sample_books()
    
    
    # BUG:
    # c1 = BookCollection()
    # c2 = BookCollection()
    
    # c1.add(Book("Test", "Author", 2023, "Test", "0"))
    
    # print(len(c2)) # выведет 1, а не 0
    #
    
    # BUG:
    # b1 = Book("Test", "Author", 2023, "Test", "0")
    # b2 = Book("Test", "Author", 2023, "Test", "0")
    
    # collection = BookCollection()
    
    # collection.add(b1)
    # removed = collection.remove(b2)  # попытка удалить b2
    
    # print(removed)  # выведет None
    # print(len(collection))  # выведет 1, а не 0
    #

    # BUG:
    # notified_entities = {"A": False, "B": False}

    # def listener_A(action: str, book: Book):
    #     logger.info("Сработал listener_A (должен сработать)")
    #     notified_entities["A"] = True

    #     if listener_B in lib.books._listeners:
    #         logger.info("listener_A удаляет listener_B")
    #         lib.books._listeners.remove(listener_B)

    # def listener_B(action: str, book: Book):
    #     logger.info("Сработал listener_B (может быть пропущен)")
    #     notified_entities["B"] = True

    # lib.books.add_listener(listener_A)
    # lib.books.add_listener(listener_B)
    #

    initial = rng.sample(pool, k=5)
    for b in initial:
        lib.add_book(b)

    logger.info(f"[Начало] {lib} с книгами: {lib.books.to_list()}")

    events = [
        "add_book",
        "remove_random",
        "search_author",
        "search_genre",
        "search_year",
        "search_isbn",
        "search_audio_duration",
        "search_ebook_format",
        "get_missing_by_isbn",
    ]

    for step in range(1, steps + 1):  # BUG: for step in range(1, steps + 2):
        ev = rng.choice(events)
        logger.info(f"[Шаг {step}] Событие: {ev}.")

        try:
            if ev == "add_book":
                candidate = rng.choice(pool)
                lib.add_book(candidate)
                logger.info(f"Добавлена книга: {candidate}.")

            elif ev == "remove_random":
                if len(lib.books) == 0:
                    logger.info("Нет книг для удаления.")
                else:
                    book = rng.choice(lib.books.to_list())
                    removed = lib.remove_book_by_isbn(book.isbn)
                    logger.info(f"Удалена книга: {removed}.")

            elif ev == "search_author":
                author = rng.choice([b.author for b in pool] + ["Неизвестный автор"])
                results = lib.find_by_author(author)
                logger.info(
                    f"Поиск по автору '{author}'. Найдено {len(results)} книг: {results}."
                )

            elif ev == "search_genre":
                genre = rng.choice([b.genre for b in pool] + ["Мистика"])
                results = lib.find_by_genre(genre)
                logger.info(
                    f"Поиск по жанру '{genre}'. Найдено {len(results)} книг: {results}."
                )

            elif ev == "search_year":
                year = rng.choice([b.year for b in pool] + [1900])
                results = lib.find_by_year(year)
                logger.info(
                    f"Поиск по году {year}. Найдено {len(results)} книг: {results}."
                )

            elif ev == "search_isbn":
                isbn = rng.choice([b.isbn for b in pool] + ["999-9-99-999999-9"])
                b = lib.find_by_isbn(isbn)
                if b:
                    logger.info(f"Поиск по ISBN '{isbn}': Найдена книга: {b}.")
                else:
                    logger.info(f"Поиск по ISBN '{isbn}': книга не найдена.")

            elif ev == "search_audio_duration":
                results = [
                    b
                    for b in lib.books
                    if isinstance(b, AudioBook) and b.duration_min > 1000
                ]
                logger.info(
                    f"Аудиокниги длительностью > 1000 мин: {len(results)} найдено: {results}."
                )

            elif ev == "search_ebook_format":
                results = [
                    b
                    for b in lib.books
                    if isinstance(b, EBook) and b.format.lower() == "epub"
                ]
                logger.info(
                    f"Электронные книги формата EPUB: {len(results)} найдено: {results}."
                )

            elif ev == "get_missing_by_isbn":
                fake_isbn = f"nonexistent-{rng.randint(1000, 9999)}"
                b = lib.find_by_isbn(fake_isbn)
                if b is None:
                    logger.info(
                        f"Поиск по несуществующему ISBN '{fake_isbn}': книга не найдена (корректно)."
                    )
                else:
                    logger.warning(f"Найден фиктивный ISBN: {b}!")

        except Exception as e:
            logger.error(f"ОШИБКА во время выполнения '{ev}': {e}")

    logger.info(
        f"[Конец] {lib} финальные книги ({len(lib.books)}): {lib.books.to_list()}"
    )


if __name__ == "__main__":
    steps = int(input("Введите число шагов для симуляции >>> "))
    seed = int(input("Введите число для seed >>> "))
    run_simulation(steps=steps, seed=seed)
