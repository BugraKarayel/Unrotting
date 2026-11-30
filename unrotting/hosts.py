"""TikTok için hosts dosyası engeli. Yazma işlemi yönetici gerektirir (runas ile yeniden başlatılır)."""
import ctypes
import os
import subprocess
import sys

BEGIN = "# >>> Unrotting BEGIN"
END = "# <<< Unrotting END"
DOMAINS = ["tiktok.com", "www.tiktok.com", "m.tiktok.com", "vm.tiktok.com"]


def hosts_path():
    return os.path.join(os.environ.get("SystemRoot", r"C:\Windows"), "System32", "drivers", "etc", "hosts")


def _strip_block(text):
    out, skip = [], False
    for ln in text.splitlines():
        s = ln.strip()
        if s == BEGIN:
            skip = True
            continue
        if s == END:
            skip = False
            continue
        if not skip:
            out.append(ln)
    while out and not out[-1].strip():
        out.pop()
    return out


def add_block(text):
    out = _strip_block(text)
    if out:
        out.append("")
    out.append(BEGIN)
    out += [f"0.0.0.0 {d}" for d in DOMAINS]
    out.append(END)
    return "\r\n".join(out) + "\r\n"


def remove_block(text):
    out = _strip_block(text)
    return ("\r\n".join(out) + "\r\n") if out else ""


def has_block(text):
    return BEGIN in text and END in text


def _read():
    with open(hosts_path(), "r", encoding="utf-8", errors="surrogateescape", newline="") as f:
        return f.read()


def is_blocked():
    try:
        return has_block(_read())
    except OSError:
        return False


def _flush_dns():
    try:
        subprocess.run(["ipconfig", "/flushdns"], capture_output=True, creationflags=0x08000000, timeout=15)
    except Exception:
        pass


def apply(enable):
    """Yönetici olarak çalışırken çağrılır. Başarılıysa True."""
    try:
        text = _read()
        new = add_block(text) if enable else remove_block(text)
        with open(hosts_path(), "w", encoding="utf-8", errors="surrogateescape", newline="") as f:
            f.write(new)
        _flush_dns()
        return True
    except OSError:
        return False


def is_admin():
    try:
        return bool(ctypes.windll.shell32.IsUserAnAdmin())
    except Exception:
        return False


def request_elevated(enable):
    """Kendini 'runas' ile yönetici olarak --hosts add|remove argümanıyla başlatır."""
    verb = "add" if enable else "remove"
    if getattr(sys, "frozen", False):
        exe, params = sys.executable, f"--hosts {verb}"
    else:
        exe = sys.executable
        script = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "run.py"))
        params = f'"{script}" --hosts {verb}'
    rc = ctypes.windll.shell32.ShellExecuteW(None, "runas", exe, params, None, 0)
    return rc > 32
