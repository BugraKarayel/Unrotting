"""Masaüstü / Store uygulamalarını sonlandırır."""
import ctypes
from ctypes import wintypes

import psutil

PROC_NAMES = {
    "tiktok.exe": "tiktok",
    "tiktok_desktop.exe": "tiktok",
    "instagram.exe": "instagram",
    "facebook.exe": "facebook",
}
TITLES = {"tiktok": "tiktok", "instagram": "instagram", "facebook": "facebook"}
# başlık eşleşmesinde dokunulmayacak süreçler (tarayıcılar, UWP çerçevesi, kabuk)
SKIP_PROCS = {"chrome.exe", "msedge.exe", "firefox.exe", "brave.exe", "opera.exe", "vivaldi.exe", "zen.exe", "helium.exe",
              "applicationframehost.exe", "explorer.exe"}

user32 = ctypes.windll.user32
_EnumProc = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)


def _windows():
    res = []

    def cb(hwnd, _):
        if user32.IsWindowVisible(hwnd):
            n = user32.GetWindowTextLengthW(hwnd)
            if n:
                buf = ctypes.create_unicode_buffer(n + 1)
                user32.GetWindowTextW(hwnd, buf, n + 1)
                pid = wintypes.DWORD()
                user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
                res.append((buf.value, pid.value))
        return True

    user32.EnumWindows(_EnumProc(cb), 0)
    return res


def _kill(proc):
    try:
        proc.terminate()
        proc.wait(2)
    except psutil.TimeoutExpired:
        try:
            proc.kill()
        except psutil.Error:
            pass
    except psutil.Error:
        pass


def sweep(is_enabled, on_kill=None):
    """is_enabled(site)->bool. Sonlandırılan site listesini döndürür."""
    killed = []
    own = psutil.Process().pid
    for p in psutil.process_iter(["pid", "name"]):
        try:
            site = PROC_NAMES.get((p.info["name"] or "").lower())
            if site and is_enabled(site) and p.info["pid"] != own:
                _kill(p)
                killed.append(site)
        except psutil.Error:
            pass
    # pencere başlığı tam olarak site adı olan, tarayıcı olmayan süreçler
    for title, pid in _windows():
        site = TITLES.get(title.strip().lower())
        if not site or not is_enabled(site) or pid == own:
            continue
        try:
            p = psutil.Process(pid)
            if p.name().lower() in SKIP_PROCS:
                continue
            _kill(p)
            killed.append(site)
        except psutil.Error:
            pass
    if killed and on_kill:
        on_kill(sorted(set(killed)))
    return killed
