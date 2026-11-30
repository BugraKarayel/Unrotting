"""Etkin tarayıcı penceresinin adres çubuğunu UI Automation ile okur; engelli URL'de sekmeyi kapatır."""
import ctypes
import threading
import time
from ctypes import wintypes

import psutil

from .matcher import match_url

BROWSER_EXES = {
    "chrome.exe": "Chrome", "msedge.exe": "Edge", "firefox.exe": "Firefox",
    "brave.exe": "Brave", "opera.exe": "Opera", "opera_gx.exe": "Opera GX",
    "zen.exe": "Zen", "helium.exe": "Helium",
}
FIREFOX = {"firefox.exe", "zen.exe"}

user32 = ctypes.windll.user32
user32.GetForegroundWindow.restype = wintypes.HWND
VK_CONTROL, VK_W, KEYUP = 0x11, 0x57, 0x0002


def send_ctrl_w():
    user32.keybd_event(VK_CONTROL, 0, 0, 0)
    user32.keybd_event(VK_W, 0, 0, 0)
    user32.keybd_event(VK_W, 0, KEYUP, 0)
    user32.keybd_event(VK_CONTROL, 0, KEYUP, 0)


class UrlReader:
    """Pencere başına adres çubuğu kontrolünü önbelleğe alır (UIA aramaları yavaş)."""

    def __init__(self):
        import uiautomation as uia
        self.uia = uia
        self.cache = {}      # hwnd -> edit control
        self.negative = {}   # hwnd -> bulunamadığı an
        self.docs = {}       # hwnd -> (zaman, [DocumentControl])

    def _find(self, hwnd, exe):
        win = self.uia.ControlFromHandle(hwnd)
        if not win:
            return None
        if exe in FIREFOX:
            # Firefox/Zen'de adres çubuğu Edit değil, ComboBox olarak gelir (AutomationId=urlbar-input)
            for make in (win.ComboBoxControl, win.EditControl):
                cand = make(AutomationId="urlbar-input", searchDepth=14)
                if cand.Exists(0.5, 0.1):
                    return cand
            return None
        cand = win.EditControl(searchDepth=12)
        return cand if cand.Exists(0.8, 0.1) else None

    def _docs(self, hwnd):
        """Firefox ailesi: sekme içerik DocumentControl'leri (2 sn önbellek)."""
        ts, docs = self.docs.get(hwnd, (0, []))
        if time.time() - ts < 2:
            return docs
        docs = []
        win = self.uia.ControlFromHandle(hwnd)

        def walk(c, d):
            if d > 10:
                return
            for ch in c.GetChildren():
                t = ch.ControlTypeName
                if t == "DocumentControl":
                    docs.append(ch)
                elif t != "ToolBarControl":
                    walk(ch, d + 1)

        walk(win, 0)
        self.docs[hwnd] = (time.time(), docs)
        return docs

    def _active_doc_url(self, hwnd):
        for d in self._docs(hwnd):
            try:
                if not d.IsOffscreen:
                    v = d.GetValuePattern().Value
                    if v and v.startswith(("http://", "https://")):
                        return v
            except Exception:
                pass
        return None

    def read(self, hwnd, exe):
        """(url, odakta_mı) döndürür; okunamazsa (None, False)."""
        if len(self.cache) > 50:
            self.cache.clear()
            self.docs.clear()
        ctl = self.cache.get(hwnd)
        if ctl is None:
            if time.time() - self.negative.get(hwnd, 0) < 3:
                return None, False
            ctl = self._find(hwnd, exe)
            if ctl is None:
                self.negative[hwnd] = time.time()
                return None, False
            self.cache[hwnd] = ctl
        try:
            val = ctl.GetValuePattern().Value
            focused = bool(ctl.HasKeyboardFocus)
        except Exception:
            self.cache.pop(hwnd, None)
            return None, False
        if exe in FIREFOX and not focused and val and "/" not in val.strip().rstrip("/")                 and any(d in val.lower() for d in ("youtube.com", "instagram.com", "facebook.com")):
            # Zen adres çubuğu URL'yi alan adına kısaltır; yolu sekme belgesinden oku
            full = self._active_doc_url(hwnd)
            if full:
                val = full
        return val, focused


class Watcher(threading.Thread):
    def __init__(self, config, on_block, interval=0.5):
        super().__init__(daemon=True, name="UrlWatcher")
        self.config, self.on_block, self.interval = config, on_block, interval
        self.stop_evt = threading.Event()
        self._pidname = {}
        self._cool = {}

    def _exe(self, hwnd):
        pid = wintypes.DWORD()
        user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
        name = self._pidname.get(pid.value)
        if name is None:
            try:
                name = psutil.Process(pid.value).name().lower()
            except psutil.Error:
                name = ""
            if len(self._pidname) > 200:
                self._pidname.clear()
            self._pidname[pid.value] = name
        return name

    def run(self):
        import uiautomation as uia
        with uia.UIAutomationInitializerInThread():
            reader = UrlReader()
            while not self.stop_evt.wait(self.interval):
                try:
                    self.tick(reader)
                except Exception:
                    pass

    def tick(self, reader):
        hwnd = user32.GetForegroundWindow()
        if not hwnd:
            return
        exe = self._exe(hwnd)
        if exe not in BROWSER_EXES:
            return
        if time.time() - self._cool.get(hwnd, 0) < 1.5:
            return
        url, focused = reader.read(hwnd, exe)
        if not url or focused:  # adres çubuğuna yazılırken dokunma
            return
        site = match_url(url)
        if not site or not self.config.get(site):
            return
        # kapatmadan hemen önce yeniden doğrula
        url2, focused2 = reader.read(hwnd, exe)
        if focused2 or match_url(url2) != site or user32.GetForegroundWindow() != hwnd:
            return
        self._cool[hwnd] = time.time()
        send_ctrl_w()
        reader.cache.pop(hwnd, None)
        self.on_block(site, BROWSER_EXES[exe])

    def stop(self):
        self.stop_evt.set()
