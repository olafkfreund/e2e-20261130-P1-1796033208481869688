# AC#3: main reads stdin by default, honors options, trailing newline rules, returns 0.
# Criterion (subtask main-stdin-options-output): Verify main reads stdin by default and for '-',
# honors --case-sensitive, --top, --min-len, --json, and terminates TSV/JSON output with a
# final newline (nothing for empty TSV).

import io
import json
import sys

import pytest

from wordfreq.cli import main

SAMPLE_TEXT = "the cat the dog The cat the bird\n"


@pytest.fixture
def stdin_text(monkeypatch):
    """Replace sys.stdin with a deterministic in-memory stream."""

    def _set(text):
        monkeypatch.setattr(sys, "stdin", io.StringIO(text))

    return _set


def _tsv_words(out):
    return [line.split("\t")[0] for line in out.splitlines() if line.strip()]


def test_main_default_reads_stdin_returns_zero(stdin_text, capsys):
    stdin_text(SAMPLE_TEXT)

    rc = main([])

    assert rc == 0


def test_main_default_reads_stdin_outputs_counted_words(stdin_text, capsys):
    stdin_text(SAMPLE_TEXT)

    main([])
    out = capsys.readouterr().out

    assert "the" in _tsv_words(out)


def test_main_dash_reads_stdin_returns_zero(stdin_text, capsys):
    stdin_text(SAMPLE_TEXT)

    rc = main(["-"])

    assert rc == 0


def test_main_dash_reads_stdin_outputs_counted_words(stdin_text, capsys):
    stdin_text(SAMPLE_TEXT)

    main(["-"])
    out = capsys.readouterr().out

    assert "cat" in _tsv_words(out)


def test_main_case_sensitive_keeps_distinct_capitalised_word(stdin_text, capsys):
    stdin_text(SAMPLE_TEXT)

    main(["--case-sensitive"])
    out = capsys.readouterr().out

    assert "The" in _tsv_words(out)


@pytest.mark.parametrize("top", [1, 2], ids=["top-1", "top-2"])
def test_main_top_limits_output_rows(stdin_text, capsys, top):
    stdin_text(SAMPLE_TEXT)

    main(["--top", str(top)])
    out = capsys.readouterr().out

    assert len(_tsv_words(out)) == top


def test_main_min_len_excludes_shorter_words(stdin_text, capsys):
    stdin_text(SAMPLE_TEXT)

    main(["--min-len", "4"])
    out = capsys.readouterr().out
    words = _tsv_words(out)

    assert all(len(word) >= 4 for word in words)


def test_main_json_output_is_parseable(stdin_text, capsys):
    stdin_text(SAMPLE_TEXT)

    main(["--json"])
    out = capsys.readouterr().out

    assert json.loads(out) is not None


def test_main_json_output_ends_with_newline(stdin_text, capsys):
    stdin_text(SAMPLE_TEXT)

    main(["--json"])
    out = capsys.readouterr().out

    assert out.endswith("\n")


def test_main_tsv_output_ends_with_newline(stdin_text, capsys):
    stdin_text(SAMPLE_TEXT)

    main([])
    out = capsys.readouterr().out

    assert out.endswith("\n")


def test_main_empty_tsv_output_is_empty_string(stdin_text, capsys):
    stdin_text("")

    main([])
    out = capsys.readouterr().out

    assert out == ""
