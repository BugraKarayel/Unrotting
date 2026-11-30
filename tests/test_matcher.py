import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import pytest
from unrotting.matcher import match_url
from unrotting import hosts

CASES = [
    ("https://www.youtube.com/shorts/abc123", "youtube"),
    ("youtube.com/shorts/abc123", "youtube"),
    ("https://m.youtube.com/shorts/x?feature=share", "youtube"),
    ("https://www.youtube.com/watch?v=abc", None),
    ("https://www.youtube.com/", None),
    ("https://www.youtube.com/@kanal/shorts", None),
    ("https://notyoutube.com/shorts/abc", None),
    ("https://www.instagram.com/reels/", "instagram"),
    ("instagram.com/reels", "instagram"),
    ("https://www.instagram.com/reel/Cabc123/", "instagram"),
    ("https://www.instagram.com/user/reel/Cabc/", "instagram"),
    ("https://www.instagram.com/p/abc/", None),
    ("https://www.instagram.com/", None),
    ("https://www.facebook.com/reel/12345", "facebook"),
    ("https://www.facebook.com/reels/", "facebook"),
    ("facebook.com/reels", "facebook"),
    ("https://www.facebook.com/watch/", None),
    ("https://www.facebook.com/user/posts/1", None),
    ("https://www.tiktok.com/@u/video/1", "tiktok"),
    ("tiktok.com", "tiktok"),
    ("https://vm.tiktok.com/abc", "tiktok"),
    ("https://nottiktok.com/", None),
    ("https://example.com/?u=tiktok.com", None),
    ("youtube shorts nedir", None),
    ("", None),
    (None, None),
]


@pytest.mark.parametrize("url,expected", CASES)
def test_match(url, expected):
    assert match_url(url) == expected


def test_hosts_roundtrip():
    orig = "127.0.0.1 localhost\r\n"
    added = hosts.add_block(orig)
    assert hosts.has_block(added)
    for d in hosts.DOMAINS:
        assert f"0.0.0.0 {d}" in added
    assert hosts.add_block(added).count(hosts.BEGIN) == 1
    assert hosts.remove_block(added) == orig
