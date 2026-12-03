
import pytest

from bank_account import BankAccount
from shapes import Circle, Rectangle, Triangle, Shape


def test_bank_account_balance_is_read_only():
    account = BankAccount("Faiz", 1000)

    with pytest.raises(AttributeError):
        account.balance = 5000


def test_bank_account_deposit_and_withdraw():
    account = BankAccount("Faiz", 1000)

    account.deposit(500)
    account.withdraw(200)

    assert account.balance == 1300


def test_circle_area():
    assert Circle(5).area() == pytest.approx(78.5398, rel=1e-4)


def test_rectangle_area():
    assert Rectangle(10, 4).area() == 40


def test_triangle_area():
    assert Triangle(6, 8).area() == 24


def test_abstract_shape_cannot_be_instantiated():
    with pytest.raises(TypeError):
        Shape()
