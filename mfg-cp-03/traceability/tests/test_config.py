import pytest

from traceability.config import ConfigError, Settings, load_settings


def test_defaults_match_tdd_section_19(tmp_path):
    s = load_settings(env_file=tmp_path / "missing.env", environ={})
    assert s == Settings("postgresql://localhost/traceability", 4, 20, 300)


def test_env_file_is_read(tmp_path):
    f = tmp_path / ".env"
    f.write_text('# comment\nDATABASE_URL="mysql://u:p@h/db"\nRECALL_MAX_DEPTH=7\n')
    s = load_settings(env_file=f, environ={})
    assert s.database_url == "mysql://u:p@h/db" and s.recall_max_depth == 7


def test_environment_overrides_env_file(tmp_path):
    f = tmp_path / ".env"
    f.write_text("TRACE_TIMEOUT_SECONDS=10\n")
    s = load_settings(env_file=f, environ={"TRACE_TIMEOUT_SECONDS": "99"})
    assert s.trace_timeout_seconds == 99


@pytest.mark.parametrize("name,value", [("SERIAL_PREFIX_LENGTH", "abc"),
                                        ("RECALL_MAX_DEPTH", "0"),
                                        ("TRACE_TIMEOUT_SECONDS", "-5")])
def test_invalid_values_rejected(tmp_path, name, value):
    with pytest.raises(ConfigError):
        load_settings(env_file=tmp_path / "x.env", environ={name: value})
