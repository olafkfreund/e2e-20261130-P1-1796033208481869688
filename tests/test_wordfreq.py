"""Unit and CLI tests for the wordfreq package."""

from __future__ import annotations

import io
import json
import subprocess
import sys
from pathlib import Path
from typing import TYPE_CHECKING

import pytest

from wordfreq.cli import count_words, format_table, main

if TYPE_CHECKING:
    from collections.abc import Sequence

REPO_ROOT = Path(__file__).resolve().parents[1]


def _write_sample(tmp_path: Path, text: str) -> Path:
    sample = tmp_path / "sample.txt"
    sample.write_text(text, encoding="utf-8")
    return sample


def _run_module(*args: str, stdin: str = "") -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-m", "wordfreq", *args],
        input=stdin,
        capture_output=True,
        encoding="utf-8",
        cwd=REPO_ROOT,
        check=False,
    )


def _use_stdin(monkeypatch: pytest.MonkeyPatch, text: str) -> None:
    monkeypatch.setattr(
        sys, "stdin", io.TextIOWrapper(io.BytesIO(text.encode("utf-8")))
    )


# --- count_words -----------------------------------------------------------


def test_count_words_basic_ranking() -> None:
    text = "Apple banana apple, cherry! Banana apple."
    assert count_words(text) == [("apple", 3), ("banana", 2), ("cherry", 1)]


def test_count_words_tie_breaks_alphabetically() -> None:
    text = "pear apple banana apple pear"
    assert count_words(text) == [("apple", 2), ("pear", 2), ("banana", 1)]


def test_count_words_is_deterministic_across_calls() -> None:
    text = "b a c b a d"
    assert (
        count_words(text)
        == count_words(text)
        == [("a", 2), ("b", 2), ("c", 1), ("d", 1)]
    )


def test_count_words_lowercases_by_default() -> None:
    assert count_words("Apple apple APPLE") == [("apple", 3)]


def test_count_words_preserves_case_when_ignore_case_is_false() -> None:
    assert count_words("Apple apple APPLE", ignore_case=False) == [
        ("APPLE", 1),
        ("Apple", 1),
        ("apple", 1),
    ]


def test_count_words_tokenizes_ascii_alphanumerics_only() -> None:
    assert count_words("café naïve it's 42 x42") == [
        ("42", 1),
        ("caf", 1),
        ("it", 1),
        ("na", 1),
        ("s", 1),
        ("ve", 1),
        ("x42", 1),
    ]


def test_count_words_min_len_filters_short_words() -> None:
    assert count_words("a bb ccc bb", min_len=2) == [("bb", 2), ("ccc", 1)]


def test_count_words_top_limits_rows() -> None:
    text = "one two two three three three"
    assert count_words(text, top=2) == [("three", 3), ("two", 2)]


def test_count_words_top_zero_returns_no_rows() -> None:
    assert count_words("one two", top=0) == []


def test_count_words_empty_text_returns_no_rows() -> None:
    assert count_words("") == []


@pytest.mark.parametrize(
    ("kwargs", "message"),
    [
        ({"min_len": 0}, "min_len must be >= 1"),
        ({"min_len": -3}, "min_len must be >= 1"),
        ({"top": -1}, "top must be >= 0"),
    ],
)
def test_count_words_rejects_out_of_range_options(
    kwargs: dict[str, int], message: str
) -> None:
    with pytest.raises(ValueError, match=message):
        count_words("one two", **kwargs)


# --- format_table ----------------------------------------------------------


def test_format_table_tsv() -> None:
    assert format_table([("apple", 3), ("banana", 2)]) == "apple\t3\nbanana\t2"


def test_format_table_empty_rows_returns_empty_string() -> None:
    assert format_table([]) == ""


# --- main: output and options ----------------------------------------------


