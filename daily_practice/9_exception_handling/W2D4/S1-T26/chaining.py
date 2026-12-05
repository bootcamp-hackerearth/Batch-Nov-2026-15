# Preserve the root cause using 'raise NewError from err'
class ConfigReadError(Exception):
    pass

def parse_port(raw_text):
    try:
        return int(raw_text)
    except ValueError as err:
        raise ConfigReadError(f"Invalid port setting: {raw_text}") from err

try:
    parse_port("abc")
except ConfigReadError as err:
    print("Caught:", err)
    print("Original cause:", type(err.__cause__).__name__)