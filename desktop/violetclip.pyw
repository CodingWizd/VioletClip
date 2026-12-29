"""
VioletClip - Violet Midnight Clipboard Shelf, Smart Hyperlink Filter & Snippet Vault
100% user-space Python (PySide6) desktop utility for Windows 11.
Never modifies Windows system files, System32, or protected Start Menu shortcuts.

Features:
- Right-Edge Docked Drawer + Edge-Peek Auto-Slide (hover right screen edge to reveal)
- Unified Drag-and-Drop Cards for Rich Text, Plain Text, Images/Screenshots, and Files (PDF, ZIP, scripts, etc.)
- Smart Hyperlink Filter ("No Links"): strips inline article hyperlinks while preserving bold/lists/tables,
  with smart auto-keep categories (Standalone URLs, Dev/Docs, School/Work, Direct Files, Mailto/Local)
  plus 1-click "Always keep this domain" and a Link Rules settings dialog
- Wispr Flow Auto-Routing: detects Wispr Flow clipboard owner / dictations and routes them cleanly to the
  dedicated "Wispr Flow" board without interfering with Wispr Flow's paste timing
- Organized Pinboards (General, Wispr Flow, School, Code, Media) + Source-App filter + instant search
- Paste Queue mode (copy multiple items, press Ctrl+Shift+Q to paste 1-by-1 in order)
- Multi-Item Merge & Smart Cleaners (strip URLs, strip tracking params, JSON pretty-print, case transforms)
- Snippet Vault with {{date}}, {{time}}, {{datetime}}, {{clipboard}} placeholders
- Encrypted Private Vault (PBKDF2-HMAC-SHA256 + Authenticated stream cipher, Python stdlib only)
- Native Windows 11 Screenshot OCR via Windows.Media.Ocr (no Tesseract needed)
"""

import base64
import ctypes
from ctypes import wintypes
import datetime
import hashlib
import hmac
from html.parser import HTMLParser
import json
import os
import re
import secrets
import sqlite3
import subprocess
import sys
import time
from urllib.parse import parse_qsl, urlencode, urlparse, urlunparse
import webbrowser
import cloud_sync

from PySide6.QtCore import (
    QAbstractNativeEventFilter,
    QBuffer,
    QIODevice,
    QMimeData,
    QPoint,
    QSize,
    Qt,
    QTimer,
    QUrl,
)
from PySide6.QtGui import (
    QColor,
    QDrag,
    QIcon,
    QImage,
    QKeySequence,
    QPixmap,
    QShortcut,
)
from PySide6.QtWidgets import (
    QAbstractItemView,
    QApplication,
    QCheckBox,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QHBoxLayout,
    QInputDialog,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMenu,
    QMessageBox,
    QPlainTextEdit,
    QPushButton,
    QSystemTrayIcon,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

# ---------------------------------------------------------------------------
# Paths & Constants
# ---------------------------------------------------------------------------
APP_NAME = "VioletClip"
LOCAL_APP_DATA = os.environ.get("LOCALAPPDATA") or os.path.expanduser("~")
DATA_DIR = os.path.join(LOCAL_APP_DATA, APP_NAME)
IMG_DIR = os.path.join(DATA_DIR, "images")
DB_PATH = os.path.join(DATA_DIR, "violetclip.db")
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
ICON_DIR = os.path.join(SCRIPT_DIR, "assets", "icons")
APP_ICON_PATH = os.path.join(SCRIPT_DIR, "violetclip.ico")

MAX_HISTORY = 350
DEFAULT_BOARDS = ["General", "Wispr Flow", "School", "Code", "Media"]

URL_RE = re.compile(r"^\s*https?://\S+\s*$", re.IGNORECASE)
INLINE_URL_RE = re.compile(r"https?://\S+", re.IGNORECASE)
HEX_COLOR_RE = re.compile(r"^\s*#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{6}|[0-9a-fA-F]{8})\s*$")
TRACKING_PARAMS = {
    "utm_source", "utm_medium", "utm_campaign", "utm_term", "utm_content",
    "fbclid", "gclid", "mc_cid", "mc_eid", "ref", "ref_src", "si", "igshid",
}
CODE_HINTS = (
    "def ", "class ", "import ", "function ", "const ", "let ", "SELECT ",
    "INSERT ", "UPDATE ", "DELETE ", "CREATE TABLE", "Get-", "Set-", "$env:",
    "#!/", "<?php", "<div", "<script", "=>", "::", "public ", "private ",
)
SENSITIVE_WINDOW_KEYWORDS = (
    "keepass", "bitwarden", "1password", "lastpass", "dashlane",
    "proton pass", "roboform", "enpass", "nordpass", "credential manager",
    "windows security",
)

# Smart Hyperlink Auto-Keep Category Rules
DEV_DOMAINS = (
    "github.com", "gitlab.com", "stackoverflow.com", "stackexchange.com",
    "learn.microsoft.com", "developer.mozilla.org", "pypi.org", "npmjs.com",
    "docs.python.org", "readthedocs.io",
)
SCHOOL_WORK_DOMAINS = (
    "instructure.com", "docs.google.com", "drive.google.com", "slides.google.com",
    "sheets.google.com", "notion.so", "onedrive.live.com", "sharepoint.com",
    "office.com", "blackboard.com", "coursera.org",
)
DIRECT_FILE_EXTS = (
    ".pdf", ".zip", ".rar", ".7z", ".docx", ".xlsx", ".pptx", ".csv",
    ".py", ".ps1", ".json", ".png", ".jpg", ".jpeg", ".gif", ".mp4", ".mp3",
)

DEFAULT_LINK_RULES = {
    "keep_dev": True,
    "keep_school": True,
    "keep_files": True,
    "keep_mailto_local": True,
    "custom_domains": [],
}

# ---------------------------------------------------------------------------
# Smart Hyperlink Filter & Pure-Python Helpers
# ---------------------------------------------------------------------------
def should_keep_href(href: str, rules: dict) -> bool:
    """Returns True if an <a href> should be preserved based on smart categories + custom domains."""
    if not href:
        return False
    h = href.strip()
    low = h.lower()

    if rules.get("keep_mailto_local", True):
        if low.startswith(("mailto:", "file://", "tel:")):
            return True

    parsed = urlparse(h)
    host = (parsed.hostname or "").lower()
    path = (parsed.path or "").lower()

    if rules.get("keep_mailto_local", True):
        if host in ("localhost", "127.0.0.1", "::1") or host.endswith(".local"):
            return True

    if rules.get("keep_files", True):
        if any(path.endswith(ext) for ext in DIRECT_FILE_EXTS):
            return True

    if rules.get("keep_dev", True):
        if host.startswith(("docs.", "developer.", "api.")) or any(
            host == d or host.endswith("." + d) for d in DEV_DOMAINS
        ):
            return True

    if rules.get("keep_school", True):
        if host.endswith(".edu") or host.startswith("canvas.") or any(
            host == d or host.endswith("." + d) for d in SCHOOL_WORK_DOMAINS
        ):
            return True

    for dom in rules.get("custom_domains", []):
        d = dom.strip().lower().lstrip("*.")
        if not d:
            continue
        if host == d or host.endswith("." + d) or d in low:
            return True

    return False


class _SmartHyperlinkStripper(HTMLParser):
    """Unwraps <a ...> tags except those matching Smart Link Rules, keeping all other rich formatting."""
    VOID_TAGS = {
        "area", "base", "br", "col", "embed", "hr", "img", "input",
        "link", "meta", "param", "source", "track", "wbr",
    }

    def __init__(self, rules: dict):
        super().__init__(convert_charrefs=False)
        self.rules = rules or DEFAULT_LINK_RULES
        self.parts = []
        self._a_stack = []  # stack of bools: True if <a> was kept, False if stripped

    def _fmt_attrs(self, attrs) -> str:
        out = ""
        for k, v in attrs:
            if v is None:
                out += f" {k}"
            else:
                out += f' {k}="{v.replace(chr(34), "&quot;")}"'
        return out

    def handle_starttag(self, tag, attrs):
        if tag.lower() == "a":
            href = dict((k.lower(), v) for k, v in attrs).get("href", "")
            keep = should_keep_href(href, self.rules)
            self._a_stack.append(keep)
            if not keep:
                return
        self.parts.append(f"<{tag}{self._fmt_attrs(attrs)}>")

    def handle_startendtag(self, tag, attrs):
        if tag.lower() == "a":
            href = dict((k.lower(), v) for k, v in attrs).get("href", "")
            if not should_keep_href(href, self.rules):
                return
        self.parts.append(f"<{tag}{self._fmt_attrs(attrs)}/>")

    def handle_endtag(self, tag):
        if tag.lower() == "a":
            kept = self._a_stack.pop() if self._a_stack else False
            if not kept:
                return
        if tag.lower() not in self.VOID_TAGS:
            self.parts.append(f"</{tag}>")

    def handle_data(self, data):
        self.parts.append(data)

    def handle_entityref(self, name):
        self.parts.append(f"&{name};")

    def handle_charref(self, name):
        self.parts.append(f"&#{name};")

    def handle_comment(self, data):
        self.parts.append(f"<!--{data}-->")


def strip_hyperlinks_html(html_str: str, rules: dict = None) -> str:
    if not html_str:
        return ""
    parser = _SmartHyperlinkStripper(rules or DEFAULT_LINK_RULES)
    parser.feed(html_str)
    parser.close()
    return "".join(parser.parts)


def strip_urls_plain(text: str) -> str:
    cleaned = INLINE_URL_RE.sub("", text)
    return re.sub(r"[ \t]{2,}", " ", cleaned).strip()


def clean_tracking_url(url: str) -> str:
    s = url.strip()
    if not URL_RE.match(s):
        return url
    parsed = urlparse(s)
    kept = [(k, v) for k, v in parse_qsl(parsed.query, keep_blank_values=True) if k.lower() not in TRACKING_PARAMS]
    return urlunparse(parsed._replace(query=urlencode(kept)))


def _keystream(enc_key: bytes, nonce: bytes, length: int) -> bytes:
    out = bytearray()
    counter = 0
    while len(out) < length:
        block = hashlib.sha256(enc_key + nonce + counter.to_bytes(8, "big")).digest()
        out.extend(block)
        counter += 1
    return bytes(out[:length])


def derive_vault_keys(password: str, salt: bytes):
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 200_000, dklen=64)
    return dk[:32], dk[32:]


def encrypt_secret(plaintext: str, password: str) -> str:
    salt = secrets.token_bytes(16)
    nonce = secrets.token_bytes(16)
    enc_key, mac_key = derive_vault_keys(password, salt)
    pt = plaintext.encode("utf-8")
    ks = _keystream(enc_key, nonce, len(pt))
    ct = bytes(a ^ b for a, b in zip(pt, ks))
    tag = hmac.new(mac_key, salt + nonce + ct, hashlib.sha256).digest()
    return base64.b64encode(salt + nonce + tag + ct).decode("ascii")


def decrypt_secret(token: str, password: str) -> str:
    raw = base64.b64decode(token.encode("ascii"))
    if len(raw) < 64:
        raise ValueError("Corrupt vault entry")
    salt, nonce, tag, ct = raw[:16], raw[16:32], raw[32:64], raw[64:]
    enc_key, mac_key = derive_vault_keys(password, salt)
    expected = hmac.new(mac_key, salt + nonce + ct, hashlib.sha256).digest()
    if not hmac.compare_digest(tag, expected):
        raise ValueError("Invalid master password")
    ks = _keystream(enc_key, nonce, len(ct))
    pt = bytes(a ^ b for a, b in zip(ct, ks))
    return pt.decode("utf-8")


