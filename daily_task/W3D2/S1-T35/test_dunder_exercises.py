"""Pytest suite for S1-T35 dunder method exercises."""

import pytest

from money import Money
from playlist import Playlist
from vector import Vector


def test_money_repr_str_and_equality():
    m1 = Money(1250.5, "inr")
    m2 = Money(1250.50, "INR")
    m3 = Money(500, "INR")

    assert repr(m1) == "Money(amount=1250.5, currency='INR')"
    assert str(m1) == "INR 1,250.50"
    assert m1 == m2
    assert m1 != m3


def test_money_ordering_and_sorting():
    items = [Money(900), Money(250), Money(600)]
    assert Money(250) < Money(600)
    assert Money(900) > Money(600)
    assert sorted(items) == [Money(250), Money(600), Money(900)]

    with pytest.raises(ValueError, match="Cannot compare"):
        _ = Money(100, "INR") < Money(100, "USD")


def test_vector_arithmetic_and_scalar_multiplication():
    v1 = Vector(2, 5)
    v2 = Vector(4, 1)

    assert v1 + v2 == Vector(6, 6)
    assert v1 - v2 == Vector(-2, 4)
    assert v1 * 3 == Vector(6, 15)
    assert 3 * v1 == Vector(6, 15)


def test_playlist_container_protocols():
    pl = Playlist("Sprint Mix", ["Track 1", "Track 2"])
    pl.add_track("Track 3")

    assert len(pl) == 3
    assert "Track 2" in pl
    assert "Track 99" not in pl
    assert list(pl) == ["Track 1", "Track 2", "Track 3"]