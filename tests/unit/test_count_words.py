# AC#1: count_words extracts tokens, lowercases by default, preserves case,
# filters by min_len, sorts by (-count, word).
#
# Criterion: count_words extracts [A-Za-z0-9]+ tokens, lowercases by default,
# preserves case when ignore_case=False, filters by min_len, and sorts by
# (-count, word).

import pytest

from wordfreq.cli import count_words


def _as_dict(result):
    return {word: count for word, count in result}


def test_count_words_alphanumeric_tokens_extracted_only():
    result = count_words("hello, world! foo_bar 42x")
    words = {word for word, _ in result}
    assert words == {"hello", "world", "foo", "bar", "42x"}


@pytest.mark.parametrize(
    "text,expected",
    [
        ("Apple apple APPLE", {"apple": 3}),
        ("MiXeD cAsE", {"mixed": 1, "case": 1}),
    ],
    ids=["all_caps_variants_merge", "mixed_case_lowercased"],
)
def test_count_words_default_lowercases_tokens(text, expected):
    assert _as_dict(count_words(text)) == expected


def test_count_words_ignore_case_false_preserves_case():
    result = _as_dict(count_words("Apple apple APPLE", ignore_case=False))
    assert result == {"Apple": 1, "apple": 1, "APPLE": 1}


def test_count_words_min_len_filters_short_tokens():
    result = _as_dict(count_words("a an the cat dog", min_len=3))
    assert result == {"the": 1, "cat": 1, "dog": 1}


def test_count_words_min_len_keeps_tokens_at_exact_length():
    result = _as_dict(count_words("ab abc", min_len=2))
    assert result == {"ab": 1, "abc": 1}


def test_count_words_sorts_by_descending_count_then_word():
    result = count_words("pear apple pear banana banana banana apple cherry")
    assert result == [("banana", 3), ("apple", 2), ("pear", 2), ("cherry", 1)]


def test_count_words_ties_sorted_alphabetically_by_word():
    result = count_words("zebra mango apple")
    assert [word for word, _ in result] == ["apple", "mango", "zebra"]