def test_cli_top_and_min_len(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    sample = _write_sample(tmp_path, "to be or not to be that is the question")
    rc = main([str(sample), "--min-len", "3", "--top", "2"])
    assert rc == 0
    out = capsys.readouterr().out
    assert out.strip().splitlines() == ["not\t1", "question\t1"]


def test_cli_reads_positional_path(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    sample = _write_sample(tmp_path, "b a a")
    assert main([str(sample)]) == 0
    assert capsys.readouterr().out == "a\t2\nb\t1\n"


def test_cli_dash_path_reads_stdin(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    _use_stdin(monkeypatch, "b a a")
    assert main(["-"]) == 0
    assert capsys.readouterr().out == "a\t2\nb\t1\n"


def test_cli_defaults_to_stdin_when_no_path(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    _use_stdin(monkeypatch, "Red red blue")
    assert main([]) == 0
    assert capsys.readouterr().out == "red\t2\nblue\t1\n"


def test_cli_case_sensitive_preserves_case(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    sample = _write_sample(tmp_path, "Apple apple APPLE")
    assert main([str(sample), "--case-sensitive"]) == 0
    assert capsys.readouterr().out == "APPLE\t1\nApple\t1\napple\t1\n"


def test_cli_default_is_case_insensitive(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    sample = _write_sample(tmp_path, "Apple apple APPLE")
    assert main([str(sample)]) == 0
    assert capsys.readouterr().out == "apple\t3\n"


def test_cli_tsv_ends_with_single_newline(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    sample = _write_sample(tmp_path, "alpha beta")
    assert main([str(sample)]) == 0
    out = capsys.readouterr().out
    assert out == "alpha\t1\nbeta\t1\n"
    assert out.endswith("\n")
    assert not out.endswith("\n\n")


def test_cli_json_output_is_array_with_trailing_newline(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    sample = _write_sample(tmp_path, "b a a")
    assert main([str(sample), "--json"]) == 0
    out = capsys.readouterr().out
    assert out.endswith("\n")
    assert not out.endswith("\n\n")
    assert json.loads(out) == [{"word": "a", "count": 2}, {"word": "b", "count": 1}]


def test_cli_empty_input_writes_nothing_for_tsv(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    sample = _write_sample(tmp_path, "  ... ")
    assert main([str(sample)]) == 0
    assert capsys.readouterr().out == ""


def test_cli_empty_input_json_is_empty_array(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    sample = _write_sample(tmp_path, "")
    assert main([str(sample), "--json"]) == 0
    assert capsys.readouterr().out == "[]\n"


def test_cli_top_zero_succeeds_with_no_rows(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    sample = _write_sample(tmp_path, "one two")
    assert main([str(sample), "--top", "0"]) == 0
    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err == ""


def test_cli_top_zero_json_is_empty_array(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    sample = _write_sample(tmp_path, "one two")
    assert main([str(sample), "--top", "0", "--json"]) == 0
    assert capsys.readouterr().out == "[]\n"


# --- main: errors ----------------------------------------------------------


@pytest.mark.parametrize(
    "extra_args",
    [
        ["--top", "-1"],
        ["--min-len", "0"],
        ["--min-len", "-2"],
        ["--top", "abc"],
        ["--min-len", "x"],
        ["--bogus"],
    ],
)
def test_cli_rejects_invalid_arguments_with_exit_2(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    extra_args: Sequence[str],
) -> None:
    sample = _write_sample(tmp_path, "one two")
    rc = main([str(sample), *extra_args])
    captured = capsys.readouterr()
    assert rc == 2
    assert captured.out == ""
    assert captured.err != ""


def test_cli_missing_file_exits_2(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    missing = tmp_path / "does-not-exist.txt"
    rc = main([str(missing)])
    captured = capsys.readouterr()
    assert rc == 2
    assert captured.out == ""
    assert "cannot read" in captured.err


def test_cli_invalid_utf8_file_exits_2(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    sample = tmp_path / "bad.txt"
    sample.write_bytes(b"\xff\xfe\xfd")
    rc = main([str(sample)])
    captured = capsys.readouterr()
    assert rc == 2
    assert captured.out == ""
    assert "not valid UTF-8" in captured.err


# --- python -m wordfreq ----------------------------------------------------


def test_module_reads_file_and_prints_tsv(tmp_path: Path) -> None:
    sample = _write_sample(tmp_path, "b a a")
    result = _run_module(str(sample))
    assert result.returncode == 0
    assert result.stdout == "a\t2\nb\t1\n"


def test_module_defaults_to_stdin() -> None:
    result = _run_module(stdin="Red red blue")
    assert result.returncode == 0
    assert result.stdout == "red\t2\nblue\t1\n"


def test_module_json_output_ends_with_newline(tmp_path: Path) -> None:
    sample = _write_sample(tmp_path, "b a a")
    result = _run_module(str(sample), "--json")
    assert result.returncode == 0
    assert result.stdout.endswith("\n")
    assert not result.stdout.endswith("\n\n")
    assert json.loads(result.stdout) == [
        {"word": "a", "count": 2},
        {"word": "b", "count": 1},
    ]


def test_module_missing_file_exits_2(tmp_path: Path) -> None:
    result = _run_module(str(tmp_path / "does-not-exist.txt"))
    assert result.returncode == 2
    assert result.stdout == ""
    assert result.stderr != ""


def test_module_negative_top_exits_2() -> None:
    result = _run_module("--top", "-1", stdin="one two")
    assert result.returncode == 2
    assert result.stdout == ""
    assert result.stderr != ""