def classify_text(text: str, has_html: bool = False) -> str:
    stripped = text.strip()
    if HEX_COLOR_RE.match(stripped):
        return "color"
    if URL_RE.match(stripped):
        return "link"
    if "\n" in stripped and any(h in stripped for h in CODE_HINTS):
        return "code"
    if any(stripped.startswith(h) for h in CODE_HINTS):
        return "code"
    if (stripped.startswith("{") and stripped.endswith("}")) or (
        stripped.startswith("[") and stripped.endswith("]")
    ):
        try:
            json.loads(stripped)
            return "code"
        except Exception:
            pass
    if has_html:
        return "rich"
    return "text"


def expand_snippet(template: str, current_clip: str = "") -> str:
    now = datetime.datetime.now()
    out = template
    out = out.replace("{{date}}", now.strftime("%Y-%m-%d"))
    out = out.replace("{{time}}", now.strftime("%H:%M"))
    out = out.replace("{{datetime}}", now.strftime("%Y-%m-%d %H:%M"))
    out = out.replace("{{clipboard}}", current_clip or "")
    return out


def transform_text(text: str, mode: str) -> str:
    if mode == "upper":
        return text.upper()
    if mode == "lower":
        return text.lower()
    if mode == "title":
        return text.title()
    if mode == "trim":
        return "\n".join(line.strip() for line in text.strip().splitlines())
    if mode == "strip_urls":
        return strip_urls_plain(text)
    if mode == "clean_url":
        return clean_tracking_url(text)
    if mode == "json":
        try:
            return json.dumps(json.loads(text), indent=2, ensure_ascii=False)
        except Exception:
            return text
    return text


def relative_time(ts: float) -> str:
    diff = max(0, int(time.time() - ts))
    if diff < 60:
        return "just now"
    if diff < 3600:
        return f"{diff // 60}m ago"
    if diff < 86400:
        return f"{diff // 3600}h ago"
    return f"{diff // 86400}d ago"


def load_ui_icon(name: str) -> QIcon:
    p = os.path.join(ICON_DIR, f"{name}.png")
    if os.path.exists(p):
        return QIcon(p)
    return QIcon()


# ---------------------------------------------------------------------------
# Win32 Helpers (Global Hotkeys, Clipboard Owner Process, Auto-Paste, OCR)
# ---------------------------------------------------------------------------
IS_WINDOWS = sys.platform == "win32"

WM_HOTKEY = 0x0312
MOD_CONTROL = 0x0002
MOD_SHIFT = 0x0004
MOD_NOREPEAT = 0x4000
VK_V = 0x56
VK_S = 0x53
VK_Q = 0x51
HOTKEY_HISTORY_ID = 0x5643
HOTKEY_SNIPPETS_ID = 0x5653
HOTKEY_QUEUE_ID = 0x5651

