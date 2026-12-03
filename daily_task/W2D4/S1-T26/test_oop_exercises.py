"""Assert-based tests for Book and BankAccount classes."""

import pytest

from book_class import Book
from bank_account import BankAccount


def test_book_object_creation():
    book = Book("Python Basics", "John Smith", 2022)

    assert book.title == "Python Basics"
    assert book.author == "John Smith"
    assert book.year == 2022


def test_book_class_attribute():
    initial_count = Book.book_count

    Book("Book One", "Author One", 2020)
    Book("Book Two", "Author Two", 2021)

    assert Book.book_count == initial_count + 2


def test_book_classmethod():
    book = Book.from_string("Clean Code|Robert Martin|2008")

    assert book.title == "Clean Code"
    assert book.author == "Robert Martin"
    assert book.year == 2008


def test_book_staticmethod():
    assert Book.is_valid_year(2024) is True
    assert Book.is_valid_year(2030) is False
    assert Book.is_valid_year(-5) is False
    assert Book.is_valid_year("2024") is False


def test_bank_account_creation():
    account = BankAccount("Faiz", 5000)

    assert account.account_holder == "Faiz"
    assert account.balance == 5000


def test_bank_account_deposit():
    account = BankAccount("Faiz", 5000)

    account.deposit(2000)

    assert account.balance == 7000
    assert account.history[-1] == "Deposited: 2000"


def test_bank_account_withdrawal():
    account = BankAccount("Faiz", 5000)

    account.withdraw(1500)

    assert account.balance == 3500
    assert account.history[-1] == "Withdrawn: 1500"


def test_insufficient_funds():
    account = BankAccount("Faiz", 5000)

    with pytest.raises(ValueError, match="Insufficient funds"):
        account.withdraw(6000)

    assert account.balance == 5000


def test_invalid_deposit():
    account = BankAccount("Faiz", 5000)

    with pytest.raises(ValueError):
        account.deposit(0)

    assert account.balance == 5000


def test_invalid_withdrawal():
    account = BankAccount("Faiz", 5000)

    with pytest.raises(ValueError):
        account.withdraw(-100)

    assert account.balance == 5000


def test_negative_initial_balance():
    with pytest.raises(ValueError):
        BankAccount("Faiz", -100)
