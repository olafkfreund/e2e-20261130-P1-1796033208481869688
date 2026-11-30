# AC#2: format_table formats rows as word\tcount lines separated by \n and returns '' for empty input

from wordfreq.cli import format_table


def test_format_table_rows_word_tab_count_joined_by_newline_no_trailing_newline():
    rows = [("the", 3), ("cat", 2), ("sat", 1)]

    result = format_table(rows)

    assert result == "the\t3\ncat\t2\nsat\t1"


def test_format_table_empty_input_returns_empty_string():
    result = format_table([])

    assert result == ""
