import importlib
import os
from unittest.mock import patch

import pytest

from traceability import config

KEYS = ("DATABASE_URL", "SERIAL_PREFIX_LENGTH", "RECALL_MAX_DEPTH", "TRACE_TIMEOUT_SECONDS")


def reload_config(env):
    """Reload config with exactly `env` set and the .env file ignored; restore afterwards."""
    saved = {k: os.environ.pop(k, None) for k in KEYS}
    os.environ.update(env)
    try:
        with patch("dotenv.load_dotenv"):
            return importlib.reload(config)
    finally:
        for k in KEYS:
            os.environ.pop(k, None)
        os.environ.update({k: v for k, v in saved.items() if v is not None})


def teardown_module(module):
    with patch("dotenv.load_dotenv"):
        importlib.reload(config)


def test_defaults_match_tdd_section_19():
    c = reload_config({})
    assert (c.DATABASE_URL, c.SERIAL_PREFIX_LENGTH, c.RECALL_MAX_DEPTH, c.TRACE_TIMEOUT_SECONDS) == \
           ("mysql+pymysql://root@localhost:3306/traceability", 4, 20, 300)


def test_environment_overrides_defaults_and_values_are_ints():
    c = reload_config({"DATABASE_URL": "mysql://u:p@h/db", "SERIAL_PREFIX_LENGTH": "6",
                       "RECALL_MAX_DEPTH": "7", "TRACE_TIMEOUT_SECONDS": "99"})
    assert c.DATABASE_URL == "mysql://u:p@h/db"
    assert (c.SERIAL_PREFIX_LENGTH, c.RECALL_MAX_DEPTH, c.TRACE_TIMEOUT_SECONDS) == (6, 7, 99)


@pytest.mark.parametrize("name", ["SERIAL_PREFIX_LENGTH", "RECALL_MAX_DEPTH", "TRACE_TIMEOUT_SECONDS"])
def test_non_numeric_value_fails_at_import(name):
    with pytest.raises(ValueError):
        reload_config({name: "abc"})