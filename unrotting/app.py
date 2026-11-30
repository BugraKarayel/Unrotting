import ctypes
import sys
import threading

import pystray

from . import autostart, hosts, killer
from .config import Config
from .icon import make_image
from .watcher import Watcher

MUTEX_NAME = "Local\\Unrotting_SingleInstance_Mutex"
SITE_LABELS = [
    ("youtube", "YouTube Shorts"),
    ("instagram", "Instagram Reels"),
    ("facebook", "Facebook Reels"),
    ("tiktok", "TikTok"),
]


def acquire_mutex():
    k32 = ctypes.windll.kernel32
    k32.CreateMutexW.restype = ctypes.c_void_p
    h = k32.CreateMutexW(None, False, MUTEX_NAME)
    if k32.GetLastError() == 183:  # ERROR_ALREADY_EXISTS
        return None
    return h


class App:
    def __init__(self):
        self.config = Config()
        self.icon = pystray.Icon("Unrotting", make_image(64), "Unrotting", menu=self._menu())
        self.watcher = Watcher(self.config, self._blocked)
        self._stop = threading.Event()
        self.killer_thread = threading.Thread(target=self._kill_loop, daemon=True, name="AppKiller")

    # --- menü ---
    def _site_item(self, key, label):
        # pystray, varsayılan argümanlı lambda'ları kabul etmez; kapanış (closure) kullan
        def action(icon, item):
            self._toggle(key)

        def checked(item):
            return self.config.get(key)

        return pystray.MenuItem(label, action, checked=checked)

    def _menu(self):
        items = [self._site_item(k, l) for k, l in SITE_LABELS]
        items += [
            pystray.Menu.SEPARATOR,
            pystray.MenuItem("Başlangıçta çalıştır", self._toggle_autostart,
                             checked=lambda item: autostart.is_enabled()),
            pystray.MenuItem(lambda item: ("TikTok hosts engelini kaldır (yönetici)" if hosts.is_blocked()
                                           else "TikTok'u hosts ile engelle (yönetici)"),
                             self._toggle_hosts, checked=lambda item: hosts.is_blocked()),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem("Çıkış", self._quit),
        ]
        return pystray.Menu(*items)

    def _toggle(self, key):
        self.config.toggle(key)
        self.icon.update_menu()

    def _toggle_autostart(self, icon, item):
        try:
            autostart.set_enabled(not autostart.is_enabled())
        except OSError:
            self.notify("Başlangıç ayarı değiştirilemedi")
        self.icon.update_menu()

    def _toggle_hosts(self, icon, item):
        want = not hosts.is_blocked()
        if hosts.is_admin():
            hosts.apply(want)
        elif not hosts.request_elevated(want):
            self.notify("Yönetici izni verilmedi")
        self.icon.update_menu()

    def _quit(self, icon, item):
        self._stop.set()
        self.watcher.stop()
        self.icon.stop()

    # --- olaylar ---
    def notify(self, msg):
        try:
            self.icon.notify(msg, "Unrotting")
        except Exception:
            pass

    def _blocked(self, site, browser):
        self.notify("Unrotting: kısa video engellendi")

    def _on_kill(self, sites):
        self.notify("Unrotting: kısa video engellendi")

    def _kill_loop(self):
        while not self._stop.wait(2.0):
            try:
                killer.sweep(self.config.get, self._on_kill)
            except Exception:
                pass

    def run(self):
        self.watcher.start()
        self.killer_thread.start()
        self.icon.run()


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) >= 2 and argv[0] == "--hosts":
        return 0 if hosts.apply(argv[1] == "add") else 1
    mutex = acquire_mutex()
    if mutex is None:
        return 0
    App().run()
    return 0