if IS_WINDOWS:
    user32 = ctypes.windll.user32
    kernel32 = ctypes.windll.kernel32
    PROCESS_QUERY_LIMITED_INFORMATION = 0x1000

    class KEYBDINPUT(ctypes.Structure):
        _fields_ = [
            ("wVk", wintypes.WORD),
            ("wScan", wintypes.WORD),
            ("dwFlags", wintypes.DWORD),
            ("time", wintypes.DWORD),
            ("dwExtraInfo", ctypes.c_size_t),
        ]

    class _INPUT_UNION(ctypes.Union):
        _fields_ = [("ki", KEYBDINPUT)]

    class INPUT(ctypes.Structure):
        _fields_ = [("type", wintypes.DWORD), ("union", _INPUT_UNION)]

    INPUT_KEYBOARD = 1
    KEYEVENTF_KEYUP = 0x0002
    VK_CONTROL = 0x11

    def get_foreground_window_title() -> str:
        try:
            hwnd = user32.GetForegroundWindow()
            if not hwnd:
                return ""
            length = user32.GetWindowTextLengthW(hwnd)
            if length <= 0:
                return ""
            buf = ctypes.create_unicode_buffer(length + 1)
            user32.GetWindowTextW(hwnd, buf, length + 1)
            return buf.value
        except Exception:
            return ""

    def get_clipboard_owner_process() -> str:
        """Returns lowercase executable name of the process that placed the current item on the clipboard."""
        try:
            hwnd = user32.GetClipboardOwner()
            if not hwnd:
                return ""
            pid = wintypes.DWORD()
            user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
            if not pid.value:
                return ""
            hproc = kernel32.OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION, False, pid.value)
            if not hproc:
                return ""
            try:
                size = wintypes.DWORD(512)
                buf = ctypes.create_unicode_buffer(512)
                if kernel32.QueryFullProcessImageNameW(hproc, 0, buf, ctypes.byref(size)):
                    return os.path.basename(buf.value).lower()
            finally:
                kernel32.CloseHandle(hproc)
        except Exception:
            pass
        return ""

    def get_foreground_hwnd() -> int:
        try:
            return int(user32.GetForegroundWindow())
        except Exception:
            return 0

    def focus_hwnd(hwnd: int) -> None:
        if not hwnd:
            return
        try:
            user32.SetForegroundWindow(wintypes.HWND(hwnd))
        except Exception:
            pass

    def send_ctrl_v() -> None:
        try:
            events = (INPUT * 4)()
            events[0].type = INPUT_KEYBOARD
            events[0].union.ki = KEYBDINPUT(VK_CONTROL, 0, 0, 0, 0)
            events[1].type = INPUT_KEYBOARD
            events[1].union.ki = KEYBDINPUT(VK_V, 0, 0, 0, 0)
            events[2].type = INPUT_KEYBOARD
            events[2].union.ki = KEYBDINPUT(VK_V, 0, KEYEVENTF_KEYUP, 0, 0)
            events[3].type = INPUT_KEYBOARD
            events[3].union.ki = KEYBDINPUT(VK_CONTROL, 0, KEYEVENTF_KEYUP, 0, 0)
            user32.SendInput(4, ctypes.byref(events), ctypes.sizeof(INPUT))
        except Exception:
            pass

    def run_windows_ocr(image_path: str) -> str:
        safe_path = image_path.replace("'", "''")
        ps_script = f"""
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Runtime.WindowsRuntime
$asTaskGeneric = ([System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object {{
    $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1'
}})[0]
function Await($op, $resType) {{
    $m = $asTaskGeneric.MakeGenericMethod($resType)
    $t = $m.Invoke($null, @($op))
    $t.Wait(-1) | Out-Null
    return $t.Result
}}
[Windows.Storage.StorageFile,Windows.Storage,ContentType=WindowsRuntime] | Out-Null
[Windows.Graphics.Imaging.BitmapDecoder,Windows.Graphics.Imaging,ContentType=WindowsRuntime] | Out-Null
[Windows.Media.Ocr.OcrEngine,Windows.Media.Ocr,ContentType=WindowsRuntime] | Out-Null
$file = Await ([Windows.Storage.StorageFile]::GetFileFromPathAsync('{safe_path}')) ([Windows.Storage.StorageFile])
$stream = Await ($file.OpenAsync([Windows.Storage.FileAccessMode]::Read)) ([Windows.Storage.Streams.IRandomAccessStream])
$decoder = Await ([Windows.Graphics.Imaging.BitmapDecoder]::CreateAsync($stream)) ([Windows.Graphics.Imaging.BitmapDecoder])
$bitmap = Await ($decoder.GetSoftwareBitmapAsync()) ([Windows.Graphics.Imaging.SoftwareBitmap])
$engine = [Windows.Media.Ocr.OcrEngine]::TryCreateFromUserProfileLanguages()
$result = Await ($engine.RecognizeAsync($bitmap)) ([Windows.Media.Ocr.OcrResult])
Write-Output $result.Text
"""
        proc = subprocess.run(
            ["powershell.exe", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", ps_script],
            capture_output=True,
            text=True,
            timeout=20,
            creationflags=0x08000000,
        )
        if proc.returncode != 0:
            raise RuntimeError(proc.stderr.strip() or "Windows OCR failed")
        return proc.stdout.strip()
else:
    def get_foreground_window_title() -> str:
        return ""

    def get_clipboard_owner_process() -> str:
        return ""

    def get_foreground_hwnd() -> int:
        return 0

    def focus_hwnd(hwnd: int) -> None:
        pass

    def send_ctrl_v() -> None:
        pass

    def run_windows_ocr(image_path: str) -> str:
        raise RuntimeError("Windows OCR is only available on Windows 11")


def normalize_app_label(window_title: str, owner_proc: str = "") -> str:
    if owner_proc and ("wispr" in owner_proc or "flow" in owner_proc):
        return "Wispr Flow"
    if not window_title:
        return "Desktop"
    if "wispr" in window_title.lower():
        return "Wispr Flow"
    parts = re.split(r"\s+[-|\u2014\u2013]\s+", window_title.strip())
    cand = parts[-1].strip() if parts else window_title.strip()
    return cand[:32] if cand else "Desktop"


class WinHotkeyFilter(QAbstractNativeEventFilter):
    def __init__(self, on_history, on_snippets, on_queue):
        super().__init__()
        self._on_history = on_history
        self._on_snippets = on_snippets
        self._on_queue = on_queue

    def nativeEventFilter(self, eventType, message):
        if IS_WINDOWS and eventType in (b"windows_generic_MSG", b"windows_dispatcher_MSG"):
            try:
                msg = wintypes.MSG.from_address(int(message))
                if msg.message == WM_HOTKEY:
                    if msg.wParam == HOTKEY_HISTORY_ID:
                        self._on_history()
                        return True, 0
                    if msg.wParam == HOTKEY_SNIPPETS_ID:
                        self._on_snippets()
                        return True, 0
                    if msg.wParam == HOTKEY_QUEUE_ID:
                        self._on_queue()
                        return True, 0
            except Exception:
                pass
        return False, 0


# ---------------------------------------------------------------------------
# SQLite Storage Layer
# ---------------------------------------------------------------------------
class VaultDB:
    def __init__(self, db_path: str = DB_PATH):
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        os.makedirs(IMG_DIR, exist_ok=True)
        self.conn = sqlite3.connect(db_path)
        self.conn.row_factory = sqlite3.Row
        self._init_schema()

    def _init_schema(self):
        cur = self.conn.cursor()
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                kind TEXT NOT NULL,
                content TEXT NOT NULL,
                html_content TEXT DEFAULT '',
                file_paths TEXT DEFAULT '',
                content_hash TEXT UNIQUE NOT NULL,
                image_path TEXT DEFAULT '',
                source_app TEXT DEFAULT '',
                board TEXT DEFAULT 'General',
                pinned INTEGER DEFAULT 0,
                created_at REAL NOT NULL
            )
            """
        )
        cols = {r["name"] for r in cur.execute("PRAGMA table_info(history)").fetchall()}
        for col, ddl in [
            ("html_content", "TEXT DEFAULT ''"),
            ("file_paths", "TEXT DEFAULT ''"),
            ("board", "TEXT DEFAULT 'General'"),
        ]:
            if col not in cols:
                cur.execute(f"ALTER TABLE history ADD COLUMN {col} {ddl}")

        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS snippets (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                category TEXT DEFAULT 'General',
                keyword TEXT DEFAULT '',
                content TEXT NOT NULL,
                updated_at REAL NOT NULL
            )
            """
        )
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS private_vault (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                encrypted_blob TEXT NOT NULL,
                updated_at REAL NOT NULL
            )
            """
        )
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            )
            """
        )
        self.conn.commit()

        count = cur.execute("SELECT COUNT(*) FROM snippets").fetchone()[0]
        if count == 0 and self.get_setting("starter_seeded", "0") != "1":
            now = time.time()
            starters = [
                ("Today's Date Stamp", "General", "date", "{{date}} ({{time}})", now),
                ("Wrap Clipboard in Code Block", "Code", "codewrap", "```\n{{clipboard}}\n```", now),
                ("SQL Select Template", "Code", "sqlsel", "SELECT *\nFROM table_name\nWHERE created_at >= '{{date}}'\nLIMIT 50;", now),
            ]
            cur.executemany(
                "INSERT INTO snippets (title, category, keyword, content, updated_at) VALUES (?, ?, ?, ?, ?)",
                starters,
            )
            self.set_setting("starter_seeded", "1")
            self.conn.commit()

    def get_setting(self, key: str, default: str = "") -> str:
        row = self.conn.execute("SELECT value FROM settings WHERE key = ?", (key,)).fetchone()
        return row["value"] if row else default

    def set_setting(self, key: str, value: str) -> None:
        self.conn.execute(
            "INSERT INTO settings (key, value) VALUES (?, ?) ON CONFLICT(key) DO UPDATE SET value = excluded.value",
            (key, value),
        )
        self.conn.commit()

    def get_link_rules(self) -> dict:
        raw = self.get_setting("link_rules_json", "")
        if raw:
            try:
                parsed = json.loads(raw)
                merged = dict(DEFAULT_LINK_RULES)
                merged.update(parsed)
                return merged
            except Exception:
                pass
        return dict(DEFAULT_LINK_RULES)

    def save_link_rules(self, rules: dict) -> None:
        self.set_setting("link_rules_json", json.dumps(rules))

    def add_text_history(self, text: str, html_content: str = "", source_app: str = "", board: str = "General") -> int:
        kind = classify_text(text, has_html=bool(html_content))
        digest = hashlib.sha256(f"txt:{text}|html:{html_content[:200]}".encode("utf-8", errors="ignore")).hexdigest()
        now = time.time()
        cur = self.conn.cursor()
        existing = cur.execute("SELECT id FROM history WHERE content_hash = ?", (digest,)).fetchone()
        if existing:
            cur.execute(
                "UPDATE history SET created_at = ?, source_app = ?, html_content = ?, board = ? WHERE id = ?",
                (now, source_app, html_content, board, existing["id"]),
            )
            self.conn.commit()
            return existing["id"]
        cur.execute(
            "INSERT INTO history (kind, content, html_content, content_hash, source_app, board, created_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (kind, text, html_content, digest, source_app, board, now),
        )
        self.conn.commit()
        self._trim_history()
        return cur.lastrowid

    def add_files_history(self, paths: list, source_app: str = "", board: str = "General") -> int:
        clean_paths = [p for p in paths if p]
        if not clean_paths:
            return 0
        payload = json.dumps(clean_paths)
        names = [os.path.basename(p) or p for p in clean_paths]
        label = names[0] if len(names) == 1 else f"{names[0]} (+{len(names) - 1} more)"
        digest = hashlib.sha256(("files:" + payload).encode("utf-8", errors="ignore")).hexdigest()
        now = time.time()
        cur = self.conn.cursor()
        existing = cur.execute("SELECT id FROM history WHERE content_hash = ?", (digest,)).fetchone()
        if existing:
            cur.execute("UPDATE history SET created_at = ?, source_app = ? WHERE id = ?", (now, source_app, existing["id"]))
            self.conn.commit()
            return existing["id"]
        cur.execute(
            "INSERT INTO history (kind, content, file_paths, content_hash, source_app, board, created_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
            ("file", label, payload, digest, source_app, board, now),
        )
        self.conn.commit()
        self._trim_history()
        return cur.lastrowid

    def add_image_history(self, png_bytes: bytes, width: int, height: int, source_app: str = "", board: str = "Media") -> int:
        digest = hashlib.sha256(b"img:" + png_bytes).hexdigest()
        now = time.time()
        img_path = os.path.join(IMG_DIR, f"{digest[:16]}.png")
        if not os.path.exists(img_path):
            with open(img_path, "wb") as f:
                f.write(png_bytes)
        label = f"Screenshot ({width}x{height})"
        cur = self.conn.cursor()
        existing = cur.execute("SELECT id FROM history WHERE content_hash = ?", (digest,)).fetchone()
        if existing:
            cur.execute("UPDATE history SET created_at = ?, source_app = ? WHERE id = ?", (now, source_app, existing["id"]))
            self.conn.commit()
            return existing["id"]
        cur.execute(
            "INSERT INTO history (kind, content, content_hash, image_path, source_app, board, created_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
            ("image", label, digest, img_path, source_app, board, now),
        )
        self.conn.commit()
        self._trim_history()
        return cur.lastrowid

    def _trim_history(self):
        cur = self.conn.cursor()
        rows = cur.execute(
            "SELECT id, image_path FROM history WHERE pinned = 0 ORDER BY created_at DESC LIMIT -1 OFFSET ?",
            (MAX_HISTORY,),
        ).fetchall()
        for r in rows:
            if r["image_path"] and os.path.exists(r["image_path"]):
                try:
                    os.remove(r["image_path"])
                except OSError:
                    pass
            cur.execute("DELETE FROM history WHERE id = ?", (r["id"],))
        self.conn.commit()

    def source_apps(self):
        rows = self.conn.execute("SELECT DISTINCT source_app FROM history WHERE source_app != '' ORDER BY source_app").fetchall()
        return ["All Apps"] + [r["source_app"] for r in rows]

    def list_history(self, filter_kind: str = "all", board: str = "All Boards", source_app: str = "All Apps", query: str = ""):
        sql = "SELECT * FROM history WHERE 1=1"
        params = []
        if filter_kind == "pinned":
            sql += " AND pinned = 1"
        elif filter_kind in ("file", "rich", "code", "link", "image", "color", "text"):
            sql += " AND kind = ?"
            params.append(filter_kind)
        if board and board != "All Boards":
            sql += " AND board = ?"
            params.append(board)
        if source_app and source_app != "All Apps":
            sql += " AND source_app = ?"
            params.append(source_app)
        if query.strip():
            sql += " AND (LOWER(content) LIKE ? OR LOWER(source_app) LIKE ? OR LOWER(file_paths) LIKE ?)"
            q = f"%{query.strip().lower()}%"
            params.extend([q, q, q])
        sql += " ORDER BY pinned DESC, created_at DESC LIMIT 200"
        return self.conn.execute(sql, params).fetchall()

    def toggle_pin(self, item_id: int) -> None:
        self.conn.execute("UPDATE history SET pinned = CASE WHEN pinned = 1 THEN 0 ELSE 1 END WHERE id = ?", (item_id,))
        self.conn.commit()

    def set_board(self, item_id: int, board: str) -> None:
        self.conn.execute("UPDATE history SET board = ? WHERE id = ?", (board, item_id))
        self.conn.commit()

    def delete_history_item(self, item_id: int) -> None:
        row = self.conn.execute("SELECT image_path FROM history WHERE id = ?", (item_id,)).fetchone()
        if row and row["image_path"] and os.path.exists(row["image_path"]):
            try:
                os.remove(row["image_path"])
            except OSError:
                pass
        self.conn.execute("DELETE FROM history WHERE id = ?", (item_id,))
        self.conn.commit()

    def clear_unpinned(self) -> int:
        rows = self.conn.execute("SELECT id, image_path FROM history WHERE pinned = 0").fetchall()
        for r in rows:
            if r["image_path"] and os.path.exists(r["image_path"]):
                try:
                    os.remove(r["image_path"])
                except OSError:
                    pass
        cur = self.conn.execute("DELETE FROM history WHERE pinned = 0")
        self.conn.commit()
        return cur.rowcount

    def list_snippets(self, category: str = "All", query: str = ""):
        sql = "SELECT * FROM snippets WHERE 1=1"
        params = []
        if category and category != "All":
            sql += " AND category = ?"
            params.append(category)
        if query.strip():
            sql += " AND (LOWER(title) LIKE ? OR LOWER(content) LIKE ? OR LOWER(keyword) LIKE ?)"
            q = f"%{query.strip().lower()}%"
            params.extend([q, q, q])
        sql += " ORDER BY updated_at DESC"
        return self.conn.execute(sql, params).fetchall()

    def snippet_categories(self):
        rows = self.conn.execute("SELECT DISTINCT category FROM snippets ORDER BY category").fetchall()
        return ["All"] + [r["category"] for r in rows if r["category"]]

    def upsert_snippet(self, title: str, category: str, keyword: str, content: str, snippet_id=None) -> int:
        now = time.time()
        cur = self.conn.cursor()
        if snippet_id:
            cur.execute(
                "UPDATE snippets SET title=?, category=?, keyword=?, content=?, updated_at=? WHERE id=?",
                (title, category or "General", keyword, content, now, snippet_id),
            )
            self.conn.commit()
            return snippet_id
        cur.execute(
            "INSERT INTO snippets (title, category, keyword, content, updated_at) VALUES (?, ?, ?, ?, ?)",
            (title, category or "General", keyword, content, now),
        )
        self.conn.commit()
        return cur.lastrowid

    def delete_snippet(self, snippet_id: int) -> None:
        self.conn.execute("DELETE FROM snippets WHERE id = ?", (snippet_id,))
        self.conn.commit()

    def list_private(self):
        return self.conn.execute("SELECT * FROM private_vault ORDER BY updated_at DESC").fetchall()

    def add_private(self, title: str, plaintext: str, master_password: str) -> int:
        blob = encrypt_secret(plaintext, master_password)
        cur = self.conn.execute(
            "INSERT INTO private_vault (title, encrypted_blob, updated_at) VALUES (?, ?, ?)",
            (title, blob, time.time()),
        )
        self.conn.commit()
        return cur.lastrowid

    def delete_private(self, item_id: int) -> None:
        self.conn.execute("DELETE FROM private_vault WHERE id = ?", (item_id,))
        self.conn.commit()


# ---------------------------------------------------------------------------
# Violet Midnight Theme QSS
# ---------------------------------------------------------------------------
VIOLET_QSS = """
QWidget {
    background-color: #20152F;
    color: #E3C8FA;
    font-family: "Segoe UI", sans-serif;
    font-size: 13px;
}
QLabel#TitleLbl {
    color: #E3C8FA;
    font-size: 16px;
    font-weight: 700;
}
QLabel#SubLbl {
    color: #AD8BD6;
    font-size: 11px;
}
QLineEdit, QPlainTextEdit, QComboBox {
    background-color: #2C1D40;
    color: #E3C8FA;
    border: 1px solid #493366;
    border-radius: 8px;
    padding: 5px 9px;
    selection-background-color: #7854A3;
}
QLineEdit:focus, QPlainTextEdit:focus, QComboBox:focus {
    border: 1px solid #AD8BD6;
}
QPushButton {
    background-color: #3A2754;
    color: #E3C8FA;
    border: 1px solid #493366;
    border-radius: 7px;
    padding: 5px 9px;
    font-weight: 600;
}
QPushButton:hover {
    background-color: #493366;
    border-color: #AD8BD6;
}
QPushButton:checked {
    background-color: #7854A3;
    border-color: #E3C8FA;
    color: #FFFFFF;
}
QPushButton#GoldBtn {
    background-color: #493366;
    border-color: #F8C870;
    color: #F8C870;
}
QPushButton#GoldBtn:hover {
    background-color: #5C4080;
}
QPushButton#DangerBtn {
    background-color: #4A2040;
    border-color: #D46A92;
    color: #FFB8D2;
}
QTabWidget::pane {
    border: none;
    background: transparent;
}
QTabBar::tab {
    background-color: #2C1D40;
    color: #AD8BD6;
    border: 1px solid #493366;
    border-radius: 7px;
    padding: 6px 12px;
    margin-right: 4px;
    font-weight: 600;
}
QTabBar::tab:selected {
    background-color: #7854A3;
    color: #FFFFFF;
    border-color: #E3C8FA;
}
QListWidget {
    background-color: #191026;
    border: 1px solid #3A2754;
    border-radius: 10px;
    padding: 4px;
    outline: none;
}
QListWidget::item {
    background-color: #2C1D40;
    border: 1px solid #3A2754;
    border-radius: 8px;
    margin: 3px 2px;
    padding: 6px;
}
QListWidget::item:selected {
    background-color: #493366;
    border: 1px solid #AD8BD6;
}
QListWidget::item:hover {
    border: 1px solid #7854A3;
}
QScrollBar:vertical {
    background: #191026;
    width: 8px;
    border-radius: 4px;
}
QScrollBar::handle:vertical {
    background: #493366;
    border-radius: 4px;
    min-height: 24px;
}
QScrollBar::handle:vertical:hover {
    background: #7854A3;
}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0px;
}
QMenu {
    background-color: #2C1D40;
    border: 1px solid #7854A3;
    color: #E3C8FA;
    padding: 4px;
}
QMenu::item:selected {
    background-color: #7854A3;
    color: #FFFFFF;
}
QCheckBox {
    color: #E3C8FA;
    font-size: 12px;
}
"""


