import json
import sys
from dataclasses import asdict

from shirudo_python import StatusFormatError, StatusLimitError, UnsupportedSchemaError, parse_status_bounded

try:
    result = {"want": asdict(parse_status_bounded(sys.stdin.buffer.read()))}
except StatusLimitError:
    result = {"error": "limit"}
except UnsupportedSchemaError:
    result = {"error": "unsupported_schema"}
except StatusFormatError:
    result = {"error": "invalid"}
print(json.dumps(result))
