"""Write the data quality report as a JSON document."""

import json
from pathlib import Path


def write_json_report(report: dict[str, object], output: Path) -> None:
    """Serialize ``report`` as JSON and write it to ``output``.

    The full report is serialized before the output file is opened, so a
    serialization error leaves no file behind. An existing destination file
    is never overwritten.
    """
    text = json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
    with open(output, "x", encoding="utf-8", newline="\n") as handle:
        handle.write(text)
