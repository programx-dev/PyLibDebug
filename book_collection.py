from typing import Callable, Iterable

from src.books import Book


class BookCollection:
    """
    Списковая коллекция книг, реализована через композицию list.
    Поддерживает индексы, срезы, итерацию, добавление/удаление.
    Позволяет регистрировать слушателей изменений: функции вызываются при add/remove.
    """
    
    # BUG:
    # def __init__(self, books: list[Book] | None = []):
    #     self._books: list[Book] = books if books is not None else []
    #     self._listeners: list[Callable[[str, Book], None]] = []
    #
    
    
    def __init__(self, books: Iterable[Book] | None = None):
        self._books: list[Book] = list(books) if books is not None else []
        self._listeners: list[Callable[[str, Book], None]] = []
    

    def __len__(self) -> int:
        return len(self._books)

    def __iter__(self):
        return iter(self._books)

    def __getitem__(self, index: int | slice) -> "BookCollection | Book":
        """
        Возвращает книгу, если был запрос по индексу.
        Возвращает объект BookCollection, если был запрос по срезу.
        """
        if isinstance(index, slice):
            return BookCollection(self._books[index])

        return self._books[index]

    def __contains__(self, item: Book | str) -> bool:
        if isinstance(item, Book):
            return any(b.isbn == item.isbn for b in self._books) # BUG: return self.__contains__(item)

        if isinstance(item, str):
            return any(b.isbn == item for b in self._books)

        return False

    def add(self, book: Book) -> None:
        """
        Добавить объект книги.
        """

        if book in self:
            return

        self._books.append(book)
        self._notify_listeners("add", book)

    def remove(self, book_or_isbn: Book | str) -> Book | None:
        """
        Удаляет книгу по объекту или по ISBN.
        Возвращает удалённый Book или None, если не найдено.
        """
        to_remove = None

        if isinstance(book_or_isbn, Book):
            for b in self._books:
                if b == book_or_isbn: # BUG: if b is book_or_isbn:
                    to_remove = b
                    break
        else:
            for b in self._books:
                if b.isbn == book_or_isbn:
                    to_remove = b
                    break

        if to_remove:
            self._books.remove(to_remove)
            self._notify_listeners("remove", to_remove)
            return to_remove

        return None

    def clear(self) -> None:
        """
        Удалить все книги.
        """
        removed = list(self._books)
        self._books.clear()

        for b in removed:
            self._notify_listeners("remove", b)

    def add_listener(self, fn: Callable[[str, Book], None]) -> None:
        """
        Добавить слушателя событий.
        """
        if fn not in self._listeners:
            self._listeners.append(fn)

    def remove_listener(self, fn: Callable[[str, Book], None]) -> None:
        """
        Удалить слушателя событий.
        """
        if fn in self._listeners:
            self._listeners.remove(fn)

    def _notify_listeners(self, action: str, book: Book) -> None:
        """
        Уведомить всех слушателей о событии.
        """
        for fn in list(self._listeners): # BUG: for fn in self._listeners:
            try:
                fn(action, book)
            except Exception:
                pass

    def find_by_isbn(self, isbn: str) -> Book | None:
        """
        Возвращает объект книги по ISBN, если имеется или None если такая книга отсутствует.
        """
        for b in self._books:
            if b.isbn == isbn:
                return b

        return None

    def to_list(self) -> list[Book]:
        """
        Возвращает список из книг.
        """
        return list(self._books)
