# AC#3: return 2 with non-empty stderr on invalid arguments or missing files; --top 0 succeeds
#
# Subtask main-errors-exit-2: main returns 2 with non-empty stderr for negative --top,
# --min-len 0, and missing files, while --top 0 returns 0 with no rows.

import pytest

from wordfreq.cli import main


@pytest.fixture
def sample_input(tmp_path):
    path = tmp_path / "sample.txt"
    path.write_text("the cat and the dog and the bird\n", encoding="utf-8")
    return path


@pytest.mark.parametrize(
    "argv",
    [
        pytest.param(["--top", "-1"], id="negative-top"),
        pytest.param(["--min-len", "0"], id="min-len-zero"),
    ],
)
def test_main_invalid_argument_returns_2(argv, sample_input, capsys):
    code = main([*argv, str(sample_input)])
    assert code == 2


@pytest.mark.parametrize(
    "argv",
    [
        pytest.param(["--top", "-1"], id="negative-top"),
        pytest.param(["--min-len", "0"], id="min-len-zero"),
    ],
)
def test_main_invalid_argument_writes_stderr(argv, sample_input, capsys):
    main([*argv, str(sample_input)])
    captured = capsys.readouterr()
    assert captured.err.strip() != ""


def test_main_missing_file_returns_2(tmp_path, capsys):
    missing = tmp_path / "does_not_exist.txt"
    code = main([str(missing)])
    assert code == 2


def test_main_missing_file_writes_stderr(tmp_path, capsys):
    missing = tmp_path / "does_not_exist.txt"
    main([str(missing)])
    captured = capsys.readouterr()
    assert captured.err.strip() != ""


def test_main_top_zero_returns_0(sample_input, capsys):
    code = main(["--top", "0", str(sample_input)])
    assert code == 0


def test_main_top_zero_prints_no_rows(sample_input, capsys):
    main(["--top", "0", str(sample_input)])
    captured = capsys.readouterr()
    assert captured.out.strip() == ""