# ---------------------------------------------------------------------------
# Smart Hyperlink Rules Dialog
# ---------------------------------------------------------------------------
class LinkRulesDialog(QDialog):
    def __init__(self, rules: dict, parent=None):
        super().__init__(parent)
        self.setWindowTitle("VioletClip - Smart Hyperlink Filter Rules")
        self.setMinimumSize(430, 340)
        self.setStyleSheet(VIOLET_QSS)

        lay = QVBoxLayout(self)
        lay.setSpacing(8)

        intro = QLabel(
            "When 'No Links' is active, inline hyperlinks are stripped automatically while keeping bold, headings, lists, and tables. "
            "Check any smart categories you want VioletClip to KEEP clickable automatically:"
        )
        intro.setWordWrap(True)
        intro.setObjectName("SubLbl")
        lay.addWidget(intro)

        self.chk_dev = QCheckBox("Keep Dev & Docs links (GitHub, StackOverflow, docs.*, MDN, PyPI)")
        self.chk_dev.setChecked(rules.get("keep_dev", True))
        self.chk_school = QCheckBox("Keep School & Work links (*.edu, Canvas, Google Docs/Drive, Notion)")
        self.chk_school.setChecked(rules.get("keep_school", True))
        self.chk_files = QCheckBox("Keep Direct File links (.pdf, .zip, .docx, .py, .png, etc.)")
        self.chk_files.setChecked(rules.get("keep_files", True))
        self.chk_local = QCheckBox("Keep Email & Local links (mailto:, file://, localhost)")
        self.chk_local.setChecked(rules.get("keep_mailto_local", True))

        for c in (self.chk_dev, self.chk_school, self.chk_files, self.chk_local):
            lay.addWidget(c)

        lbl_cust = QLabel("Extra excluded domains (optional, one per line - e.g. youtube.com):")
        lbl_cust.setObjectName("SubLbl")
        self.ed_domains = QPlainTextEdit("\n".join(rules.get("custom_domains", [])))
        self.ed_domains.setPlaceholderText("Optional: add specific domains you always want to keep clickable")

        buttons = QDialogButtonBox(QDialogButtonBox.Save | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)

        lay.addWidget(lbl_cust)
        lay.addWidget(self.ed_domains, 1)
        lay.addWidget(buttons)

    def result_rules(self) -> dict:
        custom = [ln.strip().lower() for ln in self.ed_domains.toPlainText().splitlines() if ln.strip()]
        return {
            "keep_dev": self.chk_dev.isChecked(),
            "keep_school": self.chk_school.isChecked(),
            "keep_files": self.chk_files.isChecked(),
            "keep_mailto_local": self.chk_local.isChecked(),
            "custom_domains": sorted(set(custom)),
        }


# ---------------------------------------------------------------------------
# Cloud Sync Dialog (GitHub Repo/Gist + Base44 REST API)
# ---------------------------------------------------------------------------
class CloudSyncDialog(QDialog):
    def __init__(self, db: VaultDB, data_dir: str, on_merged_cb, parent=None):
        super().__init__(parent)
        self.db = db
        self.data_dir = data_dir
        self.on_merged_cb = on_merged_cb
        self.cfg = cloud_sync.load_sync_config(data_dir)

        self.setWindowTitle("VioletClip - Cloud Sync (GitHub & Base44)")
        self.setMinimumSize(470, 400)
        self.setStyleSheet(VIOLET_QSS)

        lay = QVBoxLayout(self)
        lay.setSpacing(8)

        intro = QLabel(
            "Sync your Snippets, Pinned Clips, and Smart Link Rules. "
            "Private Vault items and sync tokens are NEVER uploaded."
        )
        intro.setWordWrap(True)
        intro.setStyleSheet("color: #AD8BD6; font-size: 11px;")
        lay.addWidget(intro)

        self.tabs = QTabWidget()
        lay.addWidget(self.tabs, 1)

        # --- GitHub Tab ---
        gh_tab = QWidget()
        gh_lay = QVBoxLayout(gh_tab)
        gh_lay.setSpacing(7)

        mode_row = QHBoxLayout()
        mode_row.addWidget(QLabel("Mode:"))
        self.cmb_gh_mode = QComboBox()
        self.cmb_gh_mode.addItems(["Secret Gist (Recommended)", "Private Repository File"])
        self.cmb_gh_mode.setCurrentIndex(0 if self.cfg.get("github_mode") != "repo" else 1)
        self.cmb_gh_mode.currentIndexChanged.connect(self._toggle_gh_fields)
        mode_row.addWidget(self.cmb_gh_mode, 1)
        gh_lay.addLayout(mode_row)

        gh_lay.addWidget(QLabel("GitHub Personal Access Token (gist or repo scope):"))
        self.inp_gh_token = QLineEdit(self.cfg.get("github_token", ""))
        self.inp_gh_token.setEchoMode(QLineEdit.Password)
        self.inp_gh_token.setPlaceholderText("ghp_... or github_pat_...")
        gh_lay.addWidget(self.inp_gh_token)

        self.lbl_gist_id = QLabel("Secret Gist ID (leave blank on first push to auto-create):")
        self.inp_gist_id = QLineEdit(self.cfg.get("github_gist_id", ""))
        self.inp_gist_id.setPlaceholderText("Auto-filled after first Push to GitHub")
        gh_lay.addWidget(self.lbl_gist_id)
        gh_lay.addWidget(self.inp_gist_id)

        self.lbl_repo = QLabel("Repository (owner/repo), Branch, and JSON File Path:")
        gh_lay.addWidget(self.lbl_repo)
        repo_row = QHBoxLayout()
        self.inp_gh_repo = QLineEdit(self.cfg.get("github_repo", ""))
        self.inp_gh_repo.setPlaceholderText("username/violetclip-sync")
        self.inp_gh_branch = QLineEdit(self.cfg.get("github_branch", "main"))
        self.inp_gh_branch.setPlaceholderText("main")
        self.inp_gh_branch.setMaximumWidth(90)
        self.inp_gh_path = QLineEdit(self.cfg.get("github_path", "violetclip-sync.json"))
        self.inp_gh_path.setPlaceholderText("violetclip-sync.json")
        repo_row.addWidget(self.inp_gh_repo, 2)
        repo_row.addWidget(self.inp_gh_branch, 1)
        repo_row.addWidget(self.inp_gh_path, 2)
        gh_lay.addLayout(repo_row)

        gh_btns = QHBoxLayout()
        btn_gh_push = QPushButton("Push to GitHub")
        btn_gh_push.setObjectName("GoldBtn")
        btn_gh_push.clicked.connect(self._do_github_push)
        btn_gh_pull = QPushButton("Pull && Merge from GitHub")
        btn_gh_pull.clicked.connect(self._do_github_pull)
        gh_btns.addWidget(btn_gh_push)
        gh_btns.addWidget(btn_gh_pull)
        gh_lay.addLayout(gh_btns)
        gh_lay.addStretch(1)
        self.tabs.addTab(gh_tab, "GitHub Sync")

        # --- Base44 Tab ---
        b44_tab = QWidget()
        b44_lay = QVBoxLayout(b44_tab)
        b44_lay.setSpacing(7)

        b44_lay.addWidget(QLabel("Base44 Backend Function URL:"))
        self.inp_b44_url = QLineEdit(self.cfg.get("base44_url", ""))
        self.inp_b44_url.setPlaceholderText("https://your-app.base44.app/functions/violetclipSync")
        b44_lay.addWidget(self.inp_b44_url)

        auth_row = QHBoxLayout()
        auth_row.addWidget(QLabel("Auth Header:"))
        self.cmb_b44_auth = QComboBox()
        self.cmb_b44_auth.addItems(["bearer", "x-api-key"])
        idx = self.cmb_b44_auth.findText(self.cfg.get("base44_auth_mode", "bearer"))
        self.cmb_b44_auth.setCurrentIndex(idx if idx >= 0 else 0)
        auth_row.addWidget(self.cmb_b44_auth, 1)
        b44_lay.addLayout(auth_row)

        b44_lay.addWidget(QLabel("API Key / VIOLETCLIP_SYNC_KEY:"))
        self.inp_b44_key = QLineEdit(self.cfg.get("base44_api_key", ""))
        self.inp_b44_key.setEchoMode(QLineEdit.Password)
        self.inp_b44_key.setPlaceholderText("Matches VIOLETCLIP_SYNC_KEY in Base44")
        b44_lay.addWidget(self.inp_b44_key)

        b44_btns = QHBoxLayout()
        btn_b44_push = QPushButton("Push to Base44")
        btn_b44_push.setObjectName("GoldBtn")
        btn_b44_push.clicked.connect(self._do_base44_push)
        btn_b44_pull = QPushButton("Pull && Merge from Base44")
        btn_b44_pull.clicked.connect(self._do_base44_pull)
        b44_btns.addWidget(btn_b44_push)
        b44_btns.addWidget(btn_b44_pull)
        b44_lay.addLayout(b44_btns)
        b44_lay.addStretch(1)
        self.tabs.addTab(b44_tab, "Base44 API")

        # Status & Save/Close
        self.lbl_status = QLabel(self.cfg.get("last_sync_summary") or "Ready. Local SQLite works offline anytime.")
        self.lbl_status.setWordWrap(True)
        self.lbl_status.setStyleSheet("color: #F8C870; font-size: 11px;")
        lay.addWidget(self.lbl_status)

        btns = QDialogButtonBox(QDialogButtonBox.Save | QDialogButtonBox.Close)
        btns.accepted.connect(self._save_and_close)
        btns.rejected.connect(self.reject)
        lay.addWidget(btns)

        self._toggle_gh_fields()

    def _toggle_gh_fields(self):
        is_repo = self.cmb_gh_mode.currentIndex() == 1
        self.lbl_gist_id.setVisible(not is_repo)
        self.inp_gist_id.setVisible(not is_repo)
        self.lbl_repo.setVisible(is_repo)
        self.inp_gh_repo.setVisible(is_repo)
        self.inp_gh_branch.setVisible(is_repo)
        self.inp_gh_path.setVisible(is_repo)

    def _collect_cfg(self) -> dict:
        self.cfg.update({
            "github_mode": "repo" if self.cmb_gh_mode.currentIndex() == 1 else "gist",
            "github_token": self.inp_gh_token.text().strip(),
            "github_gist_id": self.inp_gist_id.text().strip(),
            "github_repo": self.inp_gh_repo.text().strip(),
            "github_branch": self.inp_gh_branch.text().strip() or "main",
            "github_path": self.inp_gh_path.text().strip() or "violetclip-sync.json",
            "base44_url": self.inp_b44_url.text().strip(),
            "base44_auth_mode": self.cmb_b44_auth.currentText(),
            "base44_api_key": self.inp_b44_key.text().strip(),
        })
        cloud_sync.save_sync_config(self.data_dir, self.cfg)
        return self.cfg

    def _save_and_close(self):
        self._collect_cfg()
        self.accept()

    def _set_status(self, msg: str):
        self.lbl_status.setText(msg)
        self.cfg["last_sync_summary"] = msg
        cloud_sync.save_sync_config(self.data_dir, self.cfg)

    def _do_github_push(self):
        cfg = self._collect_cfg()
        try:
            payload = cloud_sync.build_sync_payload(self.db)
            if cfg["github_mode"] == "repo":
                sha = cloud_sync.github_push_repo(
                    cfg["github_token"], cfg["github_repo"], cfg["github_path"], cfg["github_branch"], payload
                )
                self._set_status(
                    f"Pushed {len(payload['snippets'])} snippets & {len(payload['pinned_clips'])} pinned clips "
                    f"to GitHub repo (commit {sha})."
                )
            else:
                gid = cloud_sync.github_push_gist(cfg["github_token"], payload, cfg["github_gist_id"])
                self.inp_gist_id.setText(gid)
                self.cfg["github_gist_id"] = gid
                self._set_status(
                    f"Pushed {len(payload['snippets'])} snippets & {len(payload['pinned_clips'])} pinned clips "
                    f"to Secret Gist ({gid[:8]}...)."
                )
        except Exception as e:
            QMessageBox.warning(self, "GitHub Push Failed", str(e))

    def _do_github_pull(self):
        cfg = self._collect_cfg()
        try:
            if cfg["github_mode"] == "repo":
                payload = cloud_sync.github_pull_repo(
                    cfg["github_token"], cfg["github_repo"], cfg["github_path"], cfg["github_branch"]
                )
            else:
                payload = cloud_sync.github_pull_gist(cfg["github_token"], cfg["github_gist_id"])
            stats = cloud_sync.merge_sync_payload(self.db, payload)
            self.on_merged_cb()
            self._set_status(
                f"Merged from GitHub: +{stats['snippets_added']} snippets "
                f"({stats['snippets_updated']} updated), +{stats['pinned_added']} pinned clips."
            )
        except Exception as e:
            QMessageBox.warning(self, "GitHub Pull Failed", str(e))

    def _do_base44_push(self):
        cfg = self._collect_cfg()
        try:
            payload = cloud_sync.build_sync_payload(self.db)
            cloud_sync.base44_push(cfg["base44_url"], cfg["base44_auth_mode"], cfg["base44_api_key"], payload)
            self._set_status(
                f"Pushed {len(payload['snippets'])} snippets & {len(payload['pinned_clips'])} pinned clips to Base44."
            )
        except Exception as e:
            QMessageBox.warning(self, "Base44 Push Failed", str(e))

    def _do_base44_pull(self):
        cfg = self._collect_cfg()
        try:
            payload = cloud_sync.base44_pull(cfg["base44_url"], cfg["base44_auth_mode"], cfg["base44_api_key"])
            stats = cloud_sync.merge_sync_payload(self.db, payload)
            self.on_merged_cb()
            self._set_status(
                f"Merged from Base44: +{stats['snippets_added']} snippets "
                f"({stats['snippets_updated']} updated), +{stats['pinned_added']} pinned clips."
            )
        except Exception as e:
            QMessageBox.warning(self, "Base44 Pull Failed", str(e))


