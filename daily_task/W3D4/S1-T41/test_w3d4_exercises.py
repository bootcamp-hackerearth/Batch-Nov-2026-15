"""Pytest suite for S1-T41 exceptions, context managers, and type hints."""

from pathlib import Path
import pytest

from bank_exceptions import BankAccount, InsufficientFundsError, InvalidAmountError
from calculator_validation import calculate
from json_storage import JsonStorageError, load_records, save_records


def test_calculator_validation():
    assert calculate("20", "/", "4") == 5.0
    assert calculate("20", "/", "0") is None
    assert calculate("bad", "+", "4") is None
    assert calculate("10", "^", "2") is None


def test_bank_account_custom_exceptions():
    account = BankAccount("Trainee", 500.0)
    assert account.deposit(250.0) == 750.0
    assert account.withdraw(150.0) == 600.0

    with pytest.raises(InvalidAmountError):
        account.deposit(0)

    with pytest.raises(InvalidAmountError):
        account.withdraw(-10)

    with pytest.raises(InsufficientFundsError):
        account.withdraw(1000.0)


def test_json_storage_context_manager(tmp_path: Path):
    target = tmp_path / "data.json"
    assert load_records(target) == []

    payload = [{"id": 1, "name": "Item A"}]
    save_records(target, payload)
    assert load_records(target) == payload

    target.write_text("{corrupt json", encoding="utf-8")
    with pytest.raises(JsonStorageError):
        load_records(target)