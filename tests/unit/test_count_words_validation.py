# Criterion (AC#1): count_words truncates output to `top`, allows top=0,
# and raises ValueError('min_len must be >= 1') for min_len < 1 and
# ValueError('top must be >= 0') for top < 0.

import pytest

from wordfreq.cli import count_words


SAMPLE_TEXT = "apple banana apple cherry banana apple date"


def test_count_words_top_limit_truncates_to_top_entries():
    result = count_words(SAMPLE_TEXT, min_len=1, top=2)
    assert len(result) == 2


def test_count_words_top_zero_returns_empty_result():
    result = count_words(SAMPLE_TEXT, min_len=1, top=0)
    assert len(result) == 0


@pytest.mark.parametrize(
    "min_len",
    [0, -1, -5],
    ids=["zero", "negative_one", "negative_five"],
)
def test_count_words_min_len_below_one_raises_value_error(min_len):
    with pytest.raises(ValueError) as excinfo:
        count_words(SAMPLE_TEXT, min_len=min_len, top=5)
    assert str(excinfo.value) == "min_len must be >= 1"


@pytest.mark.parametrize(
    "top",
    [-1, -10],
    ids=["negative_one", "negative_ten"],
)
def test_count_words_top_below_zero_raises_value_error(top):
    with pytest.raises(ValueError) as excinfo:
        count_words(SAMPLE_TEXT, min_len=1, top=top)
    assert str(excinfo.value) == "top must be >= 0"