# ---------------------------------------------------------------------------
# Drag-and-Drop Card List Widget
# ---------------------------------------------------------------------------
class DraggableClipList(QListWidget):
    def __init__(self, strip_links_fn, link_rules_fn, parent=None):
        super().__init__(parent)
        self._strip_links_fn = strip_links_fn
        self._link_rules_fn = link_rules_fn
        self.setDragEnabled(True)
        self.setSelectionMode(QAbstractItemView.ExtendedSelection)
        self.setIconSize(QSize(40, 40))
        self.setSpacing(2)

    def startDrag(self, supportedActions):
        items = self.selectedItems()
        if not items:
            return
        data = items[0].data(Qt.UserRole)
        if not data:
            return
        mime = QMimeData()
        kind = data.get("kind", "text")

        if kind == "file" and data.get("file_paths"):
            try:
                paths = json.loads(data["file_paths"])
                urls = [QUrl.fromLocalFile(p) for p in paths if os.path.exists(p)]
                if urls:
                    mime.setUrls(urls)
                mime.setText("\n".join(paths))
            except Exception:
                mime.setText(data.get("content", ""))
        elif kind == "image" and data.get("image_path") and os.path.exists(data["image_path"]):
            mime.setImageData(QImage(data["image_path"]))
            mime.setUrls([QUrl.fromLocalFile(data["image_path"])])
        else:
            if len(items) > 1:
                merged = "\n".join(it.data(Qt.UserRole).get("content", "") for it in items if it.data(Qt.UserRole))
                mime.setText(merged)
            else:
                text = data.get("content", "")
                html = data.get("html_content", "")
                if html:
                    if self._strip_links_fn():
                        html = strip_hyperlinks_html(html, self._link_rules_fn())
                    mime.setHtml(html)
                mime.setText(text)

        drag = QDrag(self)
        drag.setMimeData(mime)
        drag.exec(Qt.CopyAction)


