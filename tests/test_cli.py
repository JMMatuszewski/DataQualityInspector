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

def assert_cli_error(result, detail):
    assert result.returncode == 1
    assert result.stdout == ""
    assert result.stderr.startswith("Error:")
    assert detail in result.stderr
    assert "Traceback" not in result.stderr


def test_cli_missing_input(tmp_path):
    path = tmp_path / "missing.csv"
    result = run_cli(str(path))
    assert_cli_error(result, path.name)


def test_cli_unknown_column(tmp_path):
    path = tmp_path / "data.csv"
    path.write_text("id,name\n1,Ada\n", encoding="utf-8")
    result = run_cli(str(path), "--unique", "customer_id")
    assert_cli_error(result, "customer_id")


def test_cli_empty_csv(tmp_path):
    path = tmp_path / "empty.csv"
    path.write_text("", encoding="utf-8")
    result = run_cli(str(path))
    assert_cli_error(result, "empty CSV file")


def test_cli_preserves_existing_report(tmp_path):
    path = tmp_path / "data.csv"
    path.write_text("id\n1\n", encoding="utf-8")
    output = tmp_path / "report.json"
    original = b'{"rows": 99}\n'
    output.write_bytes(original)

    result = run_cli(str(path), "--output", str(output))

    assert_cli_error(result, output.name)
    assert "already exists" in result.stderr
    assert "not overwritten" in result.stderr
    assert output.read_bytes() == original