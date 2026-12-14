"""Every committed emoji must fit Slack's custom emoji limits."""

from pathlib import Path

import pytest
from PIL import Image

EMOJIS = sorted((Path(__file__).parent.parent / "emojis").rglob("*.[pg][ni][gf]"))
LIMIT = 128 * 1024


def test_there_are_emojis():
    assert EMOJIS


@pytest.mark.parametrize("path", EMOJIS, ids=lambda p: f"{p.parent.name}/{p.name}")
def test_fits_slack(path):
    assert path.stat().st_size <= LIMIT
    with Image.open(path) as im:
        assert im.size == (128, 128)
