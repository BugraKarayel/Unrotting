"""URL eşleştirme: bir adres çubuğu metninin hangi kısa video sitesine ait olduğunu bulur."""
import re

SITES = ("youtube", "instagram", "facebook", "tiktok")

_SPLIT = re.compile(r"^(?:[a-z][a-z0-9+.\-]*://)?([^/?#\s]+)([^?#\s]*)", re.I)


def _host_is(host: str, domain: str) -> bool:
    return host == domain or host.endswith("." + domain)


def match_url(text):
    """Engellenmesi gereken URL ise site anahtarını ('youtube', ...) döndürür, yoksa None.

    Chrome/Edge adres çubuğunda "https://" ve "www." gizlenebildiği için şemasız metni de kabul eder.
    """
    if not text:
        return None
    text = text.strip()
    if not text or " " in text:  # aranan metin / yazılmakta olan sorgu
        return None
    m = _SPLIT.match(text)
    if not m:
        return None
    host = m.group(1).lower().split("@")[-1]
    host = re.sub(r":\d+$", "", host).rstrip(".")
    path = m.group(2).lower() or "/"
    if not path.startswith("/"):
        return None

    if _host_is(host, "youtube.com"):
        if path.startswith("/shorts/") or path == "/shorts":
            return "youtube"
    elif _host_is(host, "instagram.com"):
        if (path in ("/reels", "/reel") or path.startswith(("/reels/", "/reel/"))
                or re.match(r"^/[^/]+/reel/", path)):
            return "instagram"
    elif _host_is(host, "facebook.com"):
        if path in ("/reel", "/reels") or path.startswith(("/reel/", "/reels/")):
            return "facebook"
    elif _host_is(host, "fb.watch"):
        return "facebook"
    elif _host_is(host, "tiktok.com"):
        return "tiktok"
    return None