# ---------------------------------------------------------------------------
# Edge-Peek Handle Window
# ---------------------------------------------------------------------------
class EdgePeekHandle(QWidget):
    def __init__(self, on_reveal):
        super().__init__()
        self._on_reveal = on_reveal
        self.setWindowFlags(Qt.Tool | Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint)
        self.setStyleSheet(
            "background-color: #7854A3; border-left: 2px solid #F8C870; border-top-left-radius: 8px; border-bottom-left-radius: 8px;"
        )
        self.setToolTip("Hover or click to open VioletClip drawer")
        self.resize(10, 150)
        self.position_on_edge()

    def position_on_edge(self):
        screen = QApplication.primaryScreen()
        if not screen:
            return
        geo = screen.availableGeometry()
        self.move(geo.right() - self.width() + 1, geo.top() + (geo.height() - self.height()) // 2)

    def enterEvent(self, event):
        self._on_reveal()
        super().enterEvent(event)

    def mousePressEvent(self, event):
        self._on_reveal()
        super().mousePressEvent(event)


# ---------------------------------------------------------------------------
# Snippet Editor Dialog
# ---------------------------------------------------------------------------
class SnippetDialog(QDialog):
    def __init__(self, parent=None, title="", category="General", keyword="", content=""):
        super().__init__(parent)
        self.setWindowTitle("VioletClip - Snippet Editor")
        self.setMinimumSize(440, 360)
        self.setStyleSheet(VIOLET_QSS)

        layout = QVBoxLayout(self)
        layout.setSpacing(8)

        self.ed_title = QLineEdit(title)
        self.ed_title.setPlaceholderText("Snippet title")

        row = QHBoxLayout()
        self.ed_cat = QLineEdit(category)
        self.ed_cat.setPlaceholderText("Category (General, School, Code...)")
        self.ed_key = QLineEdit(keyword)
        self.ed_key.setPlaceholderText("Trigger keyword (optional)")
        row.addWidget(self.ed_cat, 2)
        row.addWidget(self.ed_key, 1)

        hint = QLabel("Placeholders: {{date}}, {{time}}, {{datetime}}, {{clipboard}}")
        hint.setObjectName("SubLbl")

        self.ed_content = QPlainTextEdit(content)
        self.ed_content.setPlaceholderText("Enter snippet text or template...")

        buttons = QDialogButtonBox(QDialogButtonBox.Save | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self._validate_and_accept)
        buttons.rejected.connect(self.reject)

        layout.addWidget(QLabel("Title"))
        layout.addWidget(self.ed_title)
        layout.addWidget(QLabel("Category & Keyword"))
        layout.addLayout(row)
        layout.addWidget(QLabel("Content"))
        layout.addWidget(hint)
        layout.addWidget(self.ed_content, 1)
        layout.addWidget(buttons)

    def _validate_and_accept(self):
        if not self.ed_title.text().strip() or not self.ed_content.toPlainText().strip():
            QMessageBox.warning(self, APP_NAME, "Please provide both a title and snippet content.")
            return
        self.accept()

    def values(self):
        return (
            self.ed_title.text().strip(),
            self.ed_cat.text().strip() or "General",
            self.ed_key.text().strip(),
            self.ed_content.toPlainText(),
        )


# ---------------------------------------------------------------------------
# Main VioletClip Drawer Window
# ---------------------------------------------------------------------------
class VioletClipWindow(QWidget):
    def __init__(self, db: VaultDB):
        super().__init__()
        self.db = db
        self.paused = False
        self.skip_pw_managers = self.db.get_setting("skip_pw_managers", "1") == "1"
        self.auto_paste = self.db.get_setting("auto_paste", "1") == "1"
        self.keep_open = self.db.get_setting("keep_open", "1") == "1"
        self.strip_links = self.db.get_setting("strip_links", "1") == "1"
        self.wispr_autoroute = self.db.get_setting("wispr_autoroute", "1") == "1"
        self.link_rules = self.db.get_link_rules()
        self.queue_mode = False
        self.paste_queue = []
        self.active_filter = "all"
        self._ignore_next_clip = False
        self._last_external_hwnd = 0
        self._vault_password = None

        self.setWindowTitle("VioletClip - Clipboard Shelf & Snippet Vault")
        self.setMinimumSize(460, 650)
        self.resize(480, 740)
        if os.path.exists(APP_ICON_PATH):
            self.setWindowIcon(QIcon(APP_ICON_PATH))

        self.edge_handle = EdgePeekHandle(self._reveal_from_edge)
        self._apply_window_flags()
        self.setStyleSheet(VIOLET_QSS)
        self._build_ui()
        self._setup_shortcuts()
        self._setup_clipboard()
        self._setup_tray()
        self.refresh_history()
        self.refresh_snippets()
        self.refresh_private_vault()
        self._dock_right()

    def _apply_window_flags(self):
        flags = Qt.Window | Qt.WindowTitleHint | Qt.WindowCloseButtonHint | Qt.WindowMinimizeButtonHint
        if self.keep_open:
            flags |= Qt.WindowStaysOnTopHint
        was_visible = self.isVisible()
        self.setWindowFlags(flags)
        if was_visible:
            self.show()

    def _dock_right(self):
        screen = QApplication.primaryScreen()
        if not screen:
            return
        geo = screen.availableGeometry()
        self.resize(480, min(geo.height() - 40, 820))
        self.move(geo.right() - self.width() - 6, geo.top() + 20)

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(10, 10, 10, 10)
        root.setSpacing(7)

        # Header Bar
        hdr = QHBoxLayout()
        title_box = QVBoxLayout()
        title_box.setSpacing(0)
        lbl_t = QLabel("VioletClip")
        lbl_t.setObjectName("TitleLbl")
        self.lbl_sub = QLabel("Ctrl+Shift+V Shelf | Ctrl+Shift+S Snippets | Ctrl+Shift+Q Queue")
        self.lbl_sub.setObjectName("SubLbl")
        title_box.addWidget(lbl_t)
        title_box.addWidget(self.lbl_sub)
        hdr.addLayout(title_box, 1)

        self.btn_strip_links = QPushButton("No Links")
        self.btn_strip_links.setIcon(load_ui_icon("strip-links"))
        self.btn_strip_links.setCheckable(True)
        self.btn_strip_links.setChecked(self.strip_links)
        self.btn_strip_links.setToolTip("Smart hyperlink filter: strips inline article links while auto-keeping smart categories")
        self.btn_strip_links.toggled.connect(self._on_toggle_strip_links)

        self.btn_link_rules = QPushButton("Rules")
        self.btn_link_rules.setToolTip("Configure Smart Hyperlink auto-keep categories & custom domain exclusions")
        self.btn_link_rules.clicked.connect(self._open_link_rules)

        self.btn_queue = QPushButton("Q (0)")
        self.btn_queue.setIcon(load_ui_icon("paste-queue"))
        self.btn_queue.setCheckable(True)
        self.btn_queue.setToolTip("Paste Queue: copy several items, then press Ctrl+Shift+Q to paste 1-by-1")
        self.btn_queue.toggled.connect(self._on_toggle_queue)

        self.btn_keep = QPushButton("Pin")
        self.btn_keep.setIcon(load_ui_icon("edge-peek"))
        self.btn_keep.setCheckable(True)
        self.btn_keep.setChecked(self.keep_open)
        self.btn_keep.setToolTip("Checked: Stay docked on top. Unchecked: Collapse to right-edge peek handle.")
        self.btn_keep.toggled.connect(self._on_toggle_keep_open)

        self.btn_pause = QPushButton("Pause")
        self.btn_pause.setCheckable(True)
        self.btn_pause.toggled.connect(self._on_toggle_pause)

        for b in (self.btn_strip_links, self.btn_link_rules, self.btn_queue, self.btn_keep, self.btn_pause):
            hdr.addWidget(b)
        root.addLayout(hdr)

        # Search Bar
        self.search_box = QLineEdit()
        self.search_box.setPlaceholderText("Search clips, files, Wispr Flow, snippets... (Shift+Click = Plain Text)")
        self.search_box.setClearButtonEnabled(True)
        self.search_box.textChanged.connect(self._on_search_changed)
        root.addWidget(self.search_box)

        # Tabs
        self.tabs = QTabWidget()
        self.tabs.currentChanged.connect(lambda _: self._on_search_changed(self.search_box.text()))
        root.addWidget(self.tabs, 1)

        # --- TAB 1: LIVE CLIPBOARD SHELF ---
        tab_hist = QWidget()
        h_lay = QVBoxLayout(tab_hist)
        h_lay.setContentsMargins(0, 6, 0, 0)
        h_lay.setSpacing(6)

        filter_row = QHBoxLayout()
        filter_row.setSpacing(4)
        self.filter_buttons = {}
        for key, label in [
            ("all", "All"),
            ("pinned", "Pinned"),
            ("file", "Files"),
            ("rich", "Rich"),
            ("code", "Code"),
            ("image", "Images"),
        ]:
            b = QPushButton(label)
            b.setCheckable(True)
            b.setChecked(key == "all")
            b.clicked.connect(lambda checked, k=key: self._set_filter(k))
            self.filter_buttons[key] = b
            filter_row.addWidget(b)
        h_lay.addLayout(filter_row)

        sub_filter = QHBoxLayout()
        self.cmb_board = QComboBox()
        self.cmb_board.addItems(["All Boards"] + DEFAULT_BOARDS)
        self.cmb_board.currentTextChanged.connect(lambda _: self.refresh_history())

        self.cmb_app = QComboBox()
        self.cmb_app.addItem("All Apps")
        self.cmb_app.currentTextChanged.connect(lambda _: self.refresh_history())

        sub_filter.addWidget(QLabel("Board:"))
        sub_filter.addWidget(self.cmb_board, 1)
        sub_filter.addWidget(QLabel("App:"))
        sub_filter.addWidget(self.cmb_app, 1)
        h_lay.addLayout(sub_filter)

        self.hist_list = DraggableClipList(lambda: self.strip_links, lambda: self.link_rules)
        self.hist_list.itemActivated.connect(self._paste_selected_history)
        self.hist_list.setContextMenuPolicy(Qt.CustomContextMenu)
        self.hist_list.customContextMenuRequested.connect(self._history_context_menu)
        h_lay.addWidget(self.hist_list, 1)

        h_actions = QHBoxLayout()
        btn_paste = QPushButton("Paste")
        btn_paste.setObjectName("GoldBtn")
        btn_paste.clicked.connect(self._paste_selected_history)
        btn_plain = QPushButton("Plain")
        btn_plain.setToolTip("Paste selected item as clean plain text")
        btn_plain.clicked.connect(lambda: self._paste_selected_history(force_plain=True))
        btn_pin = QPushButton("Pin")
        btn_pin.setIcon(load_ui_icon("pinboard"))
        btn_pin.clicked.connect(self._pin_selected_history)
        btn_snip = QPushButton("+Snippet")
        btn_snip.clicked.connect(self._promote_history_to_snippet)
        btn_clear = QPushButton("Clear")
        btn_clear.setObjectName("DangerBtn")
        btn_clear.clicked.connect(self._clear_unpinned)

        for b in (btn_paste, btn_plain, btn_pin, btn_snip, btn_clear):
            h_actions.addWidget(b)
        h_lay.addLayout(h_actions)

        self.tabs.addTab(tab_hist, load_ui_icon("violetclip"), "Shelf")

        # --- TAB 2: SNIPPET VAULT ---
        tab_snip = QWidget()
        s_lay = QVBoxLayout(tab_snip)
        s_lay.setContentsMargins(0, 6, 0, 0)
        s_lay.setSpacing(6)

        s_top = QHBoxLayout()
        self.cmb_cat = QComboBox()
        self.cmb_cat.currentTextChanged.connect(lambda _: self.refresh_snippets())
        btn_new_snip = QPushButton("+ New Snippet")
        btn_new_snip.setObjectName("GoldBtn")
        btn_new_snip.clicked.connect(self._new_snippet)
        s_top.addWidget(QLabel("Category:"))
        s_top.addWidget(self.cmb_cat, 1)
        s_top.addWidget(btn_new_snip)
        s_lay.addLayout(s_top)

        self.snip_list = QListWidget()
        self.snip_list.setSpacing(2)
        self.snip_list.itemActivated.connect(self._paste_selected_snippet)
        self.snip_list.setContextMenuPolicy(Qt.CustomContextMenu)
        self.snip_list.customContextMenuRequested.connect(self._snippet_context_menu)
        s_lay.addWidget(self.snip_list, 1)

        s_actions = QHBoxLayout()
        btn_spaste = QPushButton("Paste Snippet")
        btn_spaste.setObjectName("GoldBtn")
        btn_spaste.clicked.connect(self._paste_selected_snippet)
        btn_sedit = QPushButton("Edit")
        btn_sedit.clicked.connect(self._edit_selected_snippet)
        btn_sdel = QPushButton("Delete")
        btn_sdel.setObjectName("DangerBtn")
        btn_sdel.clicked.connect(self._delete_selected_snippet)
        for b in (btn_spaste, btn_sedit, btn_sdel):
            s_actions.addWidget(b)
        s_lay.addLayout(s_actions)

        self.tabs.addTab(tab_snip, load_ui_icon("snippet-vault"), "Snippets")

        # --- TAB 3: ENCRYPTED PRIVATE VAULT ---
        tab_priv = QWidget()
        p_lay = QVBoxLayout(tab_priv)
        p_lay.setContentsMargins(0, 6, 0, 0)
        p_lay.setSpacing(6)

        p_top = QHBoxLayout()
        self.lbl_vault_state = QLabel("Vault Locked (PBKDF2-SHA256)")
        self.lbl_vault_state.setObjectName("SubLbl")
        self.btn_unlock = QPushButton("Unlock Vault")
        self.btn_unlock.setObjectName("GoldBtn")
        self.btn_unlock.clicked.connect(self._toggle_unlock_vault)
        self.btn_add_priv = QPushButton("+ Add Secret")
        self.btn_add_priv.setEnabled(False)
        self.btn_add_priv.clicked.connect(self._add_private_secret)
        p_top.addWidget(self.lbl_vault_state, 1)
        p_top.addWidget(self.btn_unlock)
        p_top.addWidget(self.btn_add_priv)
        p_lay.addLayout(p_top)

        self.priv_list = QListWidget()
        self.priv_list.itemActivated.connect(self._paste_selected_private)
        p_lay.addWidget(self.priv_list, 1)

        p_actions = QHBoxLayout()
        btn_ppaste = QPushButton("Copy / Paste Secret")
        btn_ppaste.setObjectName("GoldBtn")
        btn_ppaste.clicked.connect(self._paste_selected_private)
        btn_pdel = QPushButton("Delete Secret")
        btn_pdel.setObjectName("DangerBtn")
        btn_pdel.clicked.connect(self._delete_selected_private)
        p_actions.addWidget(btn_ppaste)
        p_actions.addWidget(btn_pdel)
        p_lay.addLayout(p_actions)

        self.tabs.addTab(tab_priv, load_ui_icon("private-vault"), "Private")

        # Footer Toggles
        foot = QHBoxLayout()
        self.chk_autopaste = QCheckBox("Auto-paste")
        self.chk_autopaste.setChecked(self.auto_paste)
        self.chk_autopaste.toggled.connect(self._on_toggle_autopaste)

        self.chk_wispr = QCheckBox("Auto-route Wispr Flow")
        self.chk_wispr.setChecked(self.wispr_autoroute)
        self.chk_wispr.toggled.connect(self._on_toggle_wispr)

        self.chk_pw = QCheckBox("Skip passwords")
        self.chk_pw.setChecked(self.skip_pw_managers)
        self.chk_pw.toggled.connect(self._on_toggle_pw)

        foot.addWidget(self.chk_autopaste)
        foot.addWidget(self.chk_wispr)
        foot.addStretch(1)
        foot.addWidget(self.chk_pw)
        self.btn_sync = QPushButton("Sync")
        self.btn_sync.setToolTip("Sync Snippets, Pinboards & Link Rules with GitHub or Base44")
        self.btn_sync.clicked.connect(self._open_cloud_sync)
        foot.addWidget(self.btn_sync)
        root.addLayout(foot)

    def _setup_shortcuts(self):
        QShortcut(QKeySequence(Qt.Key_Escape), self, activated=self._collapse_to_edge_if_unpinned)

    def _setup_clipboard(self):
        self.clipboard = QApplication.clipboard()
        self.clipboard.dataChanged.connect(self._on_clipboard_changed)

    def _setup_tray(self):
        self.tray = QSystemTrayIcon(self)
        if os.path.exists(APP_ICON_PATH):
            self.tray.setIcon(QIcon(APP_ICON_PATH))
        else:
            self.tray.setIcon(load_ui_icon("violetclip"))
        self.tray.setToolTip("VioletClip - Clipboard Shelf & Snippet Vault")

        menu = QMenu()
        menu.addAction("Show / Hide Shelf (Ctrl+Shift+V)", self.toggle_popup_history)
        menu.addAction("Open Snippet Vault (Ctrl+Shift+S)", self.toggle_popup_snippets)
        menu.addAction("Paste Next in Queue (Ctrl+Shift+Q)", self.paste_next_in_queue)
        menu.addSeparator()
        menu.addAction("Smart Hyperlink Rules...", self._open_link_rules)
        menu.addAction("Cloud Sync (GitHub / Base44)...", self._open_cloud_sync)
        menu.addAction("Toggle Strip Hyperlinks", lambda: self.btn_strip_links.toggle())
        menu.addAction("Pause / Resume Capture", lambda: self.btn_pause.toggle())
        menu.addAction("Open Data Folder", lambda: os.startfile(DATA_DIR) if IS_WINDOWS else None)
        menu.addSeparator()
        menu.addAction("Quit VioletClip", self._quit_app)

        self.tray.setContextMenu(menu)
        self.tray.activated.connect(
            lambda reason: self.toggle_popup_history() if reason == QSystemTrayIcon.Trigger else None
        )
        self.tray.show()

    def _quit_app(self):
        self.edge_handle.close()
        QApplication.quit()

    def _open_link_rules(self):
        dlg = LinkRulesDialog(self.link_rules, self)
        if dlg.exec() == QDialog.Accepted:
            self.link_rules = dlg.result_rules()
            self.db.save_link_rules(self.link_rules)

    def _open_cloud_sync(self):
        def _after_merge():
            self.link_rules = self.db.get_link_rules()
            self.refresh_history()
            self.refresh_snippets()
        dlg = CloudSyncDialog(self.db, DATA_DIR, _after_merge, self)
        dlg.exec()

    def _allow_domain_quickly(self, url_str: str):
        host = (urlparse(url_str.strip()).hostname or "").lower()
        if not host:
            return
        custom = set(self.link_rules.get("custom_domains", []))
        custom.add(host)
        self.link_rules["custom_domains"] = sorted(custom)
        self.db.save_link_rules(self.link_rules)
        self.tray.showMessage(APP_NAME, f"Added '{host}' to Smart Hyperlink exclusions.", QSystemTrayIcon.Information, 1800)

    # --- Edge-Peek & Hotkeys ---
    def _reveal_from_edge(self):
        self._capture_prev_window()
        self.edge_handle.hide()
        self._dock_right()
        self._reveal()

    def _collapse_to_edge_if_unpinned(self):
        if not self.keep_open:
            self.hide()
            self.edge_handle.position_on_edge()
            self.edge_handle.show()

    def toggle_popup_history(self):
        if self.isVisible() and self.isActiveWindow() and self.tabs.currentIndex() == 0:
            self._collapse_to_edge_if_unpinned() if not self.keep_open else self.hide()
            return
        self._capture_prev_window()
        self.tabs.setCurrentIndex(0)
        self.edge_handle.hide()
        self._reveal()

    def toggle_popup_snippets(self):
        if self.isVisible() and self.isActiveWindow() and self.tabs.currentIndex() == 1:
            self._collapse_to_edge_if_unpinned() if not self.keep_open else self.hide()
            return
        self._capture_prev_window()
        self.tabs.setCurrentIndex(1)
        self.edge_handle.hide()
        self._reveal()

    def _capture_prev_window(self):
        hwnd = get_foreground_hwnd()
        if hwnd and hwnd != int(self.winId()):
            self._last_external_hwnd = hwnd

    def _reveal(self):
        self.showNormal()
        self.raise_()
        self.activateWindow()
        self.search_box.setFocus()
        self.search_box.selectAll()

    def closeEvent(self, event):
        event.ignore()
        self.hide()
        if not self.keep_open:
            self.edge_handle.position_on_edge()
            self.edge_handle.show()
        self.tray.showMessage(
            APP_NAME,
            "VioletClip stays active in your tray (Ctrl+Shift+V or hover right edge).",
            QSystemTrayIcon.Information,
            1800,
        )

    # --- Toggles ---
    def _on_toggle_strip_links(self, checked: bool):
        self.strip_links = checked
        self.db.set_setting("strip_links", "1" if checked else "0")

    def _on_toggle_queue(self, checked: bool):
        self.queue_mode = checked
        if not checked:
            self.paste_queue.clear()
        self._update_queue_label()

    def _update_queue_label(self):
        self.btn_queue.setText(f"Q ({len(self.paste_queue)})")

    def _on_toggle_keep_open(self, checked: bool):
        self.keep_open = checked
        self.db.set_setting("keep_open", "1" if checked else "0")
        self._apply_window_flags()
        if checked:
            self.edge_handle.hide()
        else:
            self.edge_handle.position_on_edge()

    def _on_toggle_pause(self, checked: bool):
        self.paused = checked
        self.btn_pause.setText("Paused" if checked else "Pause")

    def _on_toggle_autopaste(self, checked: bool):
        self.auto_paste = checked
        self.db.set_setting("auto_paste", "1" if checked else "0")

    def _on_toggle_wispr(self, checked: bool):
        self.wispr_autoroute = checked
        self.db.set_setting("wispr_autoroute", "1" if checked else "0")

    def _on_toggle_pw(self, checked: bool):
        self.skip_pw_managers = checked
        self.db.set_setting("skip_pw_managers", "1" if checked else "0")

    # --- Clipboard Capture ---
    def _on_clipboard_changed(self):
        if self._ignore_next_clip:
            self._ignore_next_clip = False
            return
        if self.paused:
            return

        raw_title = get_foreground_window_title()
        owner_proc = get_clipboard_owner_process()

        if self.skip_pw_managers and raw_title:
            low = raw_title.lower()
            if any(k in low for k in SENSITIVE_WINDOW_KEYWORDS):
                return

        src_app = normalize_app_label(raw_title, owner_proc)
        is_wispr = (src_app == "Wispr Flow") or ("wispr" in owner_proc) or ("flow" in owner_proc and "wispr" in raw_title.lower())
        target_board = "Wispr Flow" if (is_wispr and self.wispr_autoroute) else "General"

        mime = self.clipboard.mimeData()
        if not mime:
            return

        # 1. Copied Files (PDFs, ZIPs, images, scripts, folders)
        if mime.hasUrls():
            local_files = [u.toLocalFile() for u in mime.urls() if u.isLocalFile() and u.toLocalFile()]
            if local_files:
                item_id = self.db.add_files_history(local_files, src_app, board=target_board)
                if self.queue_mode and item_id:
                    self.paste_queue.append({"kind": "file", "file_paths": json.dumps(local_files), "content": local_files[0]})
                    self._update_queue_label()
                self.refresh_history()
                return

        # 2. Screenshots / Images
        if mime.hasImage():
            img = self.clipboard.image()
            if not img.isNull():
                buf = QBuffer()
                buf.open(QIODevice.WriteOnly)
                img.save(buf, "PNG")
                png_bytes = bytes(buf.data())
                if png_bytes:
                    item_id = self.db.add_image_history(png_bytes, img.width(), img.height(), src_app, board="Media")
                    if self.queue_mode and item_id:
                        rows = self.db.list_history(query="")
                        if rows:
                            self.paste_queue.append(dict(rows[0]))
                            self._update_queue_label()
                    self.refresh_history()
                return

        # 3. Rich Text (HTML) + Plain Text
        if mime.hasText() or mime.hasHtml():
            text = self.clipboard.text() or ""
            html = mime.html() if mime.hasHtml() else ""
            # Smart check: keep standalone URLs intact; apply smart link filter to rich HTML
            if html and self.strip_links and not URL_RE.match(text.strip()):
                html = strip_hyperlinks_html(html, self.link_rules)
            if text.strip() or html.strip():
                self.db.add_text_history(text, html, src_app, board=target_board)
                if self.queue_mode:
                    self.paste_queue.append({"kind": "rich" if html else "text", "content": text, "html_content": html})
                    self._update_queue_label()
                self.refresh_history()

    # --- Filtering & Rendering ---
    def _set_filter(self, key: str):
        self.active_filter = key
        for k, btn in self.filter_buttons.items():
            btn.setChecked(k == key)
        self.refresh_history()

    def _on_search_changed(self, _text: str):
        if self.tabs.currentIndex() == 0:
            self.refresh_history()
        elif self.tabs.currentIndex() == 1:
            self.refresh_snippets()

    def refresh_history(self):
        cur_app = self.cmb_app.currentText() or "All Apps"
        apps = self.db.source_apps()
        self.cmb_app.blockSignals(True)
        self.cmb_app.clear()
        self.cmb_app.addItems(apps)
        idx = self.cmb_app.findText(cur_app)
        self.cmb_app.setCurrentIndex(idx if idx >= 0 else 0)
        self.cmb_app.blockSignals(False)

        self.hist_list.clear()
        rows = self.db.list_history(
            self.active_filter,
            self.cmb_board.currentText(),
            self.cmb_app.currentText(),
            self.search_box.text(),
        )
        file_ico = load_ui_icon("file-shelf")
        for r in rows:
            pin_mark = "[PIN] " if r["pinned"] else ""
            tag = r["kind"].upper()
            age = relative_time(r["created_at"])
            meta = f"[{tag}] {r['board']}  |  {age}" + (f"  |  {r['source_app']}" if r["source_app"] else "")

            if r["kind"] == "image":
                item = QListWidgetItem(f"{pin_mark}{r['content']}\n{meta}")
                if r["image_path"] and os.path.exists(r["image_path"]):
                    px = QPixmap(r["image_path"]).scaled(40, 40, Qt.KeepAspectRatio, Qt.SmoothTransformation)
                    item.setIcon(QIcon(px))
            elif r["kind"] == "file":
                item = QListWidgetItem(f"{pin_mark}[FILE] {r['content']}\n{meta}")
                item.setIcon(file_ico)
            else:
                preview = " ".join(r["content"].strip().splitlines())
                if len(preview) > 105:
                    preview = preview[:102] + "..."
                item = QListWidgetItem(f"{pin_mark}{preview}\n{meta}")
                if r["kind"] == "color":
                    px = QPixmap(28, 28)
                    px.fill(QColor(r["content"].strip()))
                    item.setIcon(QIcon(px))

            item.setData(Qt.UserRole, dict(r))
            self.hist_list.addItem(item)

    def refresh_snippets(self):
        current_cat = self.cmb_cat.currentText() or "All"
        self.cmb_cat.blockSignals(True)
        self.cmb_cat.clear()
        self.cmb_cat.addItems(self.db.snippet_categories())
        idx = self.cmb_cat.findText(current_cat)
        self.cmb_cat.setCurrentIndex(idx if idx >= 0 else 0)
        self.cmb_cat.blockSignals(False)

        self.snip_list.clear()
        for r in self.db.list_snippets(self.cmb_cat.currentText(), self.search_box.text()):
            kw = f"  ;{r['keyword']}" if r["keyword"] else ""
            preview = " ".join(r["content"].strip().splitlines())
            if len(preview) > 95:
                preview = preview[:92] + "..."
            item = QListWidgetItem(f"{r['title']}  [{r['category']}]{kw}\n{preview}")
            item.setData(Qt.UserRole, dict(r))
            self.snip_list.addItem(item)

    def refresh_private_vault(self):
        self.priv_list.clear()
        for r in self.db.list_private():
            status = "[UNLOCKED]" if self._vault_password else "[LOCKED]"
            item = QListWidgetItem(f"{status} {r['title']}\nSaved {relative_time(r['updated_at'])}")
            item.setData(Qt.UserRole, dict(r))
            self.priv_list.addItem(item)

    # --- Paste & Queue ---
    def _put_on_clipboard_and_paste(self, text=None, html=None, image_path=None, file_paths=None):
        self._ignore_next_clip = True
        mime = QMimeData()
        if file_paths:
            urls = [QUrl.fromLocalFile(p) for p in file_paths if os.path.exists(p)]
            if urls:
                mime.setUrls(urls)
            mime.setText("\n".join(file_paths))
            self.clipboard.setMimeData(mime)
        elif image_path and os.path.exists(image_path):
            self.clipboard.setImage(QImage(image_path))
        elif html:
            clean_html = strip_hyperlinks_html(html, self.link_rules) if self.strip_links else html
            mime.setHtml(clean_html)
            mime.setText(text or "")
            self.clipboard.setMimeData(mime)
        elif text is not None:
            self.clipboard.setText(text)

        if self.auto_paste:
            if not self.keep_open:
                self._collapse_to_edge_if_unpinned()
            target_hwnd = self._last_external_hwnd
            QTimer.singleShot(80, lambda: self._do_autopaste(target_hwnd))

    def _do_autopaste(self, hwnd: int):
        if hwnd:
            focus_hwnd(hwnd)
        QTimer.singleShot(60, send_ctrl_v)

    def paste_next_in_queue(self):
        if not self.paste_queue:
            self.tray.showMessage(APP_NAME, "Paste Queue is empty.", QSystemTrayIcon.Information, 1500)
            return
        self._capture_prev_window()
        nxt = self.paste_queue.pop(0)
        self._update_queue_label()
        if nxt.get("kind") == "file" and nxt.get("file_paths"):
            self._put_on_clipboard_and_paste(file_paths=json.loads(nxt["file_paths"]))
        elif nxt.get("kind") == "image":
            self._put_on_clipboard_and_paste(image_path=nxt.get("image_path"))
        else:
            self._put_on_clipboard_and_paste(text=nxt.get("content", ""), html=nxt.get("html_content", ""))

    def _selected_history_items(self):
        return [it.data(Qt.UserRole) for it in self.hist_list.selectedItems() if it.data(Qt.UserRole)]

    def _paste_selected_history(self, force_plain: bool = False):
        items = self._selected_history_items()
        if not items:
            return
        if QApplication.keyboardModifiers() & Qt.ShiftModifier:
            force_plain = True

        if len(items) > 1:
            merged = "\n".join(x["content"] for x in items)
            self._put_on_clipboard_and_paste(text=merged)
            return

        data = items[0]
        if data["kind"] == "file" and data["file_paths"]:
            self._put_on_clipboard_and_paste(file_paths=json.loads(data["file_paths"]))
        elif data["kind"] == "image":
            self._put_on_clipboard_and_paste(image_path=data["image_path"])
        elif data["html_content"] and not force_plain:
            self._put_on_clipboard_and_paste(text=data["content"], html=data["html_content"])
        else:
            self._put_on_clipboard_and_paste(text=data["content"])

    def _pin_selected_history(self):
        for data in self._selected_history_items():
            self.db.toggle_pin(data["id"])
        self.refresh_history()

    def _promote_history_to_snippet(self):
        items = self._selected_history_items()
        if not items or items[0]["kind"] in ("image", "file"):
            QMessageBox.information(self, APP_NAME, "Select a text or code clip to save as a snippet.")
            return
        data = items[0]
        first_line = data["content"].strip().splitlines()[0][:40]
        dlg = SnippetDialog(self, title=first_line, category=data["board"], content=data["content"])
        if dlg.exec() == QDialog.Accepted:
            self.db.upsert_snippet(*dlg.values())
            self.refresh_snippets()
            self.tabs.setCurrentIndex(1)

    def _clear_unpinned(self):
        ans = QMessageBox.question(self, APP_NAME, "Clear all unpinned history? (Pinned items & Snippets are kept.)")
        if ans == QMessageBox.Yes:
            self.db.clear_unpinned()
            self.refresh_history()

    def _ocr_image_item(self, data):
        img_path = data.get("image_path", "")
        if not img_path or not os.path.exists(img_path):
            return
        try:
            extracted = run_windows_ocr(img_path)
            if not extracted:
                QMessageBox.information(self, APP_NAME, "No readable text was detected in this image.")
                return
            self.db.add_text_history(extracted, "", "Windows OCR")
            self.refresh_history()
            self._put_on_clipboard_and_paste(text=extracted)
        except Exception as e:
            QMessageBox.warning(self, APP_NAME, f"OCR could not extract text:\n{e}")

    def _history_context_menu(self, pos: QPoint):
        items = self._selected_history_items()
        if not items:
            return
        data = items[0]
        menu = QMenu(self)

        if len(items) > 1:
            menu.addAction(
                f"Merge {len(items)} Selected (Newline)",
                lambda: self._put_on_clipboard_and_paste(text="\n".join(x["content"] for x in items)),
            )
            menu.addAction(
                f"Merge {len(items)} Selected (Comma)",
                lambda: self._put_on_clipboard_and_paste(text=", ".join(x["content"].strip() for x in items)),
            )
            menu.addSeparator()

        menu.addAction("Paste (Rich / Default)", lambda: self._paste_selected_history(force_plain=False))
        if data["kind"] not in ("image", "file"):
            menu.addAction("Paste Plain Text (Shift+Click)", lambda: self._paste_selected_history(force_plain=True))
        menu.addAction("Add to Paste Queue", lambda: (self.paste_queue.append(data), self._update_queue_label()))
        menu.addAction("Pin / Unpin", self._pin_selected_history)

        bmenu = menu.addMenu("Move to Pinboard")
        for bname in DEFAULT_BOARDS:
            bmenu.addAction(bname, lambda b=bname, d=data: (self.db.set_board(d["id"], b), self.refresh_history()))

        if data["kind"] == "image":
            menu.addAction(load_ui_icon("ocr-scan"), "Extract Text (Windows 11 OCR)", lambda: self._ocr_image_item(data))
        elif data["kind"] == "file":
            paths = json.loads(data["file_paths"]) if data["file_paths"] else []
            if paths and IS_WINDOWS and os.path.exists(paths[0]):
                menu.addAction("Open File Location", lambda p=paths[0]: subprocess.Popen(["explorer", "/select,", p]))
        else:
            tmenu = menu.addMenu("Clean & Transform")
            tmenu.addAction("Remove URLs from Text", lambda: self._put_on_clipboard_and_paste(text=transform_text(data["content"], "strip_urls")))
            tmenu.addAction("Clean Tracking Params (utm_*)", lambda: self._put_on_clipboard_and_paste(text=transform_text(data["content"], "clean_url")))
            tmenu.addAction("UPPERCASE", lambda: self._put_on_clipboard_and_paste(text=transform_text(data["content"], "upper")))
            tmenu.addAction("lowercase", lambda: self._put_on_clipboard_and_paste(text=transform_text(data["content"], "lower")))
            tmenu.addAction("Title Case", lambda: self._put_on_clipboard_and_paste(text=transform_text(data["content"], "title")))
            tmenu.addAction("Trim Whitespace", lambda: self._put_on_clipboard_and_paste(text=transform_text(data["content"], "trim")))
            tmenu.addAction("Pretty-Print JSON", lambda: self._put_on_clipboard_and_paste(text=transform_text(data["content"], "json")))
            menu.addAction("Save to Snippet Vault...", self._promote_history_to_snippet)
            if data["kind"] == "link":
                menu.addAction("Open Link in Browser", lambda: webbrowser.open(data["content"].strip()))
                menu.addAction("Always Keep Links to This Domain", lambda: self._allow_domain_quickly(data["content"]))

        menu.addSeparator()
        menu.addAction("Delete", lambda: (self.db.delete_history_item(data["id"]), self.refresh_history()))
        menu.exec(self.hist_list.mapToGlobal(pos))

    # --- Snippet Vault Actions ---
    def _selected_snippet_data(self):
        it = self.snip_list.currentItem()
        return it.data(Qt.UserRole) if it else None

    def _new_snippet(self):
        dlg = SnippetDialog(self)
        if dlg.exec() == QDialog.Accepted:
            self.db.upsert_snippet(*dlg.values())
            self.refresh_snippets()

    def _edit_selected_snippet(self):
        data = self._selected_snippet_data()
        if not data:
            return
        dlg = SnippetDialog(self, data["title"], data["category"], data["keyword"], data["content"])
        if dlg.exec() == QDialog.Accepted:
            self.db.upsert_snippet(*dlg.values(), snippet_id=data["id"])
            self.refresh_snippets()

    def _delete_selected_snippet(self):
        data = self._selected_snippet_data()
        if not data:
            return
        self.db.delete_snippet(data["id"])
        self.refresh_snippets()

    def _paste_selected_snippet(self):
        data = self._selected_snippet_data()
        if not data:
            return
        expanded = expand_snippet(data["content"], self.clipboard.text() or "")
        self._put_on_clipboard_and_paste(text=expanded)

    def _snippet_context_menu(self, pos: QPoint):
        data = self._selected_snippet_data()
        if not data:
            return
        menu = QMenu(self)
        menu.addAction("Paste Snippet", self._paste_selected_snippet)
        menu.addAction("Edit Snippet...", self._edit_selected_snippet)
        menu.addSeparator()
        menu.addAction("Delete Snippet", self._delete_selected_snippet)
        menu.exec(self.snip_list.mapToGlobal(pos))

    # --- Private Encrypted Vault Actions ---
    def _toggle_unlock_vault(self):
        if self._vault_password:
            self._vault_password = None
            self.lbl_vault_state.setText("Vault Locked (PBKDF2-SHA256)")
            self.btn_unlock.setText("Unlock Vault")
            self.btn_add_priv.setEnabled(False)
            self.refresh_private_vault()
            return

        pw, ok = QInputDialog.getText(
            self,
            "Unlock Private Vault",
            "Enter your Private Vault master password:",
            QLineEdit.Password,
        )
        if not ok or not pw:
            return

        check_tok = self.db.get_setting("vault_check_token", "")
        if check_tok:
            try:
                if decrypt_secret(check_tok, pw) != "VIOLETCLIP_OK":
                    raise ValueError("Mismatch")
            except Exception:
                QMessageBox.warning(self, APP_NAME, "Incorrect master password.")
                return
        else:
            self.db.set_setting("vault_check_token", encrypt_secret("VIOLETCLIP_OK", pw))

        self._vault_password = pw
        self.lbl_vault_state.setText("Vault Unlocked (local session)")
        self.btn_unlock.setText("Lock Vault")
        self.btn_add_priv.setEnabled(True)
        self.refresh_private_vault()

    def _add_private_secret(self):
        if not self._vault_password:
            return
        title, ok1 = QInputDialog.getText(self, "New Private Secret", "Label / Title:")
        if not ok1 or not title.strip():
            return
        secret, ok2 = QInputDialog.getMultiLineText(self, "New Private Secret", "Secret text (stored encrypted):")
        if not ok2 or not secret.strip():
            return
        self.db.add_private(title.strip(), secret, self._vault_password)
        self.refresh_private_vault()

    def _paste_selected_private(self):
        if not self._vault_password:
            QMessageBox.information(self, APP_NAME, "Unlock the Private Vault first.")
            return
        it = self.priv_list.currentItem()
        if not it:
            return
        data = it.data(Qt.UserRole)
        try:
            pt = decrypt_secret(data["encrypted_blob"], self._vault_password)
            self._put_on_clipboard_and_paste(text=pt)
        except Exception:
            QMessageBox.warning(self, APP_NAME, "Could not decrypt this entry with the current password.")

    def _delete_selected_private(self):
        it = self.priv_list.currentItem()
        if not it:
            return
        data = it.data(Qt.UserRole)
        self.db.delete_private(data["id"])
        self.refresh_private_vault()


# ---------------------------------------------------------------------------
# Entry Point
# ---------------------------------------------------------------------------
def main():
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)
    app.setApplicationName(APP_NAME)

    db = VaultDB()
    win = VioletClipWindow(db)

    hotkey_filter = None
    if IS_WINDOWS:
        try:
            user32.RegisterHotKey(None, HOTKEY_HISTORY_ID, MOD_CONTROL | MOD_SHIFT | MOD_NOREPEAT, VK_V)
            user32.RegisterHotKey(None, HOTKEY_SNIPPETS_ID, MOD_CONTROL | MOD_SHIFT | MOD_NOREPEAT, VK_S)
            user32.RegisterHotKey(None, HOTKEY_QUEUE_ID, MOD_CONTROL | MOD_SHIFT | MOD_NOREPEAT, VK_Q)
            hotkey_filter = WinHotkeyFilter(
                win.toggle_popup_history,
                win.toggle_popup_snippets,
                win.paste_next_in_queue,
            )
            app.installNativeEventFilter(hotkey_filter)
        except Exception:
            pass

    win.show()
    code = app.exec()

    if IS_WINDOWS:
        try:
            user32.UnregisterHotKey(None, HOTKEY_HISTORY_ID)
            user32.UnregisterHotKey(None, HOTKEY_SNIPPETS_ID)
            user32.UnregisterHotKey(None, HOTKEY_QUEUE_ID)
        except Exception:
            pass
    sys.exit(code)


if __name__ == "__main__":
    main()
