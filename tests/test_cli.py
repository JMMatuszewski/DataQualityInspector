import json
import subprocess
import sys


def run_cli(*args):
    return subprocess.run(
        [sys.executable, "-m", "data_quality_inspector", *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=10,
    )


def test_cli_prints_json(tmp_path):
    path = tmp_path / "input data.csv"
    path.write_text("id,name\n1,Ada\n1,Ada\n2,\n", encoding="utf-8")

    result = run_cli(str(path))

    assert result.returncode == 0, result.stderr
    assert result.stderr == ""
    assert json.loads(result.stdout) == {
        "rows": 3,
        "missing": {"id": 0, "name": 1},
        "duplicate_rows": 1,
    }


def test_cli_saves_report_with_uniqueness(tmp_path):
    path = tmp_path / "data.csv"
    output = tmp_path / "my report.json"
    path.write_text("id,name\n1,Ada\n1,Jan\n", encoding="utf-8")

    result = run_cli(str(path), "--unique", "id", "--output", str(output))

    assert result.returncode == 0, result.stderr
    assert result.stdout == ""
    assert result.stderr == ""
    assert json.loads(output.read_text(encoding="utf-8")) == {
        "rows": 2,
        "missing": {"id": 0, "name": 0},
        "duplicate_rows": 0,
        "uniqueness": {"column": "id", "duplicate_values": 1},
    }


def test_cli_help():
    result = run_cli("--help")

    assert result.returncode == 0, result.stderr
    assert "--unique" in result.stdout
    assert "--output" in result.stdout