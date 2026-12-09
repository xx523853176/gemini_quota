import base64
import ctypes
import ctypes.wintypes
import hashlib
import json
import math
import os
import random
import re
import shutil
import socket
import struct
import subprocess
import sys
import threading
import time
import traceback
import urllib.parse
import urllib.request
from datetime import datetime, timedelta
from pathlib import Path

import psutil
import requests
from PySide6.QtCore import (
    QAbstractNativeEventFilter,
    QObject,
    QPoint,
    QPointF,
    QRectF,
    QSize,
    Qt,
    QTimer,
    Signal,
)
from PySide6.QtGui import (
    QBrush,
    QColor,
    QConicalGradient,
    QCursor,
    QFont,
    QFontMetricsF,
    QIcon,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPen,
    QPixmap,
    QRadialGradient,
)
from PySide6.QtWidgets import (
    QApplication,
    QCheckBox,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QMenu,
    QPushButton,
    QSlider,
    QSystemTrayIcon,
    QVBoxLayout,
    QWidget,
)

# ================= 基础配置（全量便携存放在脚本同级目录） =================
APP_DIR = (
    Path(sys.executable).resolve().parent
    if getattr(sys, "frozen", False)
    else Path(__file__).resolve().parent
)
PROFILE_DIR = APP_DIR / "browser_profile"
DATA_FILE = APP_DIR / "quota_cache.json"
CONFIG_FILE = APP_DIR / "config.json"
API_SESSION_FILE = APP_DIR / "api_session.json"
AGY_SESSION_FILE = APP_DIR / "agy_session.json"
STUDIO_SESSION_FILE = APP_DIR / "aistudio_session.json"
BUBBLES_FILE = APP_DIR / "bubbles.json"
LOG_FILE = APP_DIR / "debug.log"
APP_DIR.mkdir(parents=True, exist_ok=True)

GEMINI_URL = "https://gemini.google.com/app"
AGY_URL = "https://antigravity.google.com/remote"
STUDIO_URL = "https://aistudio.google.com/rate-limit?timeRange=last-1-day"
REFRESH_OPTIONS = [
    ("15秒", 15),
    ("30秒", 30),
    ("1分", 60),
    ("5分", 300),
    ("10分", 600),
    ("20分", 1200),
    ("关闭", 0),
]
STUDIO_USAGE_INTERVAL_OPTIONS = [
    ("1分", 1),
    ("5分", 5),
    ("15分", 15),
    ("30分", 30),
    ("仅手动", 0),
]

DEFAULT_CONFIG: dict = {
    "x": None,
    "y": None,
    "refresh_seconds": 300,
    "studio_usage_interval_min": 5,
    "alpha_pct": 92,
    "theme": "charcoal",
    "keep_warm": True,
    "locked": False,
    "always_on_top": True,
    "show_gemini": True,
    "show_ag_gemini": True,
    "show_ag_cg": True,
    "show_studio": False,
    "bubble_enabled": True,
    "bubble_on_change": True,
    "bubble_on_warn": True,
    "bubble_on_countdown": True,
    "bubble_on_reset": True,
    "bubble_on_idle": True,
}

THEME_OPTIONS = [
    ("深炭", "charcoal"),
    ("浅白", "light"),
    ("深蓝", "navy"),
]

UI_THEMES: dict[str, dict] = {
    "charcoal": {
        "bg_start": "#111318",
        "bg_end": "#151820",
        "bg_alpha": 252,
        "subcard": "#1a1e27",
        "subcard_hover": "#222733",
        "subcard_border": (255, 255, 255, 24),
        "subcard_hover_border": (255, 255, 255, 48),
        "border": (255, 255, 255, 40),
        "border_hover": (255, 255, 255, 62),
        "divider": (255, 255, 255, 22),
        "text_primary": "#f1f3f7",
        "text_secondary": "#8e95a4",
        "text_muted": "#697080",
        "track_bg": (255, 255, 255, 18),
        "track_border": (255, 255, 255, 24),
        "orbit_base": (255, 255, 255, 38),
        "orbit_accent": "#4285f4",
        "warn": "#f59e0b",
        "danger": "#f87171",
        "ok": "#34d399",
        "cdp": "#fbbf24",
        "sources": {
            "gemini": "#60a5fa",
            "ag_gem": "#a78bfa",
            "ag_cg": "#f07fb2",
            "studio": "#34d399",
        },
        "bubble_bg_start": (22, 23, 36, 248),
        "bubble_bg_end": (27, 24, 40, 248),
        "bubble_border": (167, 139, 250, 86),
        "bubble_warn": (245, 158, 11, 130),
        "bubble_danger": (248, 113, 113, 145),
        "bubble_celebrate": (52, 211, 153, 125),
        "bubble_dot_fill": (24, 24, 38, 242),
        "bubble_delta": "#93c5fd",
        "menu_hover": "rgba(255, 255, 255, 0.10)",
        "settings_card_bg": "rgba(26, 30, 39, 0.96)",
        "settings_card_bd": "rgba(255, 255, 255, 0.10)",
        "pill_bg": "rgba(255, 255, 255, 0.05)",
        "pill_bd": "rgba(255, 255, 255, 0.14)",
        "pill_hover_bd": "rgba(255, 255, 255, 0.30)",
        "pill_active_bg": "#f1f3f7",
        "pill_active_fg": "#111318",
        "btn_bg": "rgba(255, 255, 255, 0.07)",
        "btn_bd": "rgba(255, 255, 255, 0.15)",
        "btn_hover_bg": "rgba(255, 255, 255, 0.13)",
        "check_default": "#e6e7ea",
        "check_tick": "#111318",
        "check_off_bg": (255, 255, 255, 10),
        "check_off_bd": (255, 255, 255, 86),
        "kbd_bg": "rgba(255, 255, 255, 0.07)",
        "kbd_bd": "rgba(255, 255, 255, 0.18)",
        "kbd_bd_b": "rgba(255, 255, 255, 0.24)",
        "slider_track": "rgba(255, 255, 255, 0.14)",
        "slider_fill": "#3186ff",
        "slider_handle": "#f1f3f7",
        "slider_handle_bd": "rgba(17, 19, 24, 0.55)",
        "tooltip_pill_bg": (255, 255, 255, 11),
        "tooltip_pill_bd": (255, 255, 255, 24),
        "tooltip_lock_bg": (255, 255, 255, 5),
        "tooltip_lock_bd": (255, 255, 255, 14),
    },
    "light": {
        "bg_start": "#f8f9fb",
        "bg_end": "#f1f4f8",
        "bg_alpha": 252,
        "subcard": "#ffffff",
        "subcard_hover": "#f8fafc",
        "subcard_border": (15, 23, 42, 24),
        "subcard_hover_border": (15, 23, 42, 48),
        "border": (15, 23, 42, 36),
        "border_hover": (15, 23, 42, 60),
        "divider": (15, 23, 42, 24),
        "text_primary": "#181c24",
        "text_secondary": "#5c6575",
        "text_muted": "#7b8494",
        "track_bg": (15, 23, 42, 16),
        "track_border": (15, 23, 42, 22),
        "orbit_base": (15, 23, 42, 34),
        "orbit_accent": "#2563eb",
        "warn": "#d97706",
        "danger": "#dc2626",
        "ok": "#059669",
        "cdp": "#d97706",
        "sources": {
            "gemini": "#2563eb",
            "ag_gem": "#7c3aed",
            "ag_cg": "#db2777",
            "studio": "#059669",
        },
        "bubble_bg_start": (251, 249, 255, 252),
        "bubble_bg_end": (244, 241, 252, 252),
        "bubble_border": (124, 58, 237, 76),
        "bubble_warn": (217, 119, 6, 130),
        "bubble_danger": (220, 38, 38, 140),
        "bubble_celebrate": (5, 150, 105, 120),
        "bubble_dot_fill": (250, 248, 255, 248),
        "bubble_delta": "#2563eb",
        "menu_hover": "rgba(15, 23, 42, 0.07)",
        "settings_card_bg": "rgba(255, 255, 255, 0.96)",
        "settings_card_bd": "rgba(15, 23, 42, 0.10)",
        "pill_bg": "rgba(15, 23, 42, 0.04)",
        "pill_bd": "rgba(15, 23, 42, 0.14)",
        "pill_hover_bd": "rgba(15, 23, 42, 0.30)",
        "pill_active_bg": "#181c24",
        "pill_active_fg": "#ffffff",
        "btn_bg": "rgba(15, 23, 42, 0.05)",
        "btn_bd": "rgba(15, 23, 42, 0.14)",
        "btn_hover_bg": "rgba(15, 23, 42, 0.10)",
        "check_default": "#181c24",
        "check_tick": "#ffffff",
        "check_off_bg": (15, 23, 42, 8),
        "check_off_bd": (15, 23, 42, 72),
        "kbd_bg": "rgba(15, 23, 42, 0.05)",
        "kbd_bd": "rgba(15, 23, 42, 0.16)",
        "kbd_bd_b": "rgba(15, 23, 42, 0.24)",
        "slider_track": "rgba(15, 23, 42, 0.14)",
        "slider_fill": "#2563eb",
        "slider_handle": "#ffffff",
        "slider_handle_bd": "rgba(15, 23, 42, 0.35)",
        "tooltip_pill_bg": (15, 23, 42, 10),
        "tooltip_pill_bd": (15, 23, 42, 24),
        "tooltip_lock_bg": (15, 23, 42, 5),
        "tooltip_lock_bd": (15, 23, 42, 14),
    },
    "navy": {
        "bg_start": "#0d1322",
        "bg_end": "#11192d",
        "bg_alpha": 252,
        "subcard": "#151f36",
        "subcard_hover": "#1c2946",
        "subcard_border": (147, 197, 253, 30),
        "subcard_hover_border": (147, 197, 253, 58),
        "border": (147, 197, 253, 50),
        "border_hover": (147, 197, 253, 76),
        "divider": (147, 197, 253, 30),
        "text_primary": "#eef4ff",
        "text_secondary": "#8ea3c9",
        "text_muted": "#6b80a8",
        "track_bg": (147, 197, 253, 20),
        "track_border": (147, 197, 253, 28),
        "orbit_base": (147, 197, 253, 42),
        "orbit_accent": "#4285f4",
        "warn": "#f59e0b",
        "danger": "#f87171",
        "ok": "#34d399",
        "cdp": "#fbbf24",
        "sources": {
            "gemini": "#60a5fa",
            "ag_gem": "#a78bfa",
            "ag_cg": "#f07fb2",
            "studio": "#34d399",
        },
        "bubble_bg_start": (16, 22, 42, 248),
        "bubble_bg_end": (22, 24, 48, 248),
        "bubble_border": (167, 139, 250, 92),
        "bubble_warn": (245, 158, 11, 135),
        "bubble_danger": (248, 113, 113, 145),
        "bubble_celebrate": (52, 211, 153, 125),
        "bubble_dot_fill": (18, 24, 44, 242),
        "bubble_delta": "#93c5fd",
        "menu_hover": "rgba(147, 197, 253, 0.12)",
        "settings_card_bg": "rgba(21, 31, 54, 0.96)",
        "settings_card_bd": "rgba(147, 197, 253, 0.15)",
        "pill_bg": "rgba(147, 197, 253, 0.06)",
        "pill_bd": "rgba(147, 197, 253, 0.18)",
        "pill_hover_bd": "rgba(147, 197, 253, 0.36)",
        "pill_active_bg": "#eef4ff",
        "pill_active_fg": "#0d1322",
        "btn_bg": "rgba(147, 197, 253, 0.08)",
        "btn_bd": "rgba(147, 197, 253, 0.20)",
        "btn_hover_bg": "rgba(147, 197, 253, 0.15)",
        "check_default": "#eef4ff",
        "check_tick": "#0d1322",
        "check_off_bg": (147, 197, 253, 12),
        "check_off_bd": (147, 197, 253, 86),
        "kbd_bg": "rgba(147, 197, 253, 0.08)",
        "kbd_bd": "rgba(147, 197, 253, 0.22)",
        "kbd_bd_b": "rgba(147, 197, 253, 0.30)",
        "slider_track": "rgba(147, 197, 253, 0.18)",
        "slider_fill": "#4285f4",
        "slider_handle": "#eef4ff",
        "slider_handle_bd": "rgba(13, 19, 34, 0.55)",
        "tooltip_pill_bg": (147, 197, 253, 12),
        "tooltip_pill_bd": (147, 197, 253, 28),
        "tooltip_lock_bg": (147, 197, 253, 5),
        "tooltip_lock_bd": (147, 197, 253, 16),
    },
}


def get_theme(key: str | None = None) -> dict:
    return UI_THEMES.get(key or "charcoal", UI_THEMES["charcoal"])

# Win32 常量（原生穿透、置顶控制与全局热键 Ctrl+Alt+L）
GWL_EXSTYLE = -20
WS_EX_TOPMOST = 0x00000008
WS_EX_TRANSPARENT = 0x00000020
WS_EX_LAYERED = 0x00080000
HWND_TOPMOST = -1
HWND_NOTOPMOST = -2
SWP_NOSIZE = 0x0001
SWP_NOMOVE = 0x0002
SWP_NOZORDER = 0x0004
SWP_NOACTIVATE = 0x0010
SWP_FRAMECHANGED = 0x0020
MONITOR_DEFAULTTONEAREST = 2
WM_HOTKEY = 0x0312
MOD_ALT = 0x0001
MOD_CONTROL = 0x0002
VK_L = 0x4C
HOTKEY_ID_LOCK = 9527


_LOG_LOCK = threading.Lock()
_LOG_WRITE_COUNT = 0
_LOG_TS_RE = re.compile(r"^\[(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})\]")


def _prune_debug_log_unlocked(max_age_hours: float = 24.0, max_lines: int = 1500):
    try:
        if not LOG_FILE.exists():
            return
        lines = LOG_FILE.read_text(encoding="utf-8", errors="replace").splitlines(keepends=True)
        if not lines:
            return
        cutoff = datetime.now() - timedelta(hours=max_age_hours)
        kept: list[str] = []
        keep_current = True
        for line in lines:
            m = _LOG_TS_RE.match(line)
            if m:
                try:
                    dt = datetime.strptime(m.group(1), "%Y-%m-%d %H:%M:%S")
                    keep_current = dt >= cutoff
                except Exception:
                    keep_current = True
            if keep_current:
                kept.append(line)
        if len(kept) > max_lines:
            kept = kept[-max_lines:]
        if len(kept) != len(lines):
            LOG_FILE.write_text("".join(kept), encoding="utf-8")
    except Exception:
        pass


def prune_debug_log(max_age_hours: float = 24.0, max_lines: int = 1500):
    with _LOG_LOCK:
        _prune_debug_log_unlocked(max_age_hours=max_age_hours, max_lines=max_lines)


def write_log(msg: str):
    global _LOG_WRITE_COUNT
    try:
        ts = time.strftime("%Y-%m-%d %H:%M:%S")
        with _LOG_LOCK:
            with LOG_FILE.open("a", encoding="utf-8") as f:
                f.write(f"[{ts}] {msg}\n")
            _LOG_WRITE_COUNT += 1
            if _LOG_WRITE_COUNT >= 200:
                _LOG_WRITE_COUNT = 0
                if LOG_FILE.exists() and LOG_FILE.stat().st_size > 512 * 1024:
                    _prune_debug_log_unlocked()
    except Exception:
        pass


def auto_trim_browser_cache():
    """启动时清理过大缓存目录，绝不触碰任何登录态文件。"""
    targets = (
        (PROFILE_DIR / "Default" / "Code Cache", 20 * 1024 * 1024),
        (PROFILE_DIR / "Default" / "Cache", 25 * 1024 * 1024),
    )
    for cache_dir, limit_bytes in targets:
        try:
            if not cache_dir.is_dir():
                continue
            total = 0
            for root, _dirs, files in os.walk(cache_dir):
                for name in files:
                    try:
                        total += (Path(root) / name).stat().st_size
                    except OSError:
                        pass
            if total > limit_bytes:
                shutil.rmtree(cache_dir, ignore_errors=True)
                write_log(f"启动缓存自护: 已清理 {cache_dir.name} ({total / (1024 * 1024):.1f} MB)")
        except Exception:
            pass


def format_interval_text(sec: int) -> str:
    if sec <= 0:
        return "已关闭"
    if sec < 60:
        return f"每 {sec} 秒"
    if sec % 60 == 0:
        return f"每 {sec // 60} 分钟"
    return f"每 {sec} 秒"


def parse_reset_datetime(reset_str: str) -> datetime | None:
    if not reset_str:
        return None
    s = reset_str.strip()
    now = datetime.now()

    m = re.search(r"(\d{1,2})\s*月\s*(\d{1,2})\s*日\s*(\d{1,2})[:：](\d{2})", s)
    if m:
        month, day, hour, minute = map(int, m.groups())
        try:
            target = datetime(now.year, month, day, hour, minute)
            if target < now - timedelta(hours=12):
                target = datetime(now.year + 1, month, day, hour, minute)
            return target
        except Exception:
            return None

    m2 = re.search(r"(\d{1,2})[:：](\d{2})\s*(AM|PM)?", s, re.IGNORECASE)
    if m2:
        hour, minute = int(m2.group(1)), int(m2.group(2))
        ampm = (m2.group(3) or "").upper()
        if ampm == "PM" and hour < 12:
            hour += 12
        elif ampm == "AM" and hour == 12:
            hour = 0
        try:
            target = now.replace(hour=hour, minute=minute, second=0, microsecond=0)
            if target <= now:
                target += timedelta(days=1)
            return target
        except Exception:
            return None

    return None


def parse_reset_minutes_left(reset_str: str, reset_ts: float | None = None) -> int | None:
    if reset_ts and reset_ts > 1e9:
        diff = int((reset_ts - time.time()) // 60)
        return max(0, diff)
    dt = parse_reset_datetime(reset_str)
    if not dt:
        return None
    diff = int((dt - datetime.now()).total_seconds() // 60)
    return max(0, diff)


def format_countdown_cn(mins: int) -> str:
    if mins <= 1:
        return "不到 1 分钟"
    if mins < 60:
        return f"{mins} 分钟"
    h, m = divmod(mins, 60)
    return f"{h} 小时 {m} 分钟" if m else f"{h} 小时"


def find_browser() -> str | None:
    candidates = [
        Path(os.environ.get("PROGRAMFILES(X86)", "")) / "Microsoft/Edge/Application/msedge.exe",
        Path(os.environ.get("PROGRAMFILES", "")) / "Microsoft/Edge/Application/msedge.exe",
        Path(os.environ.get("PROGRAMFILES", "")) / "Google/Chrome/Application/chrome.exe",
        Path(os.environ.get("PROGRAMFILES(X86)", "")) / "Google/Chrome/Application/chrome.exe",
        Path(os.environ.get("LOCALAPPDATA", "")) / "Google/Chrome/Application/chrome.exe",
    ]
    for p in candidates:
        if p.is_file():
            return str(p)
    return None


def get_free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def kill_process_tree_fast(pid: int):
    try:
        parent = psutil.Process(pid)
        for p in parent.children(recursive=True):
            try:
                p.kill()
            except Exception:
                pass
        parent.kill()
    except Exception:
        pass


def cleanup_orphan_headless_fast():
    target_dir = str(PROFILE_DIR).lower()
    for proc in psutil.process_iter(["pid", "cmdline"]):
        try:
            cmdline = proc.info.get("cmdline") or []
            joined = " ".join(cmdline).lower()
            if target_dir in joined and "--headless" in joined:
                proc.kill()
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
            pass


class _MONITORINFO(ctypes.Structure):
    _fields_ = [
        ("cbSize", ctypes.wintypes.DWORD),
        ("rcMonitor", ctypes.wintypes.RECT),
        ("rcWork", ctypes.wintypes.RECT),
        ("dwFlags", ctypes.wintypes.DWORD),
    ]


_WIN32_USER32 = None


def _user32():
    global _WIN32_USER32
    if _WIN32_USER32 is None:
        u32 = ctypes.WinDLL("user32", use_last_error=True)
        u32.GetWindowLongW.argtypes = [ctypes.wintypes.HWND, ctypes.c_int]
        u32.GetWindowLongW.restype = ctypes.c_long
        u32.SetWindowLongW.argtypes = [ctypes.wintypes.HWND, ctypes.c_int, ctypes.c_long]
        u32.SetWindowLongW.restype = ctypes.c_long
        u32.SetWindowPos.argtypes = [
            ctypes.wintypes.HWND,
            ctypes.wintypes.HWND,
            ctypes.c_int,
            ctypes.c_int,
            ctypes.c_int,
            ctypes.c_int,
            ctypes.wintypes.UINT,
        ]
        u32.SetWindowPos.restype = ctypes.wintypes.BOOL
        u32.GetForegroundWindow.argtypes = []
        u32.GetForegroundWindow.restype = ctypes.wintypes.HWND
        u32.GetWindowRect.argtypes = [ctypes.wintypes.HWND, ctypes.POINTER(ctypes.wintypes.RECT)]
        u32.GetWindowRect.restype = ctypes.wintypes.BOOL
        u32.GetClassNameW.argtypes = [ctypes.wintypes.HWND, ctypes.wintypes.LPWSTR, ctypes.c_int]
        u32.GetClassNameW.restype = ctypes.c_int
        u32.MonitorFromWindow.argtypes = [ctypes.wintypes.HWND, ctypes.wintypes.DWORD]
        u32.MonitorFromWindow.restype = ctypes.wintypes.HANDLE
        u32.GetMonitorInfoW.argtypes = [ctypes.wintypes.HANDLE, ctypes.POINTER(_MONITORINFO)]
        u32.GetMonitorInfoW.restype = ctypes.wintypes.BOOL
        _WIN32_USER32 = u32
    return _WIN32_USER32


def set_win32_topmost(hwnd: int, enable: bool) -> bool:
    try:
        if not hwnd:
            return False
        user32 = _user32()
        insert_after = ctypes.wintypes.HWND(HWND_TOPMOST if enable else HWND_NOTOPMOST)
        ok = user32.SetWindowPos(
            ctypes.wintypes.HWND(hwnd),
            insert_after,
            0, 0, 0, 0,
            SWP_NOMOVE | SWP_NOSIZE | SWP_NOACTIVATE,
        )
        return bool(ok)
    except Exception as e:
        write_log(f"Win32 置顶切换异常: {e}")
        return False


def is_foreground_fullscreen(exclude_hwnds: tuple[int, ...] = ()) -> bool:
    try:
        user32 = _user32()
        fg = user32.GetForegroundWindow()
        if not fg:
            return False
        fg_int = int(fg)
        if fg_int in exclude_hwnds:
            return False
        cls_buf = ctypes.create_unicode_buffer(64)
        user32.GetClassNameW(fg, cls_buf, 64)
        if cls_buf.value in ("Progman", "WorkerW", "Shell_TrayWnd", "Shell_SecondaryTrayWnd"):
            return False
        rect = ctypes.wintypes.RECT()
        if not user32.GetWindowRect(fg, ctypes.byref(rect)):
            return False
        hmon = user32.MonitorFromWindow(fg, MONITOR_DEFAULTTONEAREST)
        if not hmon:
            return False
        mi = _MONITORINFO()
        mi.cbSize = ctypes.sizeof(_MONITORINFO)
        if not user32.GetMonitorInfoW(hmon, ctypes.byref(mi)):
            return False
        mon = mi.rcMonitor
        return (
            rect.left <= mon.left
            and rect.top <= mon.top
            and rect.right >= mon.right
            and rect.bottom >= mon.bottom
        )
    except Exception:
        return False


def set_win32_click_through(hwnd: int, enable: bool):
    try:
        user32 = _user32()
        h = ctypes.wintypes.HWND(hwnd)
        style = user32.GetWindowLongW(h, GWL_EXSTYLE)
        if enable:
            style |= WS_EX_TRANSPARENT | WS_EX_LAYERED
        else:
            style &= ~WS_EX_TRANSPARENT
        user32.SetWindowLongW(h, GWL_EXSTYLE, style)
        user32.SetWindowPos(
            h,
            None,
            0, 0, 0, 0,
            SWP_NOMOVE | SWP_NOSIZE | SWP_NOZORDER | SWP_NOACTIVATE | SWP_FRAMECHANGED,
        )
    except Exception as e:
        write_log(f"Win32 穿透切换异常: {e}")


class GlobalHotkeyFilter(QAbstractNativeEventFilter):
    def __init__(self, on_toggle_lock):
        super().__init__()
        self.on_toggle_lock = on_toggle_lock

    def nativeEventFilter(self, eventType, message):
        try:
            if eventType in (b"windows_generic_MSG", b"windows_dispatcher_MSG"):
                msg = ctypes.wintypes.MSG.from_address(int(message))
                if msg.message == WM_HOTKEY and msg.wParam == HOTKEY_ID_LOCK:
                    self.on_toggle_lock()
                    return True, 0
        except Exception:
            pass
        return False, 0


# ================= 轻量 CDP 客户端 =================
class MiniCDPClient:
    def __init__(self, ws_url: str, timeout: float = 20.0):
        parsed = urllib.parse.urlparse(ws_url)
        host = parsed.hostname or "127.0.0.1"
        port = parsed.port or 80
        path = parsed.path + (f"?{parsed.query}" if parsed.query else "")

        self.sock = socket.create_connection((host, port), timeout=timeout)
        self.sock.settimeout(timeout)
        self._msg_id = 0
        self.events: list[dict] = []

        key = base64.b64encode(os.urandom(16)).decode()
        req = (
            f"GET {path} HTTP/1.1\r\n"
            f"Host: {host}:{port}\r\n"
            f"Upgrade: websocket\r\n"
            f"Connection: Upgrade\r\n"
            f"Sec-WebSocket-Key: {key}\r\n"
            f"Sec-WebSocket-Version: 13\r\n\r\n"
        )
        self.sock.sendall(req.encode("utf-8"))

        resp = b""
        while b"\r\n\r\n" not in resp:
            chunk = self.sock.recv(4096)
            if not chunk:
                raise ConnectionError("WebSocket 握手失败")
            resp += chunk
        if b"101" not in resp.split(b"\r\n", 1)[0]:
            raise ConnectionError("WebSocket 升级被拒绝")

    def _recv_exact(self, n: int) -> bytes:
        buf = bytearray()
        while len(buf) < n:
            chunk = self.sock.recv(n - len(buf))
            if not chunk:
                raise ConnectionError("WebSocket 已断开")
            buf.extend(chunk)
        return bytes(buf)

    def _send_frame(self, payload: bytes, opcode: int = 0x1):
        header = bytearray([0x80 | opcode])
        length = len(payload)
        if length < 126:
            header.append(0x80 | length)
        elif length < 65536:
            header.append(0x80 | 126)
            header.extend(struct.pack("!H", length))
        else:
            header.append(0x80 | 127)
            header.extend(struct.pack("!Q", length))
        mask = os.urandom(4)
        header.extend(mask)
        masked = bytes(b ^ mask[i % 4] for i, b in enumerate(payload))
        self.sock.sendall(bytes(header) + masked)

    def _recv_message(self) -> str:
        fragments = bytearray()
        while True:
            b1, b2 = self._recv_exact(2)
            fin = (b1 >> 7) & 1
            opcode = b1 & 0x0F
            masked = (b2 >> 7) & 1
            length = b2 & 0x7F
            if length == 126:
                length = struct.unpack("!H", self._recv_exact(2))[0]
            elif length == 127:
                length = struct.unpack("!Q", self._recv_exact(8))[0]
            mask = self._recv_exact(4) if masked else None
            payload = self._recv_exact(length)
            if mask:
                payload = bytes(b ^ mask[i % 4] for i, b in enumerate(payload))

            if opcode == 0x9:
                self._send_frame(payload, opcode=0xA)
                continue
            if opcode == 0x8:
                raise ConnectionError("WebSocket 已关闭")
            fragments.extend(payload)
            if fin:
                return fragments.decode("utf-8", errors="replace")

    def call(self, method: str, params: dict | None = None, deadline_sec: float = 20.0) -> dict:
        self._msg_id += 1
        target_id = self._msg_id
        msg = json.dumps({"id": target_id, "method": method, "params": params or {}})
        self._send_frame(msg.encode("utf-8"))
        end_time = time.monotonic() + deadline_sec
        while time.monotonic() < end_time:
            data = json.loads(self._recv_message())
            if data.get("id") == target_id:
                return data
            if "method" in data:
                self.events.append(data)
        raise TimeoutError(f"CDP {method} 超时")

    def close(self):
        try:
            self.sock.close()
        except Exception:
            pass


# ================= 精准 ID 防乱序指纹引擎（适配 pools 结构 + ISO/Unix 时间戳） =================
def _deep_unwrap(obj):
    if isinstance(obj, str):
        s = obj.strip()
        if (s.startswith("[") and s.endswith("]")) or (s.startswith("{") and s.endswith("}")):
            try:
                return _deep_unwrap(json.loads(s))
            except Exception:
                return obj
        return obj
    if isinstance(obj, list):
        return [_deep_unwrap(x) for x in obj]
    if isinstance(obj, dict):
        return {k: _deep_unwrap(v) for k, v in obj.items()}
    return obj


def unwrap_google_response(body: str) -> list:
    if not body:
        return []
    text = body.lstrip()
    if text.startswith(")]}'"):
        text = text.split("\n", 1)[-1]
    parsed = []
    try:
        parsed.append(_deep_unwrap(json.loads(text)))
        return parsed
    except Exception:
        pass
    for line in text.splitlines():
        s = line.strip()
        if s.startswith("[") or s.startswith("{"):
            try:
                parsed.append(_deep_unwrap(json.loads(s)))
            except Exception:
                pass
    return parsed


def _parse_any_ts(val) -> float | None:
    """支持 Unix 秒/毫秒、数字字符串、GraphQL ISO-8601 字符串，以及 Protobuf [秒, 纳秒] / {seconds, nanos}"""
    if isinstance(val, (int, float)) and not isinstance(val, bool):
        v = float(val)
        if 1.6e12 < v < 2.2e12:
            return v / 1000.0
        if 1.6e9 < v < 2.2e9:
            return v
        return None
    if isinstance(val, str):
        s = val.strip()
        if len(s) in (10, 13) and s.isdigit():
            v = float(s)
            return v / 1000.0 if v > 1e11 else v
        if "T" in s and len(s) >= 19:
            try:
                iso = s.replace("Z", "+00:00")
                dt = datetime.fromisoformat(iso)
                return dt.timestamp()
            except Exception:
                return None
        return None
    if isinstance(val, list) and 1 <= len(val) <= 2:
        sec_raw = val[0]
        if isinstance(sec_raw, (int, float)) and not isinstance(sec_raw, bool) and 1.6e9 < float(sec_raw) < 2.2e9:
            sec = float(sec_raw)
            if len(val) == 1 or val[1] is None:
                return sec
            nanos = val[1]
            if isinstance(nanos, int) and not isinstance(nanos, bool) and 0 <= nanos < 1_000_000_000:
                return sec + nanos / 1e9
        return None
    if isinstance(val, dict) and "seconds" in val:
        sec = _parse_any_ts(val.get("seconds"))
        if sec is not None:
            nanos = val.get("nanos")
            if isinstance(nanos, int) and not isinstance(nanos, bool) and 0 <= nanos < 1_000_000_000:
                return sec + nanos / 1e9
            return sec
        return None
    return None


def _walk_ts_nodes(node, path=()):
    """遍历所有可解析为时间戳的节点（兼容叶子值与 [秒, 纳秒] / {seconds, nanos} 容器）"""
    ts = _parse_any_ts(node)
    if ts is not None:
        yield path, ts
        return
    if isinstance(node, list):
        for i, item in enumerate(node):
            yield from _walk_ts_nodes(item, path + (i,))
    elif isinstance(node, dict):
        for k, v in node.items():
            yield from _walk_ts_nodes(v, path + (k,))


def _describe_skeleton(node, depth: int = 0, max_depth: int = 4):
    """生成脱敏结构骨架（仅保留键名/下标与值类型，严禁输出任何具体值）"""
    if depth >= max_depth:
        return type(node).__name__
    if isinstance(node, dict):
        return {str(k): _describe_skeleton(v, depth + 1, max_depth) for k, v in list(node.items())[:20]}
    if isinstance(node, list):
        if len(node) <= 12:
            return [_describe_skeleton(x, depth + 1, max_depth) for x in node]
        return [_describe_skeleton(x, depth + 1, max_depth) for x in node[:10]] + [f"...({len(node)})"]
    return type(node).__name__


def _walk_leaves(node, path=()):
    if isinstance(node, list):
        for i, item in enumerate(node):
            yield from _walk_leaves(item, path + (i,))
    elif isinstance(node, dict):
        for k, v in node.items():
            yield from _walk_leaves(v, path + (k,))
    else:
        yield path, node


def _get_by_path(root, path):
    cur = root
    for step in path:
        if isinstance(cur, list) and isinstance(step, int) and 0 <= step < len(cur):
            cur = cur[step]
        elif isinstance(cur, dict) and step in cur:
            cur = cur[step]
        else:
            return None
    return cur


def _format_reset_ts(ts_sec: float, is_weekly: bool) -> str:
    try:
        dt = datetime.fromtimestamp(ts_sec)
        now = datetime.now()
        if not is_weekly and dt.date() == now.date():
            return dt.strftime("%H:%M")
        return f"{dt.month}月{dt.day}日{dt.strftime('%H:%M')}"
    except Exception:
        return ""


def _match_pct_modes(val: float, target_pct: float) -> list[tuple[float, bool, float]]:
    hits = []
    if 0 <= val <= 100 and abs(val - target_pct) <= 0.6:
        hits.append((1.0, False, abs(val - target_pct)))
    if 0 <= val <= 1.0 and abs(val * 100.0 - target_pct) <= 0.6:
        hits.append((100.0, False, abs(val * 100.0 - target_pct)))
    rem = 100.0 - target_pct
    if 0 <= val <= 100 and abs(val - rem) <= 0.6:
        hits.append((1.0, True, abs(val - rem)))
    if 0 <= val <= 1.0 and abs((1.0 - val) * 100.0 - target_pct) <= 0.6:
        hits.append((100.0, True, abs((1.0 - val) * 100.0 - target_pct)))
    return hits


def _detect_pool_discriminator(item_cur, item_wk, val_rel_path: list) -> tuple[list | None, object, object]:
    """对比两个 pool 对象，自动找出静态判别 ID 字段（兼容 Protobuf 枚举 0 被序列化为 null/缺失）"""
    cur_leaves = {p: v for p, v in _walk_leaves(item_cur)}
    wk_leaves = {p: v for p, v in _walk_leaves(item_wk)}
    val_tuple = tuple(val_rel_path)

    # 收集所有时间戳节点路径，避免把 [sec, nanos] 里的秒或纳秒误认为判别 ID
    ts_prefixes = {p for p, _ in _walk_ts_nodes(item_cur)} | {p for p, _ in _walk_ts_nodes(item_wk)}

    def _is_under_ts(path: tuple) -> bool:
        for tp in ts_prefixes:
            if tp and len(path) >= len(tp) and path[: len(tp)] == tp:
                return True
        return False

    all_paths = set(cur_leaves.keys()) | set(wk_leaves.keys())
    candidates = []
    for p in all_paths:
        if not p or p == val_tuple or _is_under_ts(p):
            continue
        vc = cur_leaves.get(p, None)
        vw = wk_leaves.get(p, None)
        if vc == vw:
            continue
        if _parse_any_ts(vc) is not None or _parse_any_ts(vw) is not None:
            continue

        key_hint = " ".join(str(x).lower() for x in p)
        has_str_kw = any(k in key_hint for k in ("type", "id", "kind", "window", "period", "name", "tier", "scope", "pool"))
        has_int_kw = any(k in key_hint for k in ("type", "id", "kind", "window", "period", "duration", "sec", "hour", "day"))

        priority = None
        if isinstance(vc, str) and isinstance(vw, str) and len(vc) <= 64 and len(vw) <= 64:
            if vc.isdigit() or vw.isdigit():
                priority = 60
            else:
                priority = 1 if has_str_kw else 10
        elif isinstance(vc, int) and isinstance(vw, int) and not isinstance(vc, bool) and not isinstance(vw, bool):
            if abs(vc) > 100000 or abs(vw) > 100000:
                priority = 55
            else:
                priority = 5 if has_int_kw else 25
        elif vc is None or vw is None:
            other = vw if vc is None else vc
            if isinstance(other, str) and 0 < len(other) <= 64:
                if other.isdigit():
                    priority = 70
                else:
                    priority = 3 if has_str_kw else 18
            elif isinstance(other, int) and not isinstance(other, bool):
                if abs(other) > 100000:
                    priority = 65
                else:
                    priority = 8 if has_int_kw else 35
            else:
                continue
        else:
            continue

        candidates.append((priority, len(p), list(p), vc, vw))

    if not candidates:
        return None, None, None
    candidates.sort(key=lambda x: (x[0], x[1]))
    _, _, id_rel_path, cur_id, wk_id = candidates[0]
    return id_rel_path, cur_id, wk_id


def _detect_pool_ts_rel_path(item_cur, item_wk, target_cur_ts: float | None, target_wk_ts: float | None) -> list | None:
    """在 pool 对象内定位重置时间戳的相对路径（兼容 ISO 字符串、Unix 数字与 [秒, 纳秒] 数组）"""
    now = time.time()
    cur_ts_map = {}
    for p, ts in _walk_ts_nodes(item_cur):
        if p and now - 1800 <= ts <= now + 16 * 86400:
            cur_ts_map[p] = ts

    wk_ts_map = {}
    for p, ts in _walk_ts_nodes(item_wk):
        if p and now - 1800 <= ts <= now + 16 * 86400:
            wk_ts_map[p] = ts

    common_paths = [p for p in cur_ts_map if p in wk_ts_map]
    if not common_paths:
        return None

    best = None
    for p in common_paths:
        err = 0.0
        if target_cur_ts is not None:
            err += abs(cur_ts_map[p] - target_cur_ts)
        if target_wk_ts is not None:
            err += abs(wk_ts_map[p] - target_wk_ts)
        key_hint = " ".join(str(x).lower() for x in p)
        bonus = -500.0 if any(k in key_hint for k in ("reset", "refresh", "expire", "end", "next")) else 0.0
        score = err + bonus
        if best is None or score < best[0]:
            best = (score, list(p))
    return best[1] if best else None


def fingerprint_api_response(
    body: str,
    dom_cur: float | None,
    dom_wk: float | None,
    dom_cur_rst: str = "",
    dom_wk_rst: str = "",
) -> tuple[float, dict] | None:
    if dom_cur is None or dom_wk is None:
        return None
    trees = unwrap_google_response(body)
    if not trees:
        return None

    now = time.time()
    target_cur_dt = parse_reset_datetime(dom_cur_rst)
    target_wk_dt = parse_reset_datetime(dom_wk_rst)
    target_cur_ts = target_cur_dt.timestamp() if target_cur_dt else None
    target_wk_ts = target_wk_dt.timestamp() if target_wk_dt else None

    cur_candidates = []
    wk_candidates = []
    ts_candidates = []

    for path, val in _walk_leaves(trees):
        if isinstance(val, (int, float)) and not isinstance(val, bool):
            for sc, inv, err in _match_pct_modes(float(val), float(dom_cur)):
                cur_candidates.append((path, sc, inv, err))
            for sc, inv, err in _match_pct_modes(float(val), float(dom_wk)):
                wk_candidates.append((path, sc, inv, err))

        ts_sec = _parse_any_ts(val)
        if ts_sec is not None and now - 1800 <= ts_sec <= now + 16 * 86400:
            ts_candidates.append((list(path), ts_sec))

    if not cur_candidates or not wk_candidates:
        return None

    best_pair = None
    for cp, cs, cinv, cerr in cur_candidates:
        for wp, ws, winv, werr in wk_candidates:
            if cp == wp:
                continue
            mode_penalty = 0.0 if (cs == ws and cinv == winv) else 6.0
            # 计算真正的前缀公共长度（遇到首个不同位置即停止，防止后缀同名键错位）
            common_prefix = 0
            for a, b in zip(cp, wp):
                if a == b:
                    common_prefix += 1
                else:
                    break
            # 强偏好同构兄弟列表（例如 pools[0].percentageUsed 与 pools[1].percentageUsed）
            is_sibling = (
                len(cp) == len(wp)
                and common_prefix < len(cp)
                and isinstance(cp[common_prefix], int)
                and isinstance(wp[common_prefix], int)
                and cp[common_prefix + 1 :] == wp[common_prefix + 1 :]
            )
            sibling_bonus = -5.0 if is_sibling else 0.0
            named_keys = sum(1 for x in cp if isinstance(x, str))
            named_bonus = -(3.0 + min(named_keys, 6) * 0.5) if named_keys > 0 else 0.0
            key_bonus = -4.0 if any(
                k in str(x).lower()
                for x in cp
                for k in ("usage", "percent", "pool", "quota", "limit")
            ) else 0.0
            score = cerr + werr + mode_penalty - common_prefix * 0.25 + sibling_bonus + named_bonus + key_bonus
            if best_pair is None or score < best_pair[0]:
                best_pair = (score, list(cp), cs, cinv, list(wp), ws, winv, is_sibling, common_prefix)

    if not best_pair:
        return None

    score, cur_path, cur_scale, cur_inv, wk_path, wk_scale, wk_inv, is_sibling, diff_pos = best_pair

    # 构造 v3 精准 ID 防乱序指纹
    if is_sibling:
        list_path = cur_path[:diff_pos]
        cur_idx = cur_path[diff_pos]
        wk_idx = wk_path[diff_pos]
        val_rel_path = cur_path[diff_pos + 1 :]

        pool_list = _get_by_path(trees, list_path)
        if isinstance(pool_list, list) and cur_idx < len(pool_list) and wk_idx < len(pool_list):
            item_cur = pool_list[cur_idx]
            item_wk = pool_list[wk_idx]
            id_rel_path, cur_id, wk_id = _detect_pool_discriminator(item_cur, item_wk, val_rel_path)
            ts_rel_path = _detect_pool_ts_rel_path(item_cur, item_wk, target_cur_ts, target_wk_ts)

            write_log(
                f"Pool 结构识别成功: list={list_path}, id_field={id_rel_path} "
                f"(cur={cur_id!r}, wk={wk_id!r}), ts_field={ts_rel_path}"
            )
            if id_rel_path is None or ts_rel_path is None:
                write_log(
                    f"Pool 诊断骨架(脱敏): cur={json.dumps(_describe_skeleton(item_cur), ensure_ascii=False)} | "
                    f"wk={json.dumps(_describe_skeleton(item_wk), ensure_ascii=False)}"
                )
            fp = {
                "version": 3,
                "list_path": list_path,
                "val_rel_path": val_rel_path,
                "scale": cur_scale,
                "inv": cur_inv,
                "id_rel_path": id_rel_path,
                "cur_id": cur_id,
                "wk_id": wk_id,
                "ts_rel_path": ts_rel_path,
                "cur_idx": cur_idx,
                "wk_idx": wk_idx,
            }
            lock_bonus = (4.0 if id_rel_path else 0.0) + (2.0 if ts_rel_path else 0.0)
            return score - lock_bonus, fp

    # 非列表结构的传统兜底
    if not ts_candidates and dom_cur <= 5 and dom_wk <= 5:
        return None
    fp = {
        "version": 1,
        "cur_path": cur_path,
        "cur_scale": cur_scale,
        "cur_inv": cur_inv,
        "wk_path": wk_path,
        "wk_scale": wk_scale,
        "wk_inv": wk_inv,
    }
    return score, fp


def _calc_pct(raw_val, scale: float, inv: bool) -> float | int | None:
    if not isinstance(raw_val, (int, float)) or isinstance(raw_val, bool):
        return None
    pct = float(raw_val) * float(scale)
    if inv:
        pct = 100.0 - pct
    pct = round(pct, 1)
    if not (0 <= pct <= 100):
        return None
    return int(pct) if float(pct).is_integer() else pct


def extract_with_fingerprint(body: str, fp: dict) -> dict | None:
    trees = unwrap_google_response(body)
    if not trees:
        return None

    # v2/v3：按精准 ID 从 pools 列表动态认领，彻底免疫后端顺序洗牌（兼容 None/缺失枚举值）
    if fp.get("version") in (2, 3) and fp.get("list_path") is not None:
        pool_list = _get_by_path(trees, fp["list_path"])
        if not isinstance(pool_list, list) or len(pool_list) < 2:
            return None

        item_cur = None
        item_wk = None
        id_rel = fp.get("id_rel_path")

        if id_rel:
            for item in pool_list:
                if _calc_pct(_get_by_path(item, fp["val_rel_path"]), fp["scale"], fp.get("inv", False)) is None:
                    continue
                iv = _get_by_path(item, id_rel)
                if iv == fp.get("cur_id") and item_cur is None:
                    item_cur = item
                elif iv == fp.get("wk_id") and item_wk is None:
                    item_wk = item
        else:
            ci, wi = fp.get("cur_idx", 0), fp.get("wk_idx", 1)
            if ci < len(pool_list) and wi < len(pool_list):
                item_cur, item_wk = pool_list[ci], pool_list[wi]

        if item_cur is None or item_wk is None:
            return None

        c_pct = _calc_pct(_get_by_path(item_cur, fp["val_rel_path"]), fp["scale"], fp.get("inv", False))
        w_pct = _calc_pct(_get_by_path(item_wk, fp["val_rel_path"]), fp["scale"], fp.get("inv", False))
        if c_pct is None or w_pct is None:
            return None

        c_rst, w_rst = "", ""
        c_ts, w_ts = None, None
        ts_rel = fp.get("ts_rel_path")
        if ts_rel:
            c_ts = _parse_any_ts(_get_by_path(item_cur, ts_rel))
            w_ts = _parse_any_ts(_get_by_path(item_wk, ts_rel))
            if c_ts:
                c_rst = _format_reset_ts(c_ts, is_weekly=False)
            if w_ts:
                w_rst = _format_reset_ts(w_ts, is_weekly=True)

        c_rem = item_cur.get("remainingCredits") if isinstance(item_cur, dict) else None
        w_rem = item_wk.get("remainingCredits") if isinstance(item_wk, dict) else None

        return {
            "ok": True,
            "currentPct": c_pct,
            "currentReset": c_rst,
            "currentResetTs": c_ts,
            "currentRemaining": str(c_rem) if c_rem is not None else "",
            "weeklyPct": w_pct,
            "weeklyReset": w_rst,
            "weeklyResetTs": w_ts,
            "weeklyRemaining": str(w_rem) if w_rem is not None else "",
        }

    # v1 兼容兜底
    c_pct = _calc_pct(_get_by_path(trees, fp["cur_path"]), fp["cur_scale"], fp.get("cur_inv", False))
    w_pct = _calc_pct(_get_by_path(trees, fp["wk_path"]), fp["wk_scale"], fp.get("wk_inv", False))
    if c_pct is None or w_pct is None:
        return None
    return {
        "ok": True,
        "currentPct": c_pct,
        "currentReset": "",
        "currentResetTs": None,
        "weeklyPct": w_pct,
        "weeklyReset": "",
        "weeklyResetTs": None,
    }


# ================= 反重力 (Antigravity) & AI Studio 解析引擎 =================
_DEPTH_ORDER = {"low": 1, "medium": 2, "med": 2, "high": 3, "xhigh": 4, "neon": 1, "carbon": 2, "argon": 3}


def _fmt_num_compact(val_str) -> str:
    try:
        v = int(float(val_str))
    except Exception:
        return str(val_str)
    if v < 0:
        return "无限制"
    if v >= 1_000_000:
        s = f"{v / 1_000_000:.1f}".rstrip("0").rstrip(".")
        return f"{s}M"
    if v >= 1_000:
        s = f"{v / 1_000:.1f}".rstrip("0").rstrip(".")
        return f"{s}K"
    return f"{v:,}"


def _fmt_credits(val_str: str) -> str:
    if not val_str:
        return ""
    try:
        return f"{int(float(val_str)):,}"
    except Exception:
        return str(val_str)


def parse_agy_profile(body: str) -> str:
    if not body:
        return ""
    try:
        data = json.loads(body)
        if isinstance(data, list) and len(data) >= 2 and isinstance(data[1], list) and len(data[1]) >= 2:
            if isinstance(data[1][1], str) and data[1][1].strip():
                return data[1][1].strip()
    except Exception:
        pass
    return ""


def parse_agy_quota_summary(body: str) -> dict | None:
    if not body:
        return None
    try:
        data = json.loads(body)
    except Exception:
        return None

    pools: dict[str, dict] = {}

    def _walk(node):
        if isinstance(node, list):
            if (
                len(node) >= 4
                and isinstance(node[0], str)
                and node[0] in ("gemini-5h", "gemini-weekly", "3p-5h", "3p-weekly")
                and isinstance(node[3], (int, float))
                and not isinstance(node[3], bool)
            ):
                pid = node[0]
                rem_frac = max(0.0, min(1.0, float(node[3])))
                rem_pct = round(rem_frac * 100.0, 1)
                used_pct = round((1.0 - rem_frac) * 100.0, 1)
                rem_pct = int(rem_pct) if float(rem_pct).is_integer() else rem_pct
                used_pct = int(used_pct) if float(used_pct).is_integer() else used_pct
                ts = None
                if len(node) >= 6 and node[5] is not None:
                    raw_ts = node[5]
                    if isinstance(raw_ts, list) and raw_ts:
                        ts = _parse_any_ts(raw_ts[0])
                    else:
                        ts = _parse_any_ts(raw_ts)
                is_wk = pid.endswith("weekly")
                pools[pid] = {
                    "usedPct": used_pct,
                    "remPct": rem_pct,
                    "resetTs": ts,
                    "reset": _format_reset_ts(ts, is_weekly=is_wk) if ts else "",
                }
                return
            for x in node:
                _walk(x)

    _walk(data)
    if not pools:
        return None

    g5 = pools.get("gemini-5h") or {}
    gw = pools.get("gemini-weekly") or {}
    c5 = pools.get("3p-5h") or {}
    cw = pools.get("3p-weekly") or {}
    return {
        "ok": True,
        "gemCurPct": g5.get("usedPct"),
        "gemCurRemPct": g5.get("remPct"),
        "gemCurReset": g5.get("reset", ""),
        "gemCurResetTs": g5.get("resetTs"),
        "gemWkPct": gw.get("usedPct"),
        "gemWkRemPct": gw.get("remPct"),
        "gemWkReset": gw.get("reset", ""),
        "gemWkResetTs": gw.get("resetTs"),
        "cgCurPct": c5.get("usedPct"),
        "cgCurRemPct": c5.get("remPct"),
        "cgCurReset": c5.get("reset", ""),
        "cgCurResetTs": c5.get("resetTs"),
        "cgWkPct": cw.get("usedPct"),
        "cgWkRemPct": cw.get("remPct"),
        "cgWkReset": cw.get("reset", ""),
        "cgWkResetTs": cw.get("resetTs"),
    }


def parse_agy_available_models(body: str) -> tuple[list[dict], list[dict]]:
    """完整归并 ListAvailableModels 中的所有模型及其思考深度挡位，按 Gemini/Orchestrator 与 Claude/GPT 分组"""
    if not body:
        return [], []
    try:
        data = json.loads(body)
        arr = data[0] if isinstance(data, list) and data and isinstance(data[0], list) else []
    except Exception:
        return [], []

    gem_map: dict[str, list[str]] = {}
    cg_map: dict[str, list[str]] = {}
    gem_order: list[str] = []
    cg_order: list[str] = []

    for item in arr:
        if not isinstance(item, list) or len(item) < 2 or not isinstance(item[1], str):
            continue
        full_name = item[1].strip()
        if not full_name:
            continue
        m = re.match(r"^(.+?)\s*\(([^()]+)\)$", full_name)
        if m:
            base, depth = m.group(1).strip(), m.group(2).strip()
        else:
            base, depth = full_name, ""

        low_base = base.lower()
        is_gem = any(k in low_base for k in ("gemini", "orchestrator"))
        target_map = gem_map if is_gem else cg_map
        target_order = gem_order if is_gem else cg_order
        if base not in target_map:
            target_map[base] = []
            target_order.append(base)
        if depth and depth not in target_map[base]:
            target_map[base].append(depth)

    def _finalize(order: list[str], mp: dict[str, list[str]]) -> list[dict]:
        out = []
        for base in order:
            depths = sorted(mp[base], key=lambda d: (_DEPTH_ORDER.get(d.lower(), 50), d))
            out.append({"name": base, "depths": depths})
        return out

    return _finalize(gem_order, gem_map), _finalize(cg_order, cg_map)


def _studio_model_rank(name: str) -> tuple:
    """按版本号与主力程度自动排序（最新主力模型排前面，纯 TTS/Embedding/Transcribe 排后）"""
    low = name.lower()
    is_aux = any(k in low for k in ("tts", "embedding", "transcribe", "translate", "audio", "robotics", "lyria", "clip"))
    is_flagship = any(k in low for k in ("gemini 4", "antigravity", "deep research", "gemma 4", "nano banana pro", "genie 4"))
    ver_m = re.search(r"(\d+(?:\.\d+)?)", low)
    ver = float(ver_m.group(1)) if ver_m else 0.0
    is_pro = any(k in low for k in ("neon", "carbon", "argon", "hydrogen", "pro", "live"))
    return (1 if is_aux else 0, 0 if is_flagship else 1, -ver, 0 if is_pro else 1, low)


def parse_studio_rate_limits(rate_body: str, tier_body: str = "", dom_peaks: list[dict] | None = None) -> dict | None:
    if not rate_body:
        return None
    try:
        rows = json.loads(rate_body)[0]
    except Exception:
        return None

    tier_num = 1
    if tier_body:
        try:
            t_raw = json.loads(tier_body)
            if isinstance(t_raw, list) and t_raw and isinstance(t_raw[0], int):
                tier_num = t_raw[0]
        except Exception:
            pass
    tier_code = {1: 20, 2: 30, 3: 40, 4: 50}.get(tier_num, 20)
    tier_label = {1: "免费层级", 2: "付费 Tier 1", 3: "付费 Tier 2", 4: "付费 Tier 3"}.get(tier_num, f"层级 {tier_num}")

    by_model: dict[str, dict[str, str]] = {}
    for row in rows:
        if not isinstance(row, list) or len(row) < 5:
            continue
        if row[1] != tier_code:
            continue
        name = row[7] if len(row) > 7 and isinstance(row[7], str) and row[7].strip() else str(row[0])
        if name.lower() in ("default", "gemini 2", "gemini 2.5", "gemini 3 and newer"):
            continue
        metric = {(1, 1): "RPM", (2, 1): "TPM", (1, 2): "RPD"}.get((row[2], row[3]))
        if not metric:
            continue
        val = row[4][0] if isinstance(row[4], list) and row[4] else None
        if val is not None:
            by_model.setdefault(name, {})[metric] = str(val)

    avail_all = []
    locked_all = []
    for name, metrics in by_model.items():
        vals = [int(v) for v in metrics.values() if str(v).lstrip("-").isdigit()]
        if any(v != 0 for v in vals):
            if "RPD" in metrics and str(metrics["RPD"]) != "-1":
                lim_txt = f"RPD {_fmt_num_compact(metrics['RPD'])}"
            elif "TPM" in metrics and str(metrics["TPM"]) != "-1":
                lim_txt = f"TPM {_fmt_num_compact(metrics['TPM'])}"
            elif "RPM" in metrics:
                lim_txt = f"RPM {_fmt_num_compact(metrics['RPM'])}"
            else:
                lim_txt = "可用"
            avail_all.append({"name": name, "limit": lim_txt, "metrics": metrics})
        else:
            locked_all.append({"name": name, "limit": "需付费层"})

    avail_all.sort(key=lambda x: _studio_model_rank(x["name"]))
    locked_all.sort(key=lambda x: _studio_model_rank(x["name"]))

    top_usage: list[dict] = []
    for raw_pk in (dom_peaks or []):
        if not isinstance(raw_pk, dict):
            continue
        item = dict(raw_pk)
        pm = item.get("primaryMetric")
        if not pm:
            q_up = str(item.get("qty") or "").upper()
            if q_up.startswith("TPM"):
                pm = "TPM"
            elif q_up.startswith("RPM"):
                pm = "RPM"
            else:
                pm = "RPD"
            item["primaryMetric"] = pm
        if "pct" not in item:
            if item.get("rpdPct") is not None:
                item["pct"] = item["rpdPct"]
            else:
                item["pct"] = max(float(item.get("tpmPct") or 0), float(item.get("rpmPct") or 0))
        item["pct"] = round(float(item.get("pct") or 0), 1)
        top_usage.append(item)

    top_usage.sort(key=lambda x: (0 if x.get("primaryMetric") == "RPD" else 1, -float(x.get("pct") or 0)))
    top_usage = top_usage[:6]

    peak_metric = "RPD"
    peak_pct: int | float = 0
    if top_usage:
        peak_metric = top_usage[0].get("primaryMetric") or "RPD"
        raw_pct = float(top_usage[0].get("pct") or 0)
        peak_pct = int(raw_pct) if raw_pct.is_integer() else round(raw_pct, 1)

    return {
        "ok": True,
        "tier": tier_label,
        "peakPct": peak_pct,
        "peakMetric": peak_metric,
        "topUsage": top_usage,
        "availModels": [{"name": x["name"], "limit": x["limit"]} for x in avail_all[:6]],
        "lockedModels": locked_all[:5],
        "availCount": len(avail_all),
        "lockedCount": len(locked_all),
    }


# ================= 页面抓取脚本 =================
READY_CHECK_JS = r"""
(() => ({
  ready: document.readyState,
  url: location.href,
  stale: Boolean(window.__gqc_stale),
  len: document.body ? (document.body.innerText || '').trim().length : 0
}))()
"""

SCRAPE_JS = r"""
(async () => {
  const sleep = (ms) => new Promise(r => setTimeout(r, ms));
  const SEL = 'button, a, [role="menuitem"], [role="button"], [role="tab"], [mat-menu-item], mat-list-item';

  const getLabel = (el) => {
    return (el.innerText || el.getAttribute('aria-label') || el.getAttribute('mattooltip') || '').replace(/\s+/g, ' ').trim();
  };

  const findBtn = (patterns) => {
    const nodes = document.querySelectorAll(SEL);
    for (const el of nodes) {
      const txt = getLabel(el);
      if (txt && patterns.some(p => p.test(txt))) return el;
    }
    return null;
  };

  const parseQuota = () => {
    const text = document.body ? document.body.innerText : '';
    const hasCn = text.includes('当前用量') && text.includes('每周限额');
    const hasEn = /Current usage/i.test(text) && /Weekly limit/i.test(text);
    if (!hasCn && !hasEn) return null;

    const curIdx = text.search(hasCn ? /当前用量/ : /Current usage/i);
    const wkIdx = text.search(hasCn ? /每周限额/ : /Weekly limit/i);
    const curBlock = text.slice(curIdx, wkIdx > curIdx ? wkIdx : curIdx + 180);
    const wkBlock = text.slice(wkIdx, wkIdx + 180);

    const pctRe = /(\d+(?:\.\d+)?)\s*%/;
    const resetRe = /(?:重置时间[：:]\s*|Resets?\s*(?:at|on)?[：:\s]*)([^\n]+)/i;
    const cPct = curBlock.match(pctRe);
    const wPct = wkBlock.match(pctRe);
    if (!cPct && !wPct) return null;

    return {
      ok: true,
      currentPct: cPct ? Number(cPct[1]) : null,
      currentReset: (curBlock.match(resetRe) || [])[1]?.trim() || '',
      weeklyPct: wPct ? Number(wPct[1]) : null,
      weeklyReset: (wkBlock.match(resetRe) || [])[1]?.trim() || ''
    };
  };

  const ICON_SEL = 'mat-icon, .material-icons, .material-symbols-outlined, .material-symbols-rounded, .material-symbols-sharp, [fonticon], [data-mat-icon-name], svg, img';
  const cleanText = (el) => {
    const c = el.cloneNode(true);
    c.querySelectorAll(ICON_SEL).forEach(ic => ic.remove());
    return (c.innerText || c.textContent || '').replace(/\s+/g, ' ').trim();
  };

  const findModeBtns = () => {
    const btns = [...document.querySelectorAll('button, [role="button"], [role="tab"]')];
    const chatBtn = btns.find(b => /^(对话|Chat)$/i.test(getLabel(b))) || null;
    const taskBtn = btns.find(b => /^(任务|Task)$/i.test(getLabel(b))) || null;
    return { chatBtn, taskBtn };
  };

  const findPicker = () => {
    const btns = [...document.querySelectorAll('button, [role="button"], [role="tab"]')];
    return btns.find(b => /^(自动|Auto|[\d.]+\s*(?:Hydrogen|Neon|Carbon|Argon)|Neon|Hydrogen|Carbon|快速|思考|Pro|Flash)$/i.test(cleanText(b))) || null;
  };

  const scanPickerMenu = async (pickerBtn) => {
    try {
      const ITEM_SEL = 'button, [role="menuitem"], [role="menuitemradio"], [role="option"], mat-option, li, [mat-menu-item], a, [aria-disabled="true"], div[class*="option"], div[class*="model"], div[class*="menu-item"]';
      const SUB_OPT_SEL = 'button, [role="menuitem"], [role="menuitemradio"], [role="option"], mat-option, [aria-disabled="true"]';
      const MODEL_LINE_RE = /^(自动|Auto|[\d.]+\s*(?:Hydrogen|Neon|Carbon|Argon|Pro|Flash|Ultra)|Gemini\b|Deep\s*Research|Orchestrator)/i;
      const DESC_RE = /根据需求调整回答|日常帮助|更深入的分析|代码和复杂工作|快速、高效|深度适中|超级详尽/g;
      const BADGE_LINE_RE = /^(升级|Upgrade|Ultra|New|新|Beta)$/i;
      const TRAILING_BADGE_RE = /\s+(?:升级|Upgrade|Ultra|New|新|Beta)$/i;

      const findTopPane = () => {
        const panes = [...document.querySelectorAll('.cdk-overlay-pane')];
        for (let i = panes.length - 1; i >= 0; i--) {
          const p = panes[i];
          const r = p.getBoundingClientRect();
          if (r.width <= 40 || r.height <= 40) continue;
          const st = getComputedStyle(p);
          if (st.display === 'none' || st.visibility === 'hidden' || parseFloat(st.opacity || '1') <= 0) continue;
          const items = p.querySelectorAll(ITEM_SEL);
          if (items.length > 0) return { pane: p, count: items.length };
        }
        return null;
      };

      const extractModelName = (el) => {
        const clone = el.cloneNode(true);
        clone.querySelectorAll(ICON_SEL).forEach(ic => ic.remove());
        clone.querySelectorAll('br').forEach(br => br.replaceWith('\n'));
        clone.querySelectorAll('div, p, li, h1, h2, h3, h4, h5, h6').forEach(blk => {
          if (blk !== clone && blk.parentNode) blk.append('\n');
        });
        const raw = clone.innerText || clone.textContent || '';
        const lines = raw
          .split(/\r?\n/)
          .map(s => s.replace(/\s+/g, ' ').trim())
          .filter(Boolean);

        const matched = lines.find(l => MODEL_LINE_RE.test(l));
        if (matched) {
          let name = matched.replace(DESC_RE, '').replace(TRAILING_BADGE_RE, '').trim();
          if (name && name.length <= 40) return name;
        }

        const candLines = raw
          .replace(DESC_RE, '')
          .split(/\r?\n/)
          .map(s => s.replace(/\s+/g, ' ').trim())
          .filter(s => s && !BADGE_LINE_RE.test(s) && !/^(思考等级|Thinking\s*level)$/i.test(s));
        let fallback = (candLines[0] || '').replace(TRAILING_BADGE_RE, '').trim();
        if (!fallback || fallback.length > 40) return '';
        return fallback;
      };

      pickerBtn.click();
      let pane = null;
      let lastCnt = -1;
      for (let k = 0; k < 10; k++) {
        await sleep(150);
        const hit = findTopPane();
        if (hit) {
          pane = hit.pane;
          if (hit.count === lastCnt) break;
          lastCnt = hit.count;
        }
      }

      const openList = [];
      const lockedList = [];
      const depths = [];
      const debugItems = [];

      if (pane) {
        await sleep(200);
        const latest = findTopPane();
        if (latest) pane = latest.pane;
        const nodes = [...pane.querySelectorAll(ITEM_SEL)];
        const modelMap = new Map();
        for (const n of nodes) {
          if (n.tagName !== 'BUTTON' && n.querySelectorAll(SUB_OPT_SEL).length > 1) {
            continue;
          }
          const t = (n.innerText || '').replace(/\s+/g, ' ').trim();
          if (!t || /^(思考等级|Thinking\s*level|快速、高效|深度适中|超级详尽)$/i.test(t)) continue;
          const mDepth = t.match(/^(低|中|高|Low|Medium|High)(?:\s|$)/i);
          if (mDepth) {
            if (!depths.includes(mDepth[1])) depths.push(mDepth[1]);
            continue;
          }
          const ariaLabel = n.getAttribute('aria-label') || '';
          const hasLockIcon = [...n.querySelectorAll('mat-icon, [fonticon], [data-mat-icon-name], svg, img')].some(el => {
            const cls = typeof el.className === 'string' ? el.className : (el.className?.baseVal || '');
            const sig = [
              el.innerText || '',
              el.getAttribute('fonticon') || '',
              el.getAttribute('data-mat-icon-name') || '',
              el.getAttribute('aria-label') || '',
              cls,
            ].join(' ');
            return /lock|upgrade|workspace_premium|diamond/i.test(sig);
          });
          const opacityStr = getComputedStyle(n).opacity || '1';
          const isLocked = Boolean(n.disabled)
            || n.getAttribute('aria-disabled') === 'true'
            || Boolean(n.closest('[aria-disabled="true"], [disabled]'))
            || /disabled|locked|upgrade|ultra/i.test(typeof n.className === 'string' ? n.className : '')
            || /升级|Upgrade|Ultra|仅限/i.test(t)
            || /锁|lock|升级|Upgrade|Ultra/i.test(ariaLabel)
            || hasLockIcon
            || parseFloat(opacityStr) < 0.78;
          const cleanName = extractModelName(n);
          if (!cleanName || cleanName.length > 40) continue;
          const diag = {
            tag: n.tagName.toLowerCase(),
            disabled: Boolean(n.disabled),
            ariaDisabled: n.getAttribute('aria-disabled') || '',
            opacity: opacityStr,
            hasIcon: hasLockIcon,
            name: cleanName,
          };
          if (modelMap.has(cleanName)) {
            const prev = modelMap.get(cleanName);
            prev.locked = prev.locked || isLocked;
            if (isLocked) prev.diag = diag;
          } else {
            modelMap.set(cleanName, { name: cleanName, locked: isLocked, diag });
          }
        }
        for (const entry of modelMap.values()) {
          if (entry.locked) lockedList.push(entry.name);
          else openList.push(entry.name);
          debugItems.push(entry.diag);
        }
      }
      document.dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape', bubbles: true }));
      await sleep(180);
      return { open: openList, locked: lockedList, depths, debugItems };
    } catch (e) {
      return { open: [], locked: [], depths: [], debugItems: [] };
    }
  };

  let modelInfo = null;
  try {
    const { chatBtn, taskBtn } = findModeBtns();
    const chatPicker = findPicker();
    if (chatPicker) {
      const chatRes = await scanPickerMenu(chatPicker);
      let taskModels = [];
      let taskLocked = [];
      let taskDepths = [];
      if (taskBtn) {
        try {
          taskBtn.click();
          await sleep(450);
          const taskPicker = findPicker();
          if (taskPicker) {
            const taskRes = await scanPickerMenu(taskPicker);
            taskModels = taskRes.open;
            taskLocked = taskRes.locked;
            taskDepths = taskRes.depths;
          }
        } catch (e) {}
        if (chatBtn) {
          try {
            chatBtn.click();
            await sleep(250);
          } catch (e) {}
        }
      }
      const mergedLocked = [...new Set([...chatRes.locked, ...taskLocked])];
      modelInfo = {
        chat: chatRes.open,
        task: taskModels,
        taskDepths,
        locked: mergedLocked,
        depths: chatRes.depths.length ? chatRes.depths : ['低', '中', '高'],
        hasTask: Boolean(taskBtn),
        debugItems: chatRes.debugItems,
      };
    }
  } catch (e) {}

  for (let i = 0; i < 15; i++) {
    if (location.hostname.includes('accounts.google.com')) {
      return { ok: false, error: '未登录，请右键 → 偏好设置登录账号' };
    }
    const direct = parseQuota();
    if (direct) {
      if (modelInfo) direct.geminiModels = modelInfo;
      return direct;
    }

    const settingsBtn = findBtn([/设置和帮助/, /^设置$/, /Settings\s*(&|and)\s*help/i, /^Settings$/i]);
    if (settingsBtn) break;

    if (i === 3 || i === 8) {
      const menuBtn = findBtn([/主菜单/, /展开/, /菜单/, /Main menu/i, /Open menu/i]);
      if (menuBtn) menuBtn.click();
    }
    await sleep(140);
  }

  let usageItem = findBtn([/^用量限额$/, /^Usage limits?$/i]);
  if (!usageItem) {
    const settingsBtn = findBtn([/设置和帮助/, /^设置$/, /Settings\s*(&|and)\s*help/i, /^Settings$/i]);
    if (!settingsBtn) {
      return { ok: false, error: '未找到设置菜单（请确认已登录）' };
    }
    settingsBtn.click();
    for (let i = 0; i < 12; i++) {
      await sleep(110);
      usageItem = findBtn([/用量限额/, /Usage limits?/i]);
      if (usageItem) break;
    }
  }

  if (!usageItem) {
    return { ok: false, error: '未找到「用量限额」入口' };
  }

  usageItem.click();
  for (let i = 0; i < 35; i++) {
    await sleep(110);
    const res = parseQuota();
    if (res) {
      if (modelInfo) res.geminiModels = modelInfo;
      return res;
    }
  }
  return { ok: false, error: '打开了用量页但未读取到数值' };
})()
"""

AGY_NAV_MODELS_JS = r"""
(async () => {
  const sleep = (ms) => new Promise(r => setTimeout(r, ms));
  const clickBtn = (re, allowDiv) => {
    const sel1 = 'button, a, [role="tab"], [role="menuitem"], [role="button"]';
    const els1 = [...document.querySelectorAll(sel1)];
    const hit1 = els1.find(e => re.test((e.innerText || '').trim()) && (e.innerText || '').trim().length < 24);
    if (hit1) { hit1.click(); return 'btn:' + hit1.tagName; }
    if (allowDiv) {
      const els2 = [...document.querySelectorAll('div, span')];
      const hit2 = els2.find(e => re.test((e.innerText || '').trim()) && e.children.length === 0);
      if (hit2) { hit2.click(); return 'el:' + hit2.tagName; }
    }
    return '';
  };
  let sHit = '';
  for (let i = 0; i < 24; i++) {
    sHit = clickBtn(/^Settings$/i, true);
    if (sHit) break;
    await sleep(300);
  }
  await sleep(900);
  let mHit = '';
  for (let i = 0; i < 20; i++) {
    mHit = clickBtn(/^Models$/i, false);
    if (mHit) break;
    await sleep(300);
  }
  await sleep(1600);
  return { ok: Boolean(mHit), sHit, mHit };
})()
"""

STUDIO_SCRAPE_PEAKS_JS = r"""
(() => {
  try {
    const ICON_SEL = 'mat-icon, .material-icons, .material-symbols-outlined, .material-symbols-rounded, .material-symbols-sharp, [fonticon], [data-mat-icon-name], svg';
    const cleanCellText = (el) => {
      if (!el) return '';
      const clone = el.cloneNode(true);
      clone.querySelectorAll(ICON_SEL).forEach(ic => ic.remove());
      return (clone.innerText || clone.textContent || '').replace(/\s+/g, ' ').trim();
    };
    const isInvalidModel = (s) => !s || /^(warning|check|check_circle|error|info|模型|Model)$/i.test(s);
    const rows = [...document.querySelectorAll('table tr, [role="row"]')];
    let modelIdx = -1, rpmIdx = -1, tpmIdx = -1, rpdIdx = -1;
    for (const r of rows) {
      const hdrs = [...r.querySelectorAll('th, [role="columnheader"]')];
      if (!hdrs.length) continue;
      hdrs.forEach((h, idx) => {
        const ht = cleanCellText(h);
        if (modelIdx < 0 && /模型|Model/i.test(ht)) modelIdx = idx;
        else if (rpmIdx < 0 && /\bRPM\b/i.test(ht)) rpmIdx = idx;
        else if (tpmIdx < 0 && /\bTPM\b/i.test(ht)) tpmIdx = idx;
        else if (rpdIdx < 0 && /\bRPD\b/i.test(ht)) rpdIdx = idx;
      });
      if (rpmIdx >= 0 || tpmIdx >= 0 || rpdIdx >= 0) break;
    }

    const peaks = [];
    let ready = false;
    const parseFrac = (s) => {
      const m = (s || '').match(/([\d.,]+)\s*([KMB]?)\s*\/\s*([\d.,]+)\s*([KMB]?)/i);
      if (!m) return null;
      const mul = (u) => ({'':1,'K':1e3,'M':1e6,'B':1e9}[(u||'').toUpperCase()] || 1);
      const cur = parseFloat(m[1].replace(/,/g, '')) * mul(m[2]);
      const lim = parseFloat(m[3].replace(/,/g, '')) * mul(m[4]);
      if (!lim || lim <= 0) return null;
      const raw = `${m[1]}${(m[2] || '').toUpperCase()}/${m[3]}${(m[4] || '').toUpperCase()}`;
      return { cur, lim, pct: Math.min(100, Math.round((cur / lim) * 1000) / 10), raw };
    };
    const hasHeaderCols = rpmIdx >= 0 || tpmIdx >= 0 || rpdIdx >= 0;
    for (const r of rows) {
      const cellEls = [...r.querySelectorAll('td, [role="cell"]')];
      if (cellEls.length < 4) continue;
      const cells = cellEls.map(c => cleanCellText(c));
      let model = '';
      if (modelIdx >= 0 && modelIdx < cells.length) {
        model = cells[modelIdx];
      } else {
        model = cells.find(c => !isInvalidModel(c) && !/\d\s*\/\s*[\d.]/.test(c) && !/^[-–—\s\d.,%KMB]+$/i.test(c)) || '';
      }
      if (isInvalidModel(model)) continue;

      let rpm = null, tpm = null, rpd = null;
      if (hasHeaderCols) {
        rpm = (rpmIdx >= 0 && rpmIdx < cells.length) ? parseFrac(cells[rpmIdx]) : null;
        tpm = (tpmIdx >= 0 && tpmIdx < cells.length) ? parseFrac(cells[tpmIdx]) : null;
        rpd = (rpdIdx >= 0 && rpdIdx < cells.length) ? parseFrac(cells[rpdIdx]) : null;
        const idxList = [rpmIdx, tpmIdx, rpdIdx].filter(i => i >= 0 && i < cells.length);
        if (rpm || tpm || rpd || idxList.some(i => /\d\s*\/\s*[\d.]/.test(cells[i]))) {
          ready = true;
        }
      } else {
        const fracCells = [];
        for (const c of cells) {
          if (/\d\s*\/\s*[\d.]/.test(c)) ready = true;
          const f = parseFrac(c);
          if (f) fracCells.push(f);
        }
        if (fracCells.length >= 1) rpm = fracCells[0];
        if (fracCells.length >= 2) tpm = fracCells[1];
        if (fracCells.length >= 3) rpd = fracCells[2];
      }
      const hasCall = (rpd && rpd.cur > 0) || (rpm && rpm.cur > 0) || (tpm && tpm.cur > 0);
      if (hasCall) {
        let primary = null;
        if (rpd) {
          primary = { k: 'RPD', pct: rpd.pct, raw: rpd.raw };
        } else {
          const alts = [
            tpm && { k: 'TPM', pct: tpm.pct, raw: tpm.raw },
            rpm && { k: 'RPM', pct: rpm.pct, raw: rpm.raw },
          ].filter(Boolean);
          alts.sort((a, b) => b.pct - a.pct);
          primary = alts[0];
        }
        if (primary) {
          peaks.push({
            name: model,
            rpdPct: rpd ? rpd.pct : null,
            rpdRaw: rpd ? rpd.raw : '',
            rpmPct: rpm ? rpm.pct : null,
            rpmRaw: rpm ? rpm.raw : '',
            tpmPct: tpm ? tpm.pct : null,
            tpmRaw: tpm ? tpm.raw : '',
            pct: primary.pct,
            primaryMetric: primary.k,
            qty: `${primary.k} ${primary.raw}`,
            reset: '太平洋时间 00:00 重置',
          });
        }
      }
    }
    peaks.sort((a, b) => {
      const ar = a.primaryMetric === 'RPD' ? 0 : 1;
      const br = b.primaryMetric === 'RPD' ? 0 : 1;
      if (ar !== br) return ar - br;
      return b.pct - a.pct;
    });
    return { ready, peaks: peaks.slice(0, 6) };
  } catch (e) {
    return { ready: false, peaks: [] };
  }
})()
"""


# ================= 极速双引擎（API 直连 + 无头续命） =================
class ExtremeQuotaEngine:
    def __init__(self, browser_path: str | None):
        self.browser_path = browser_path
        self.proc: subprocess.Popen | None = None
        self.port: int | None = None
        self.warm_ready = False
        self.lock = threading.Lock()
        self._abort_event = threading.Event()
        self.local_opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        self.http = requests.Session()
        self.api_session: dict | None = self._load_api_session()
        self.agy_session: dict | None = self._load_json_session(AGY_SESSION_FILE, "quota_req")
        self.studio_session: dict | None = self._load_json_session(STUDIO_SESSION_FILE, "rate_req")

    def _load_json_session(self, path: Path, required_key: str) -> dict | None:
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            if isinstance(data, dict) and data.get(required_key):
                return data
        except Exception:
            pass
        return None

    def _save_agy_session(self, sess: dict):
        self.agy_session = sess
        AGY_SESSION_FILE.write_text(json.dumps(sess, ensure_ascii=False, indent=2), encoding="utf-8")

    def _save_studio_session(self, sess: dict):
        data = dict(sess)
        if "peaks_updated_at" not in data:
            data["peaks_updated_at"] = data.get("captured_at") or time.time()
        self.studio_session = data
        STUDIO_SESSION_FILE.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

    def _load_api_session(self) -> dict | None:
        try:
            data = json.loads(API_SESSION_FILE.read_text(encoding="utf-8"))
            fp = data.get("fingerprint") or {}
            # 检测到旧版或无 ID 指纹时自动放弃，触发一次重新抓包升级为 v3 防乱序指纹
            if data.get("url") and fp.get("version") == 3 and fp.get("id_rel_path"):
                return data
            write_log("检测到旧版或无 ID 指纹，将自动重新抓包升级为 v3 防乱序指纹")
        except Exception:
            pass
        return None

    def _save_api_session(self, sess: dict):
        self.api_session = sess
        API_SESSION_FILE.write_text(json.dumps(sess, ensure_ascii=False, indent=2), encoding="utf-8")

    def clear_api_session(self):
        self.api_session = None
        try:
            API_SESSION_FILE.unlink(missing_ok=True)
        except Exception:
            pass

    def clear_all_sessions(self):
        self.clear_api_session()
        self.agy_session = None
        self.studio_session = None
        for p in (AGY_SESSION_FILE, STUDIO_SESSION_FILE):
            try:
                p.unlink(missing_ok=True)
            except Exception:
                pass

    def _http_request_with_retry(self, **kwargs):
        for attempt in range(2):
            try:
                return self.http.request(**kwargs)
            except (
                requests.exceptions.ProxyError,
                requests.exceptions.ConnectionError,
                requests.exceptions.ChunkedEncodingError,
            ):
                if attempt == 0:
                    try:
                        self.http.close()
                    except Exception:
                        pass
                    continue
                raise

    def _exec_saved_req(
        self,
        req_obj: dict | None,
        cookies: dict,
        timeout: float = 6.0,
        default_origin: str = "",
    ) -> tuple[int, str, dict]:
        if not req_obj or not req_obj.get("url"):
            return 0, "", cookies
        headers = {
            k: v for k, v in (req_obj.get("headers") or {}).items()
            if not k.startswith(":") and k.lower() != "content-length"
        }
        # clients6.google.com 的 SAPISIDHASH 校验要求带上 Origin（CDP 抓包有时省略 Origin/Referer）
        if not any(k.lower() == "origin" for k in headers):
            ref = next((v for k, v in headers.items() if k.lower() == "referer"), "")
            origin = ""
            if ref:
                pu = urllib.parse.urlparse(ref)
                if pu.scheme and pu.netloc:
                    origin = f"{pu.scheme}://{pu.netloc}"
            if not origin and default_origin:
                origin = default_origin
            if origin:
                headers["Origin"] = origin

        # 动态续签 SAPISIDHASH 时间戳，避免 clients6 直连会话过期
        auth_key = next((k for k in headers if k.lower() == "authorization"), None)
        origin_val = next((v for k, v in headers.items() if k.lower() == "origin"), default_origin)
        if auth_key and "SAPISID" in str(headers[auth_key]) and origin_val:
            ts = str(int(time.time()))
            parts = []
            sapi = cookies.get("SAPISID") or cookies.get("__Secure-3PAPISID")
            sapi1 = cookies.get("__Secure-1PAPISID") or sapi
            sapi3 = cookies.get("__Secure-3PAPISID") or sapi
            if sapi:
                h = hashlib.sha1(f"{ts} {sapi} {origin_val}".encode("utf-8")).hexdigest()
                parts.append(f"SAPISIDHASH {ts}_{h}")
            if sapi1:
                h1 = hashlib.sha1(f"{ts} {sapi1} {origin_val}".encode("utf-8")).hexdigest()
                parts.append(f"SAPISID1PHASH {ts}_{h1}")
            if sapi3:
                h3 = hashlib.sha1(f"{ts} {sapi3} {origin_val}".encode("utf-8")).hexdigest()
                parts.append(f"SAPISID3PHASH {ts}_{h3}")
            if parts:
                headers[auth_key] = " ".join(parts)
        resp = self._http_request_with_retry(
            method=req_obj.get("method", "POST").upper(),
            url=req_obj["url"],
            headers=headers,
            cookies=cookies,
            data=req_obj.get("post_data"),
            timeout=timeout,
        )
        new_ck = dict(cookies)
        if resp.cookies:
            for c in resp.cookies:
                new_ck[c.name] = c.value
        return resp.status_code, resp.text, new_ck

    def _try_direct_agy(self) -> dict | None:
        sess = self.agy_session
        if not sess:
            return None
        t0 = time.monotonic()
        try:
            cookies = dict(sess.get("cookies") or {})
            agy_origin = "https://antigravity.google.com"
            st, q_body, cookies = self._exec_saved_req(sess.get("quota_req"), cookies, timeout=6.0, default_origin=agy_origin)
            if st != 200:
                write_log(f"AGY 直连状态码异常: {st}")
                return None
            parsed = parse_agy_quota_summary(q_body)
            if not parsed:
                write_log("AGY 直连解析失败，回退内核重抓")
                return None

            gem_models, cg_models = [], []
            if sess.get("models_req"):
                st_m, m_body, cookies = self._exec_saved_req(sess.get("models_req"), cookies, timeout=6.0, default_origin=agy_origin)
                if st_m == 200:
                    gem_models, cg_models = parse_agy_available_models(m_body)
            plan = sess.get("plan", "")
            if sess.get("profile_req") and not plan:
                st_p, p_body, cookies = self._exec_saved_req(sess.get("profile_req"), cookies, timeout=5.0, default_origin=agy_origin)
                if st_p == 200:
                    plan = parse_agy_profile(p_body) or plan

            if cookies != (sess.get("cookies") or {}) or plan != sess.get("plan", ""):
                sess["cookies"] = cookies
                sess["plan"] = plan
                self._save_agy_session(sess)

            elapsed = round(time.monotonic() - t0, 2)
            parsed.update({
                "elapsed": elapsed,
                "mode": "api",
                "updatedAt": time.time(),
                "plan": plan,
                "gemModels": gem_models,
                "cgModels": cg_models,
            })
            write_log(
                f"⚡ AGY 直连成功 ({elapsed}s): Gem={parsed.get('gemCurPct')}%/{parsed.get('gemWkPct')}% "
                f"CG={parsed.get('cgCurPct')}%/{parsed.get('cgWkPct')}% (模型={len(gem_models)}+{len(cg_models)})"
            )
            return parsed
        except Exception as e:
            write_log(f"AGY 直连异常: {e}")
            return None

    def _try_direct_studio(self) -> dict | None:
        sess = self.studio_session
        if not sess:
            return None
        t0 = time.monotonic()
        try:
            cookies = dict(sess.get("cookies") or {})
            st_origin = "https://aistudio.google.com"
            st, r_body, cookies = self._exec_saved_req(sess.get("rate_req"), cookies, timeout=10.0, default_origin=st_origin)
            if st != 200:
                write_log(f"AI Studio 直连状态码异常: {st}")
                return None
            t_body = ""
            if sess.get("tier_req"):
                st_t, tb, cookies = self._exec_saved_req(sess.get("tier_req"), cookies, timeout=5.0, default_origin=st_origin)
                if st_t == 200:
                    t_body = tb
            parsed = parse_studio_rate_limits(r_body, t_body, dom_peaks=sess.get("last_peaks"))
            if not parsed:
                return None
            if cookies != (sess.get("cookies") or {}):
                sess["cookies"] = cookies
                self._save_studio_session(sess)
            elapsed = round(time.monotonic() - t0, 2)
            parsed.update({"elapsed": elapsed, "mode": "api", "updatedAt": time.time()})
            write_log(
                f"⚡ AI Studio 直连成功 ({elapsed}s): {parsed.get('tier')} 峰值={parsed.get('peakPct')}% "
                f"(可用={parsed.get('availCount')} / 未开放={parsed.get('lockedCount')})"
            )
            return parsed
        except Exception as e:
            write_log(f"AI Studio 直连异常: {e}")
            return None

    def _open_cdp_tab_unlocked(self, url: str) -> tuple[str | None, str | None]:
        if not self.is_alive():
            self._start_unlocked()
            if not self._find_page_ws(timeout_sec=10.0):
                return None, None
        try:
            q = urllib.parse.quote(url, safe="")
            req = urllib.request.Request(f"http://127.0.0.1:{self.port}/json/new?{q}", method="PUT")
            with self.local_opener.open(req, timeout=5.0) as r:
                tab = json.loads(r.read().decode("utf-8"))
                return tab.get("id"), tab.get("webSocketDebuggerUrl")
        except Exception as e:
            write_log(f"新建 CDP 标签页失败: {e}")
            return None, None

    def _close_cdp_tab_unlocked(self, tid: str | None):
        if tid and self.port:
            try:
                self.local_opener.open(f"http://127.0.0.1:{self.port}/json/close/{tid}", timeout=2.5)
            except Exception:
                pass

    def _fetch_agy_cdp_unlocked(self, on_stage=None) -> dict | None:
        if not self.browser_path or self._abort_event.is_set():
            return None
        t0 = time.monotonic()
        if on_stage:
            on_stage("正在抓取反重力额度与模型...")
        tid, ws_url = self._open_cdp_tab_unlocked("about:blank")
        if not ws_url:
            return None
        cdp = MiniCDPClient(ws_url, timeout=22.0)
        try:
            cdp.call("Network.enable", {}, deadline_sec=3.0)
            cdp.call("Page.navigate", {"url": AGY_URL}, deadline_sec=5.0)
            for _ in range(18):
                if self._abort_event.is_set():
                    return None
                time.sleep(0.4)
                try:
                    chk = cdp.call("Runtime.evaluate", {"expression": READY_CHECK_JS, "returnByValue": True}, deadline_sec=3.0)
                    info = chk.get("result", {}).get("result", {}).get("value") or {}
                    if "accounts.google.com" in info.get("url", ""):
                        return {"ok": False, "error": "反重力未登录"}
                    if info.get("len", 0) > 80:
                        break
                except Exception:
                    pass
            try:
                cdp.call("Runtime.evaluate", {"expression": AGY_NAV_MODELS_JS, "awaitPromise": True, "returnByValue": True}, deadline_sec=16.0)
            except Exception:
                pass
            # 主动通过 cdp.call 排空 WebSocket 事件缓冲，确保 GetUserQuotaSummary 的 loadingFinished 已入队
            for _ in range(10):
                if self._abort_event.is_set():
                    return None
                time.sleep(0.35)
                try:
                    cdp.call("Runtime.evaluate", {"expression": "1", "returnByValue": True}, deadline_sec=2.5)
                except Exception:
                    pass
                q_rids = {
                    (ev.get("params") or {}).get("requestId")
                    for ev in cdp.events
                    if ev.get("method") == "Network.requestWillBeSent"
                    and "GetUserQuotaSummary" in (((ev.get("params") or {}).get("request") or {}).get("url") or "")
                }
                fin_rids = {
                    (ev.get("params") or {}).get("requestId")
                    for ev in cdp.events
                    if ev.get("method") == "Network.loadingFinished"
                }
                if q_rids & fin_rids:
                    break

            req_map: dict[str, dict] = {}
            finished: list[str] = []
            for ev in cdp.events:
                m, p = ev.get("method"), ev.get("params") or {}
                rid = p.get("requestId")
                if not rid:
                    continue
                if m == "Network.requestWillBeSent":
                    req = p.get("request") or {}
                    u = req.get("url", "")
                    if any(k in u for k in ("GetUserQuotaSummary", "ListAvailableModels", "GetUserProfile")):
                        req_map[rid] = {
                            "url": u,
                            "method": req.get("method", "POST"),
                            "headers": req.get("headers") or {},
                            "post_data": req.get("postData"),
                        }
                elif m == "Network.loadingFinished" and rid in req_map:
                    finished.append(rid)

            quota_body, models_body, profile_body = "", "", ""
            quota_req, models_req, profile_req = None, None, None
            for rid in reversed(finished):
                u = req_map[rid]["url"]
                try:
                    br = cdp.call("Network.getResponseBody", {"requestId": rid}, deadline_sec=2.5)
                    body = (br.get("result") or {}).get("body", "")
                    if not body:
                        continue
                    if "GetUserQuotaSummary" in u and not quota_body:
                        quota_body, quota_req = body, req_map[rid]
                    elif "ListAvailableModels" in u and not models_body:
                        models_body, models_req = body, req_map[rid]
                    elif "GetUserProfile" in u and not profile_body:
                        profile_body, profile_req = body, req_map[rid]
                except Exception:
                    continue

            parsed = parse_agy_quota_summary(quota_body)
            if not parsed:
                write_log("AGY 内核抓取未获取到 GetUserQuotaSummary")
                return None

            gem_models, cg_models = parse_agy_available_models(models_body)
            plan = parse_agy_profile(profile_body)
            captured = False
            if quota_req:
                try:
                    ck_res = cdp.call(
                        "Network.getCookies",
                        {"urls": ["https://antigravity.google.com", "https://aicode.clients6.google.com"]},
                        deadline_sec=3.0,
                    )
                    ck_list = ck_res.get("result", {}).get("cookies") or []
                    cookies = {c["name"]: c["value"] for c in ck_list if "name" in c and "value" in c}
                except Exception:
                    cookies = {}
                self._save_agy_session({
                    "quota_req": quota_req,
                    "models_req": models_req,
                    "profile_req": profile_req,
                    "cookies": cookies,
                    "plan": plan,
                    "captured_at": time.time(),
                })
                captured = True

            elapsed = round(time.monotonic() - t0, 2)
            parsed.update({
                "elapsed": elapsed,
                "mode": "cdp+api" if captured else "cdp",
                "updatedAt": time.time(),
                "plan": plan,
                "gemModels": gem_models,
                "cgModels": cg_models,
            })
            write_log(f"AGY 内核抓取完成({elapsed}s, API={captured}): Gem={parsed.get('gemCurPct')}%/{parsed.get('gemWkPct')}% 模型={len(gem_models)}+{len(cg_models)}")
            return parsed
        except Exception as e:
            write_log(f"AGY 内核抓取异常: {e}")
            return None
        finally:
            cdp.close()
            self._close_cdp_tab_unlocked(tid)

    def _fetch_studio_cdp_unlocked(self, on_stage=None) -> dict | None:
        if not self.browser_path or self._abort_event.is_set():
            return None
        t0 = time.monotonic()
        if on_stage:
            on_stage("正在抓取 AI Studio 限额...")
        tid, ws_url = self._open_cdp_tab_unlocked("about:blank")
        if not ws_url:
            return None
        cdp = MiniCDPClient(ws_url, timeout=22.0)
        try:
            cdp.call("Network.enable", {}, deadline_sec=3.0)
            cdp.call("Page.navigate", {"url": STUDIO_URL}, deadline_sec=5.0)
            for i in range(20):
                if self._abort_event.is_set():
                    return None
                time.sleep(0.45)
                try:
                    cdp.call("Runtime.evaluate", {"expression": "document.readyState", "returnByValue": True}, deadline_sec=2.0)
                except Exception:
                    pass
                rate_rids = {
                    (ev.get("params") or {}).get("requestId")
                    for ev in cdp.events
                    if ev.get("method") == "Network.requestWillBeSent"
                    and "ListModelRateLimits" in (((ev.get("params") or {}).get("request") or {}).get("url", ""))
                }
                if rate_rids and (
                    i >= 8 or any(
                        ev.get("method") == "Network.loadingFinished"
                        and (ev.get("params") or {}).get("requestId") in rate_rids
                        for ev in cdp.events
                    )
                ):
                    break

            peaks: list[dict] = []
            ready_empty_rounds = 0
            prev_sig = ""
            stable_rounds = 0
            for _ in range(12):
                if self._abort_event.is_set():
                    return None
                time.sleep(0.45)
                try:
                    pk_res = cdp.call("Runtime.evaluate", {"expression": STUDIO_SCRAPE_PEAKS_JS, "returnByValue": True}, deadline_sec=4.0)
                    v = pk_res.get("result", {}).get("result", {}).get("value")
                    if isinstance(v, dict):
                        cur_peaks = v.get("peaks") if isinstance(v.get("peaks"), list) else []
                        is_ready = bool(v.get("ready"))
                        if cur_peaks:
                            peaks = cur_peaks
                            ready_empty_rounds = 0
                            all_three = all(
                                x.get("rpdRaw") and x.get("rpmRaw") and x.get("tpmRaw")
                                for x in cur_peaks
                            )
                            sig = json.dumps(cur_peaks, sort_keys=True, ensure_ascii=False)
                            if sig == prev_sig:
                                stable_rounds += 1
                            else:
                                prev_sig = sig
                                stable_rounds = 0
                            if all_three or stable_rounds >= 2:
                                break
                        elif is_ready:
                            ready_empty_rounds += 1
                            if ready_empty_rounds >= 3:
                                break
                    elif isinstance(v, list) and v:
                        peaks = v
                        break
                except Exception:
                    pass

            probed_endpoints: list[str] = []
            seen_endpoints: set[str] = set()
            static_exts = (".js", ".mjs", ".css", ".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg", ".woff", ".woff2", ".ttf", ".ico", ".map")
            for ev in cdp.events:
                if ev.get("method") != "Network.requestWillBeSent":
                    continue
                u = (((ev.get("params") or {}).get("request") or {}).get("url", ""))
                if not u:
                    continue
                try:
                    sp = urllib.parse.urlsplit(u)
                except Exception:
                    continue
                if sp.scheme.lower() not in ("http", "https"):
                    continue
                host = (sp.hostname or "").lower()
                if not any(host == d or host.endswith("." + d) for d in ("aistudio.google.com", "clients6.google.com", "googleapis.com")):
                    continue
                path = sp.path or "/"
                low_path = path.lower()
                if low_path.endswith(static_exts):
                    continue
                if "ListModelRateLimits" in path or "GetAiStudioBenefitTier" in path:
                    continue
                segs = [s for s in low_path.strip("/").split("/") if s]
                if any(s in ("log", "logs", "gen_204") or s.startswith("log.") for s in segs):
                    continue
                ep = f"{host}{path}"
                if ep not in seen_endpoints:
                    seen_endpoints.add(ep)
                    probed_endpoints.append(ep)
            write_log(f"AI Studio 附带接口探测: {json.dumps(probed_endpoints, ensure_ascii=False)}")

            req_map: dict[str, dict] = {}
            finished: list[str] = []
            for ev in cdp.events:
                m, p = ev.get("method"), ev.get("params") or {}
                rid = p.get("requestId")
                if not rid:
                    continue
                if m == "Network.requestWillBeSent":
                    req = p.get("request") or {}
                    u = req.get("url", "")
                    if any(k in u for k in ("ListModelRateLimits", "GetAiStudioBenefitTier")):
                        req_map[rid] = {
                            "url": u,
                            "method": req.get("method", "POST"),
                            "headers": req.get("headers") or {},
                            "post_data": req.get("postData"),
                        }
                elif m == "Network.loadingFinished" and rid in req_map:
                    finished.append(rid)

            rate_body, tier_body = "", ""
            rate_req, tier_req = None, None
            for rid in reversed(finished):
                u = req_map[rid]["url"]
                try:
                    br = cdp.call("Network.getResponseBody", {"requestId": rid}, deadline_sec=2.5)
                    body = (br.get("result") or {}).get("body", "")
                    if not body:
                        continue
                    if "ListModelRateLimits" in u and not rate_body:
                        rate_body, rate_req = body, req_map[rid]
                    elif "GetAiStudioBenefitTier" in u and not tier_body:
                        tier_body, tier_req = body, req_map[rid]
                except Exception:
                    continue

            parsed = parse_studio_rate_limits(rate_body, tier_body, dom_peaks=peaks)
            if not parsed:
                write_log("AI Studio 内核抓取未获取到 ListModelRateLimits")
                return None

            captured = False
            if rate_req:
                try:
                    ck_res = cdp.call(
                        "Network.getCookies",
                        {"urls": ["https://aistudio.google.com", "https://alkalimakersuite-pa.clients6.google.com"]},
                        deadline_sec=3.0,
                    )
                    ck_list = ck_res.get("result", {}).get("cookies") or []
                    cookies = {c["name"]: c["value"] for c in ck_list if "name" in c and "value" in c}
                except Exception:
                    cookies = {}
                now_ts = time.time()
                self._save_studio_session({
                    "rate_req": rate_req,
                    "tier_req": tier_req,
                    "cookies": cookies,
                    "last_peaks": peaks,
                    "captured_at": now_ts,
                    "peaks_updated_at": now_ts,
                })
                captured = True

            elapsed = round(time.monotonic() - t0, 2)
            parsed.update({"elapsed": elapsed, "mode": "cdp+api" if captured else "cdp", "updatedAt": time.time()})
            write_log(f"AI Studio 内核抓取完成({elapsed}s, API={captured}): 峰值={parsed.get('peakPct')}% 可用={parsed.get('availCount')}")
            return parsed
        except Exception as e:
            write_log(f"AI Studio 内核抓取异常: {e}")
            return None
        finally:
            cdp.close()
            self._close_cdp_tab_unlocked(tid)

    def fetch_all(
        self,
        want_gemini: bool,
        want_agy: bool,
        want_studio: bool,
        keep_warm: bool = True,
        on_stage=None,
        force_gemini_cdp: bool = False,
        force_studio_cdp: bool = False,
        studio_usage_interval_min: int = 5,
    ) -> dict:
        """统一多源刷新：所有直连优先，缺失或失效的来源在同一把锁内串行走无头内核，零抢锁冲突"""
        self._abort_event.clear()
        out: dict = {"ok": False, "gemini": None, "agy": None, "studio": None, "error": ""}

        # 1. Gemini（复用原有极速双引擎；支持强制走内核校准模型列表）
        if want_gemini:
            if self._abort_event.is_set():
                out["error"] = "已中止刷新"
                return out
            g_res = self.fetch(keep_warm=keep_warm, on_stage=on_stage, force_cdp=force_gemini_cdp)
            out["gemini"] = g_res
            if g_res and g_res.get("ok"):
                out["ok"] = True
            elif g_res and g_res.get("error"):
                out["error"] = g_res["error"]

        if self._abort_event.is_set():
            out["error"] = out["error"] or "已中止刷新"
            return out

        # 2. 反重力 & AI Studio（先试直连，失败再在 self.lock 下串行无头补抓）
        need_agy_cdp = False
        if want_agy:
            a_res = self._try_direct_agy()
            if a_res:
                out["agy"] = a_res
                out["ok"] = True
            else:
                need_agy_cdp = True

        if self._abort_event.is_set():
            out["error"] = out["error"] or "已中止刷新"
            return out

        need_studio_cdp = False
        studio_fallback_allowed = False
        if want_studio:
            sess = self.studio_session
            peaks_ts = 0.0
            if isinstance(sess, dict):
                peaks_ts = float(sess.get("peaks_updated_at") or sess.get("captured_at") or 0.0)
            iv_min = int(studio_usage_interval_min)
            studio_stale = bool(force_studio_cdp) or (
                iv_min > 0 and (not peaks_ts or (time.time() - peaks_ts) >= iv_min * 60)
            )
            if studio_stale:
                need_studio_cdp = True
                studio_fallback_allowed = bool(sess)
            else:
                s_res = self._try_direct_studio()
                if s_res:
                    out["studio"] = s_res
                    out["ok"] = True
                else:
                    need_studio_cdp = True

        if (need_agy_cdp or need_studio_cdp) and not self._abort_event.is_set():
            with self.lock:
                all_api_ok = True
                if need_agy_cdp and not self._abort_event.is_set():
                    self.agy_session = None
                    a_res = self._fetch_agy_cdp_unlocked(on_stage=on_stage)
                    if a_res:
                        out["agy"] = a_res
                        if a_res.get("ok"):
                            out["ok"] = True
                        if a_res.get("mode") == "cdp":
                            all_api_ok = False
                if need_studio_cdp and not self._abort_event.is_set():
                    prev_studio_sess = self.studio_session
                    s_res = self._fetch_studio_cdp_unlocked(on_stage=on_stage)
                    if s_res:
                        out["studio"] = s_res
                        if s_res.get("ok"):
                            out["ok"] = True
                        if s_res.get("mode") == "cdp":
                            all_api_ok = False
                    elif studio_fallback_allowed and prev_studio_sess and not self._abort_event.is_set():
                        self.studio_session = prev_studio_sess
                        fb_res = self._try_direct_studio()
                        if fb_res:
                            out["studio"] = fb_res
                            out["ok"] = True
                    elif not studio_fallback_allowed:
                        self.studio_session = None
                if self._abort_event.is_set() or (all_api_ok and self.api_session) or not keep_warm:
                    self._stop_unlocked()

        if not out["ok"] and not out["error"]:
            out["error"] = "已中止刷新" if self._abort_event.is_set() else "同步失败，请检查网络或重新登录"
        return out

    def is_alive(self) -> bool:
        return self.proc is not None and self.proc.poll() is None and self.port is not None

    def stop(self):
        with self.lock:
            self._stop_unlocked()

    def force_stop(self):
        self._abort_event.set()
        proc = self.proc
        self.proc = None
        self.port = None
        self.warm_ready = False
        if proc is not None:
            kill_process_tree_fast(proc.pid)
        cleanup_orphan_headless_fast()

    def _stop_unlocked(self):
        if self.proc is not None:
            kill_process_tree_fast(self.proc.pid)
        self.proc = None
        self.port = None
        self.warm_ready = False

    def _try_direct_api(self) -> dict | None:
        sess = self.api_session
        if not sess:
            return None
        t0 = time.monotonic()
        try:
            headers = dict(sess.get("headers") or {})
            headers = {k: v for k, v in headers.items() if not k.startswith(":") and k.lower() != "content-length"}
            cookies = sess.get("cookies") or {}
            method = sess.get("method", "POST").upper()
            resp = self._http_request_with_retry(
                method=method,
                url=sess["url"],
                headers=headers,
                cookies=cookies,
                data=sess.get("post_data"),
                timeout=6.0,
            )
            if resp.status_code != 200:
                write_log(f"API 直连状态码异常: {resp.status_code}")
                return None

            parsed = extract_with_fingerprint(resp.text, sess["fingerprint"])
            if not parsed:
                write_log("API 直连解析失败，回退内核重新抓包")
                return None

            if resp.cookies:
                updated_cookies = dict(cookies)
                for c in resp.cookies:
                    updated_cookies[c.name] = c.value
                sess["cookies"] = updated_cookies
                self._save_api_session(sess)

            elapsed = round(time.monotonic() - t0, 2)
            parsed["elapsed"] = elapsed
            parsed["mode"] = "api"
            rst_info = f" (重置: {parsed['currentReset'] or '--'} / {parsed['weeklyReset'] or '--'})"
            write_log(f"⚡ API 直连成功 ({elapsed}s): 当前={parsed['currentPct']}% 本周={parsed['weeklyPct']}%{rst_info}")
            return parsed
        except Exception as e:
            write_log(f"API 直连异常: {e}")
            return None

    def _find_page_ws(self, timeout_sec: float = 10.0) -> str | None:
        end = time.monotonic() + timeout_sec
        while time.monotonic() < end:
            if self._abort_event.is_set() or not self.is_alive():
                return None
            try:
                with self.local_opener.open(f"http://127.0.0.1:{self.port}/json/list", timeout=1.0) as resp:
                    targets = json.loads(resp.read().decode("utf-8"))
                    pages = [t for t in targets if t.get("type") == "page" and t.get("webSocketDebuggerUrl")]
                    preferred = [
                        t for t in pages
                        if "gemini.google.com" in t.get("url", "") or "accounts.google.com" in t.get("url", "")
                    ]
                    chosen = preferred[0] if preferred else (pages[0] if pages else None)
                    if chosen:
                        return chosen["webSocketDebuggerUrl"]
            except Exception:
                time.sleep(0.1)
        return None

    def _start_unlocked(self):
        self._stop_unlocked()
        if self._abort_event.is_set():
            return
        self.port = get_free_port()
        cmd = [
            self.browser_path,
            "--headless=new",
            f"--user-data-dir={PROFILE_DIR}",
            f"--remote-debugging-port={self.port}",
            "--remote-allow-origins=*",
            "--window-size=1440,900",
            "--disable-gpu",
            "--disable-gpu-shader-disk-cache",
            "--disable-extensions",
            "--disable-background-mode",
            "--disable-component-update",
            "--disable-background-networking",
            "--disk-cache-size=10485760",
            "--media-cache-size=1048576",
            "--disable-default-apps",
            "--disable-sync",
            "--disable-breakpad",
            "--no-first-run",
            "--no-default-browser-check",
            GEMINI_URL,
        ]
        creationflags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
        write_log(f"启动无头内核 port={self.port}")
        self.proc = subprocess.Popen(
            cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, creationflags=creationflags
        )
        self.warm_ready = False

    def _capture_api_from_events(self, cdp: MiniCDPClient, dom_res: dict) -> bool:
        req_map: dict[str, dict] = {}
        finished_ids: list[str] = []
        skip_keywords = ("play.google.com/log", "gen_204", "cspreport", "ogads-pa", "jserror", "client_204")

        for ev in cdp.events:
            m = ev.get("method")
            p = ev.get("params") or {}
            rid = p.get("requestId")
            if not rid:
                continue
            if m == "Network.requestWillBeSent":
                req = p.get("request") or {}
                url = req.get("url", "")
                rtype = (p.get("type") or "").lower()
                if not any(d in url for d in ("google.com", "googleapis.com")):
                    continue
                if any(sk in url for sk in skip_keywords):
                    continue
                if rtype in ("xhr", "fetch", "other") or "batchexecute" in url:
                    req_map[rid] = {
                        "url": url,
                        "method": req.get("method", "POST"),
                        "headers": req.get("headers") or {},
                        "post_data": req.get("postData"),
                    }
            elif m == "Network.loadingFinished" and rid in req_map:
                finished_ids.append(rid)

        if not finished_ids:
            write_log("抓包诊断：未捕获到任何 XHR/Fetch 候选请求")
            return False

        best_match = None
        for rid in reversed(finished_ids):
            try:
                body_res = cdp.call("Network.getResponseBody", {"requestId": rid}, deadline_sec=2.5)
                res_obj = body_res.get("result") or {}
                body = res_obj.get("body", "")
                if res_obj.get("base64Encoded") and body:
                    try:
                        body = base64.b64decode(body).decode("utf-8", errors="ignore")
                    except Exception:
                        continue
                if not body or len(body) > 2_000_000:
                    continue

                hit = fingerprint_api_response(
                    body,
                    dom_res.get("currentPct"),
                    dom_res.get("weeklyPct"),
                    dom_res.get("currentReset", ""),
                    dom_res.get("weeklyReset", ""),
                )
                if hit:
                    score, fp = hit
                    verify = extract_with_fingerprint(body, fp)
                    if verify and abs(verify["currentPct"] - dom_res["currentPct"]) <= 0.6 and abs(verify["weeklyPct"] - dom_res["weeklyPct"]) <= 0.6:
                        if best_match is None or score < best_match[0]:
                            best_match = (score, rid, fp, verify)
            except Exception:
                continue

        if best_match:
            score, rid, fp, verify = best_match
            if verify.get("currentPct") is not None:
                dom_res["currentPct"] = verify["currentPct"]
            if verify.get("weeklyPct") is not None:
                dom_res["weeklyPct"] = verify["weeklyPct"]
            sess = dict(req_map[rid])
            try:
                parsed_u = urllib.parse.urlparse(sess["url"])
                cookie_origin = f"{parsed_u.scheme}://{parsed_u.netloc}"
                ck_res = cdp.call(
                    "Network.getCookies",
                    {"urls": ["https://gemini.google.com", cookie_origin]},
                    deadline_sec=3.0,
                )
                ck_list = ck_res.get("result", {}).get("cookies") or []
                cookies = {c["name"]: c["value"] for c in ck_list if "name" in c and "value" in c}
            except Exception:
                cookies = {}

            sess["cookies"] = cookies
            sess["fingerprint"] = fp
            sess["captured_at"] = time.time()
            self._save_api_session(sess)
            write_log(f"成功锁定直连 API (score={score:.2f}): {sess['url'][:100]}")
            return True

        write_log("抓包诊断：未命中直连 API")
        return False

    def fetch(self, keep_warm: bool = True, on_stage=None, force_cdp: bool = False) -> dict:
        with self.lock:
            if self._abort_event.is_set():
                return {"ok": False, "error": "已中止刷新"}
            if not force_cdp and self.api_session:
                if on_stage:
                    on_stage("正在直连刷新...")
                direct = self._try_direct_api()
                if direct:
                    if self.is_alive():
                        self._stop_unlocked()
                    return direct
                self.clear_api_session()

            if self._abort_event.is_set():
                return {"ok": False, "error": "已中止刷新"}
            if not self.browser_path:
                return {"ok": False, "error": "未检测到 Edge 或 Chrome"}

            t0 = time.monotonic()
            cold = not self.is_alive()
            captured_api = False
            try:
                if cold:
                    if self._abort_event.is_set():
                        return {"ok": False, "error": "已中止刷新"}
                    if on_stage:
                        on_stage("正在启动内核并建立防乱序直连...")
                    self._start_unlocked()
                    ws_url = self._find_page_ws(timeout_sec=10.0)
                    if self._abort_event.is_set():
                        return {"ok": False, "error": "已中止刷新"}
                    if not ws_url:
                        if self.proc and self.proc.poll() is not None:
                            return {"ok": False, "error": "登录窗口未彻底关闭，请关掉后再刷新"}
                        return {"ok": False, "error": "后台内核连接超时"}
                else:
                    if on_stage:
                        on_stage("正在通过后台内核刷新...")
                    ws_url = self._find_page_ws(timeout_sec=3.0)
                    if self._abort_event.is_set():
                        return {"ok": False, "error": "已中止刷新"}
                    if not ws_url:
                        self._start_unlocked()
                        cold = True
                        ws_url = self._find_page_ws(timeout_sec=10.0)
                        if self._abort_event.is_set():
                            return {"ok": False, "error": "已中止刷新"}
                        if not ws_url:
                            return {"ok": False, "error": "后台内核重建失败"}

                cdp = MiniCDPClient(ws_url, timeout=22.0)
                try:
                    cdp.call("Network.enable", {}, deadline_sec=3.0)
                    try:
                        cdp.call(
                            "Network.setBlockedURLs",
                            {"urls": ["*.png", "*.jpg", "*.jpeg", "*.webp", "*.gif", "*.mp4", "*.woff2", "*.woff"]},
                            deadline_sec=3.0,
                        )
                    except Exception:
                        pass

                    if not cold and self.warm_ready:
                        cdp.events.clear()
                        try:
                            cdp.call("Runtime.evaluate", {"expression": "window.__gqc_stale = 1;"}, deadline_sec=3.0)
                            cdp.call("Page.reload", {"ignoreCache": False}, deadline_sec=5.0)
                        except Exception:
                            pass
                        for _ in range(50):
                            time.sleep(0.11)
                            try:
                                chk = cdp.call("Runtime.evaluate", {"expression": READY_CHECK_JS, "returnByValue": True}, deadline_sec=3.0)
                                info = chk.get("result", {}).get("result", {}).get("value")
                                if isinstance(info, dict) and not info.get("stale"):
                                    if "accounts.google.com" in info.get("url", ""):
                                        return {"ok": False, "error": "登录已失效，请在设置中重新登录"}
                                    if info.get("ready") in ("interactive", "complete") and info.get("len", 0) > 20:
                                        break
                            except Exception:
                                continue
                    else:
                        for _ in range(60):
                            try:
                                chk = cdp.call("Runtime.evaluate", {"expression": READY_CHECK_JS, "returnByValue": True}, deadline_sec=4.0)
                                info = chk.get("result", {}).get("result", {}).get("value")
                                if isinstance(info, dict):
                                    url = info.get("url", "")
                                    if "accounts.google.com" in url and info.get("ready") in ("interactive", "complete"):
                                        return {"ok": False, "error": "未登录，请右键 → 偏好设置登录账号"}
                                    if "gemini.google.com" in url and info.get("ready") == "complete" and info.get("len", 0) > 20:
                                        break
                            except Exception:
                                pass
                            time.sleep(0.18)

                    for _ in range(3):
                        res = cdp.call(
                            "Runtime.evaluate",
                            {"expression": SCRAPE_JS, "awaitPromise": True, "returnByValue": True},
                            deadline_sec=20.0,
                        )
                        val = res.get("result", {}).get("result", {}).get("value")
                        if isinstance(val, dict):
                            elapsed = round(time.monotonic() - t0, 2)
                            val["elapsed"] = elapsed
                            val["mode"] = "cdp"
                            # 顺手补上 DOM 重置时间对应的 epoch 秒数，便于重置跳变检测
                            c_dt = parse_reset_datetime(val.get("currentReset", ""))
                            w_dt = parse_reset_datetime(val.get("weeklyReset", ""))
                            val["currentResetTs"] = c_dt.timestamp() if c_dt else None
                            val["weeklyResetTs"] = w_dt.timestamp() if w_dt else None
                            if val.get("ok"):
                                gm = val.get("geminiModels")
                                if isinstance(gm, dict):
                                    diag_items = gm.pop("debugItems", None)
                                    if (
                                        not gm.get("locked")
                                        and isinstance(diag_items, list)
                                        and any("carbon" in str(it.get("name", "")).lower() for it in diag_items)
                                    ):
                                        write_log(f"Gemini 模型诊断(locked为空但发现Carbon): {diag_items}")
                                self.warm_ready = True
                                captured_api = self._capture_api_from_events(cdp, val)
                                if captured_api:
                                    val["mode"] = "cdp+api"
                            write_log(f"内核抓取完成({elapsed}s, API={captured_api}): {val}")
                            return val
                        time.sleep(0.3)

                    return {"ok": False, "error": "页面执行异常，请重试"}
                finally:
                    cdp.close()
            except Exception as e:
                write_log(f"抓取异常: {e}\n{traceback.format_exc()}")
                self._stop_unlocked()
                return {"ok": False, "error": f"抓取失败: {e}"}
            finally:
                if captured_api or not keep_warm:
                    self._stop_unlocked()


# ================= 公共绘图工具 =================
def make_gemini_star_path(cx: float, cy: float, r: float) -> QPainterPath:
    s = r / 46.0

    def pt(x: float, y: float) -> QPointF:
        return QPointF(cx + (x - 50.0) * s, cy + (y - 50.0) * s)

    path = QPainterPath()
    path.moveTo(pt(47.8, 6.5))
    path.quadTo(pt(50.0, 2.5), pt(52.2, 6.5))
    path.cubicTo(pt(60.5, 31.5), pt(68.5, 39.5), pt(93.5, 47.8))
    path.quadTo(pt(97.5, 50.0), pt(93.5, 52.2))
    path.cubicTo(pt(68.5, 60.5), pt(60.5, 68.5), pt(52.2, 93.5))
    path.quadTo(pt(50.0, 97.5), pt(47.8, 93.5))
    path.cubicTo(pt(39.5, 68.5), pt(31.5, 60.5), pt(6.5, 52.2))
    path.quadTo(pt(2.5, 50.0), pt(6.5, 47.8))
    path.cubicTo(pt(31.5, 39.5), pt(39.5, 31.5), pt(47.8, 6.5))
    path.closeSubpath()
    return path


def make_star_path(cx: float, cy: float, r: float, inner_ratio: float = 0.25) -> QPainterPath:
    return make_gemini_star_path(cx, cy, r)


def _make_mono_font(pt: float, bold: bool = False) -> QFont:
    font = QFont("Cascadia Mono")
    font.setFamilies(["Cascadia Mono", "Consolas", "Microsoft YaHei UI"])
    font.setPointSizeF(pt)
    font.setBold(bold)
    return font


def _draw_gemini_star(p: QPainter, cx: float, cy: float, r: float, inner_ratio: float = 0.25):
    star_path = make_gemini_star_path(cx, cy, r)
    p.save()
    p.setRenderHint(QPainter.Antialiasing, True)
    p.setPen(Qt.NoPen)
    p.setClipPath(star_path)

    lg = QLinearGradient(cx, cy - r, cx, cy + r)
    lg.setColorAt(0.00, QColor("#FF3B35"))
    lg.setColorAt(0.24, QColor("#FF3B35"))
    lg.setColorAt(0.39, QColor("#FF7E22"))
    lg.setColorAt(0.53, QColor("#FFC800"))
    lg.setColorAt(0.75, QColor("#5ED43B"))
    lg.setColorAt(1.00, QColor("#0EC95F"))
    p.fillRect(QRectF(cx - r, cy - r, r * 2.0, r * 2.0), QBrush(lg))

    rg = QRadialGradient(cx + r * 0.60, cy + r * 0.08, r * 1.06)
    rg.setColorAt(0.00, QColor(47, 139, 255, 255))
    rg.setColorAt(0.45, QColor(47, 139, 255, 255))
    rg.setColorAt(0.72, QColor(47, 139, 255, 160))
    rg.setColorAt(0.92, QColor(47, 139, 255, 24))
    rg.setColorAt(1.00, QColor(47, 139, 255, 0))
    p.fillRect(QRectF(cx - r, cy - r, r * 2.0, r * 2.0), QBrush(rg))
    p.restore()


def _draw_lock_icon(p: QPainter, x: float, y: float, size: float = 12.0, color: QColor | None = None):
    col = color or QColor("#7c8391")
    p.save()
    p.setRenderHint(QPainter.Antialiasing, True)
    pen = QPen(col, 1.25, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin)
    p.setPen(pen)
    p.setBrush(Qt.NoBrush)
    # 锁梁（上半圆弧 + 短竖腿）
    arch_w = size * 0.44
    arch_x = x + (size - arch_w) / 2.0
    arch_top = y + size * 0.10
    arch_h = size * 0.36
    p.drawArc(QRectF(arch_x, arch_top, arch_w, arch_h), 0, 180 * 16)
    body_top = y + size * 0.44
    p.drawLine(QPointF(arch_x, arch_top + arch_h / 2.0), QPointF(arch_x, body_top))
    p.drawLine(QPointF(arch_x + arch_w, arch_top + arch_h / 2.0), QPointF(arch_x + arch_w, body_top))
    # 锁体（圆角矩形）
    body_w = size * 0.72
    body_h = size * 0.46
    body_x = x + (size - body_w) / 2.0
    p.drawRoundedRect(QRectF(body_x, body_top, body_w, body_h), 2.0, 2.0)
    p.restore()


class CleanCheckBox(QCheckBox):
    def __init__(self, text: str = "", accent_color: str | QColor | None = None, parent=None):
        super().__init__(text, parent)
        self._custom_accent = accent_color
        self._theme_key = "charcoal"
        self._accent = QColor(accent_color) if accent_color else QColor(get_theme()["check_default"])
        if not self._accent.isValid():
            self._accent = QColor(get_theme()["check_default"])
        self._hovered = False
        self.setCursor(Qt.PointingHandCursor)

    def set_theme(self, theme_key: str, accent_color: str | QColor | None = None):
        self._theme_key = theme_key if theme_key in UI_THEMES else "charcoal"
        if accent_color is not None:
            self._custom_accent = accent_color
        t = get_theme(self._theme_key)
        self._accent = QColor(self._custom_accent) if self._custom_accent else QColor(t["check_default"])
        self.update()

    def sizeHint(self):
        fm = QFontMetricsF(self.font())
        w = int(math.ceil(15.0 + 8.0 + fm.horizontalAdvance(self.text()) + 6.0))
        h = int(math.ceil(max(20.0, fm.height() + 4.0)))
        return QSize(w, h)

    def minimumSizeHint(self):
        return self.sizeHint()

    def enterEvent(self, event):
        self._hovered = True
        self.update()
        super().enterEvent(event)

    def leaveEvent(self, event):
        self._hovered = False
        self.update()
        super().leaveEvent(event)

    def paintEvent(self, _event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing, True)
        p.setRenderHint(QPainter.TextAntialiasing, True)
        t = get_theme(self._theme_key)

        box_sz = 15.0
        box_x = 1.0
        box_y = (self.height() - box_sz) / 2.0
        box_rect = QRectF(box_x, box_y, box_sz, box_sz)

        enabled = self.isEnabled()
        checked = self.isChecked()

        if checked:
            fill = QColor(self._accent)
            if not enabled:
                fill.setAlpha(95)
            p.setPen(Qt.NoPen)
            p.setBrush(fill)
            p.drawRoundedRect(box_rect, 4.0, 4.0)

            tick_col = QColor("#ffffff") if self._custom_accent and self._theme_key == "light" else QColor(t["check_tick"])
            tick_pen = QPen(tick_col, 1.85, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin)
            p.setPen(tick_pen)
            p.setBrush(Qt.NoBrush)
            tick = QPainterPath()
            tick.moveTo(box_x + 3.4, box_y + 7.9)
            tick.lineTo(box_x + 6.3, box_y + 10.8)
            tick.lineTo(box_x + 11.6, box_y + 4.6)
            p.drawPath(tick)
        else:
            obd = QColor(*t["check_off_bd"])
            obg = QColor(*t["check_off_bg"])
            if self._hovered and enabled:
                obd.setAlpha(min(220, obd.alpha() + 50))
                obg.setAlpha(min(40, obg.alpha() + 8))
            elif not enabled:
                obd.setAlpha(max(24, obd.alpha() // 3))
            p.setPen(QPen(obd, 1.0))
            p.setBrush(obg)
            p.drawRoundedRect(box_rect, 4.0, 4.0)

        p.setFont(self.font())
        p.setPen(QColor(t["text_primary"]) if enabled else QColor(t["text_muted"]))
        text_x = box_x + box_sz + 8.0
        p.drawText(
            QRectF(text_x, 0.0, max(0.0, self.width() - text_x), float(self.height())),
            Qt.AlignVCenter | Qt.AlignLeft,
            self.text(),
        )


class GeminiStarBadge(QWidget):
    def __init__(self, star_diameter: float = 14.0, parent=None):
        super().__init__(parent)
        self._radius = star_diameter / 2.0
        sz = int(math.ceil(star_diameter + 4.0))
        self.setFixedSize(sz, sz)

    def paintEvent(self, _event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing, True)
        _draw_gemini_star(p, self.width() / 2.0, self.height() / 2.0, self._radius, 0.25)


class ChannelBadge(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("badge")
        self._theme_key = "charcoal"
        self._dot_color = QColor("#8e95a4")
        self._text = "待同步"
        self._font = _make_mono_font(8.0, bold=False)
        self.setFixedHeight(24)
        self._update_size()

    def set_theme(self, theme_key: str):
        self._theme_key = theme_key if theme_key in UI_THEMES else "charcoal"
        self.update()

    def set_status(self, dot_color: str, text: str):
        c = QColor(dot_color)
        if c.isValid():
            self._dot_color = c
        self._text = text
        self._update_size()
        self.update()

    def _update_size(self):
        fm = QFontMetricsF(self._font)
        w = int(math.ceil(9.0 + 6.0 + 6.0 + fm.horizontalAdvance(self._text) + 10.0))
        self.setFixedWidth(max(64, w))

    def paintEvent(self, _event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing, True)
        p.setRenderHint(QPainter.TextAntialiasing, True)
        t = get_theme(self._theme_key)
        rect = QRectF(0.5, 0.5, self.width() - 1.0, self.height() - 1.0)
        p.setPen(QPen(QColor(*t["subcard_border"]), 1.0))
        p.setBrush(QColor(*t["track_bg"]))
        p.drawRoundedRect(rect, 6.0, 6.0)

        cy = self.height() / 2.0
        p.setPen(Qt.NoPen)
        p.setBrush(self._dot_color)
        p.drawEllipse(QPointF(11.0, cy), 2.8, 2.8)

        p.setFont(self._font)
        p.setPen(QColor(t["text_primary"]))
        p.drawText(QRectF(18.0, 0.0, self.width() - 24.0, float(self.height())), Qt.AlignVCenter | Qt.AlignLeft, self._text)


# ================= 1. 同源主题右键菜单 =================
class CosmicMenu(QMenu):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._theme_key = "charcoal"
        self.setWindowFlags(self.windowFlags() | Qt.FramelessWindowHint | Qt.NoDropShadowWindowHint | Qt.WindowStaysOnTopHint)
        self.setAttribute(Qt.WA_TranslucentBackground, True)
        self.set_theme("charcoal")

    def set_theme(self, theme_key: str):
        self._theme_key = theme_key if theme_key in UI_THEMES else "charcoal"
        t = get_theme(self._theme_key)
        sep_col = "rgba(15, 23, 42, 0.10)" if self._theme_key == "light" else "rgba(255, 255, 255, 0.08)"
        self.setStyleSheet(f"""
            QMenu {{
                background: transparent;
                border: none;
                padding: 8px 6px;
                color: {t["text_primary"]};
                font-family: "Microsoft YaHei UI";
                font-size: 9pt;
            }}
            QMenu::item {{
                background: transparent;
                padding: 7px 20px 7px 14px;
                margin: 2px 4px;
                border-radius: 7px;
            }}
            QMenu::item:selected {{
                background: {t["menu_hover"]};
                color: {t["text_primary"]};
            }}
            QMenu::separator {{
                height: 1px;
                margin: 5px 12px;
                background: {sep_col};
            }}
        """)
        self.update()

    def showEvent(self, event):
        super().showEvent(event)
        set_win32_topmost(int(self.winId()), True)

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing, True)
        t = get_theme(self._theme_key)
        rect = QRectF(4, 4, self.width() - 8, self.height() - 8)

        for i, a in ((3, 20), (2, 34), (1, 50)):
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(0, 0, 0, a))
            p.drawRoundedRect(rect.adjusted(-i, -i + 1, i, i + 2), 12 + i, 12 + i)

        bg = QLinearGradient(rect.topLeft(), rect.bottomRight())
        c0 = QColor(t["bg_start"])
        c1 = QColor(t["bg_end"])
        c0.setAlpha(t["bg_alpha"])
        c1.setAlpha(t["bg_alpha"])
        bg.setColorAt(0.0, c0)
        bg.setColorAt(1.0, c1)
        p.setBrush(QBrush(bg))
        p.setPen(QPen(QColor(*t["border"]), 1.0))
        p.drawRoundedRect(rect, 12, 12)
        p.end()

        super().paintEvent(event)


# ================= 2. 外置可扩展气泡语录引擎（热加载 + 时段/引用块） =================
DEFAULT_BUBBLES_CONFIG: dict = {
    "version": 1,
    "variables_doc": {
        "说明": "支持直接用记事本编辑保存，挂件会自动热重载生效，无需重启。未知占位符会自动安全保留，不会报错。",
        "通用变量": "{time} 当前时间(HH:MM), {hour} 当前小时, {period} 当前时段中文名, {period_id} 时段ID, {period_greeting} 按时段随机问候语",
        "引用块语法": "{ref:引用块名} 从 refs 中随机抽取一句，支持最多2层嵌套展开（如 {ref:kaomoji_happy}）",
        "场景专用变量": "{source} 来源名, {pct} 用量百分比, {delta} 涨幅, {left_min} 剩余分钟数, {countdown} 格式化倒计时, {near_label} 最近重置来源, {count} 聚合条数, {streak} 连击次数, {idle_min} 空闲分钟数",
    },
    "settings": {
        "streak_threshold": 3,
        "streak_window_sec": 300,
        "idle_interval_min": 45,
    },
    "time_periods": [
        {"id": "dawn", "label": "清晨", "start_hour": 5, "end_hour": 9},
        {"id": "morning", "label": "上午", "start_hour": 9, "end_hour": 12},
        {"id": "noon", "label": "午休", "start_hour": 12, "end_hour": 14},
        {"id": "afternoon", "label": "下午", "start_hour": 14, "end_hour": 18},
        {"id": "evening", "label": "傍晚", "start_hour": 18, "end_hour": 23},
        {"id": "late_night", "label": "深夜", "start_hour": 23, "end_hour": 5},
    ],
    "refs": {
        "kaomoji_happy": ["=^･ω･^=", "(ฅ´ω`ฅ)", "(=^･^=)", "(ﾉ>ω<)ﾉ", "✦"],
        "kaomoji_warn": ["( >﹏<。)", "(=;ェ;=)", "(｡•́︿•̀｡)", "(ﾟДﾟ≡ﾟдﾟ)"],
        "kaomoji_sleepy": ["(つω-`*)", "(=-ω-=)zzZ", "(｡-ω-)ﾉﾞ", "(∪｡∪)｡｡｡zzZ"],
        "period_greeting": {
            "dawn": [
                "早安喵～{period}的微光刚好照进星海，现在 {time} {ref:kaomoji_happy}",
                "呼噜…揉揉猫耳醒来啦！{period}能量清冽又充沛，一起开启新一天吧 {ref:kaomoji_happy}",
                "{time} 早起的小星星最闪亮啦✦ {period}也要元气满满哦",
            ],
            "morning": [
                "{period}好呀！现在 {time}，猫猫大脑已经全速预热完毕 {ref:kaomoji_happy}",
                "阳光洒在星轨上啦～{period}的思路清清爽爽，放心使唤我吧 {ref:kaomoji_happy}",
                "{time} 算力管饱中✦ {period}准备先搓代码还是写文档喵？",
            ],
            "noon": [
                "现在 {time}，到{period}补给时间啦～记得伸个懒腰喝口水喵 {ref:kaomoji_sleepy}",
                "{period}悄悄晒太阳中…算力随时待命，不过也别忘了午饭呀 {ref:kaomoji_happy}",
                "呼噜…{time} 的猫猫有点想打盹，但主人叫我随时都在 {ref:kaomoji_happy}",
            ],
            "afternoon": [
                "{period}茶时间到啦（{time}）～星云流动平稳，继续一起冲刺吧 {ref:kaomoji_happy}",
                "已经 {time} 咯，{period}的咖啡与小鱼干能量已就绪 {ref:kaomoji_happy}",
                "星轨稳稳运转中✦ {period}也要保持好节奏呀",
            ],
            "evening": [
                "夜幕轻轻落下来啦，{time} 的{period}星海格外温柔 {ref:kaomoji_happy}",
                "{period}好呀～忙了一天辛苦啦，剩下的交给哈基米一起收尾吧 {ref:kaomoji_happy}",
                "灯火点亮星云（{time}）✦ {period}继续优雅输出喵",
            ],
            "late_night": [
                "已经 {time} 啦！{period}的星海只有我们在发光，记得早点休息喵 {ref:kaomoji_sleepy}",
                "呼噜…{period}修仙注意护肝呀主人，猫猫陪你守完这一班 {ref:kaomoji_sleepy}",
                "{time} 静悄悄的{period}✦ 算力还够用，但也别熬太晚哦",
            ],
        },
    },
    "scenes": {
        "poke_normal": [
            "{period_greeting} {near_label} 离下次重置还有 {countdown} 喵✦",
            "正在梦里数小星星…{near_label} 还有 {countdown} 满血，放心使唤我吧 {ref:kaomoji_happy}",
            "星轨运转正常！{near_label} {countdown} 后又是一条好猫猫 {ref:kaomoji_happy}",
            "呼噜～现在 {time}，{near_label} 距离满血恢复还有 {countdown} ✦",
        ],
        "poke_steady": [
            "{period_greeting} 各星域能量充沛待命中 {ref:kaomoji_happy}",
            "喵呜～被戳醒啦！各星域待命中，随时一起出发 {ref:kaomoji_happy}",
            "正在星云里打盹…现在 {time}，{period}也要玩得开心呀 {ref:kaomoji_happy}",
            "呼噜～算力小鱼干满满当当，随时等待主人投喂指令✦",
        ],
        "poke_near_reset": [
            "啊，{near_label} 还有 {countdown} 就重置了，再坚持一下喵✦",
            "胜利就在眼前！{near_label} 仅剩 {countdown} 恢复满血，冲呀 {ref:kaomoji_happy}",
            "再撑 {countdown}，{near_label} 的星海就要重新铺满啦✦",
            "坚持住喵！{near_label} 倒计时只剩 {countdown} 咯 {ref:kaomoji_happy}",
        ],
        "poke_unauth": [
            "呼噜…还没连上星海呢，点一下我的四芒星或右键登录试试吧 {ref:kaomoji_happy}",
            "找不到星图坐标啦～右键「偏好设置」登录后就能召唤全部算力咯✦",
            "猫猫的星海罗盘还没绑定账号，去偏好设置点一下登录吧 {ref:kaomoji_sleepy}",
            "当前处于未登录状态喵，登录后即可实时追踪所有星域额度✦",
        ],
        "change_small": [
            "呼噜…{source} 刚刚又偷偷炫了 {delta} 算力小鱼干，当前 {pct} 啦✦",
            "{source} 星云轻轻亮了一下～进度推进到 {pct}（{delta}）喵 {ref:kaomoji_happy}",
            "滴！{source} 消耗了 {delta} 能量，现在来到 {pct} 咯✦",
            "{source} 算力轻步前进到 {pct}，节奏稳稳的 {ref:kaomoji_happy}",
        ],
        "change_big": [
            "哇！{source} 一口气炫了 {delta} 算力！刚才是在搓大代码还是画大作呀✦（当前 {pct}）",
            "{source} 能量瞬间推进到 {pct}（{delta}）啦！哈基米大脑正在高速发光喵 {ref:kaomoji_happy}",
            "好猛的输出！{source} 单次猛涨 {delta}，已经来到 {pct} 咯✦",
            "星海掀起小浪花～{source} 刚刚消耗 {delta}，进度到达 {pct} {ref:kaomoji_happy}",
        ],
        "change_multi": [
            "哈基米在 {time} 同时监测到 {count} 处算力波动，正在高速发光喵✦",
            "{period}活力满满！{count} 处星域同时传来动态，猫猫逐一记好啦 {ref:kaomoji_happy}",
            "哇～{count} 条星轨同时闪烁推进，今天产出超高效 {ref:kaomoji_happy}",
            "星海交响曲响起✦ {count} 处算力同步刷新进度喵",
        ],
        "multi_warn": [
            "喵呜！{count} 处算力正在发烫预警，猫猫尾巴加速摇晃中～{ref:kaomoji_warn}",
            "请注意节奏呀～同时有 {count} 处星域亮起琥珀预警灯 {ref:kaomoji_warn}",
            "{time} 多线高负载提示：{count} 处额度接近警戒线咯！",
            "呼噜…{count} 处算力正在高热运转，猫猫提醒省着点用喵 {ref:kaomoji_warn}",
        ],
        "multi_danger": [
            "救命喵！同时监测到 {count} 处算力告急，哈基米快要进省电梦乡了…{ref:kaomoji_warn}",
            "红色警报拉响！{count} 处星域已逼近上限，请切换备用模型或稍作休息 {ref:kaomoji_warn}",
            "呜哇！{count} 处算力同时见底警告，猫猫小鱼干快被啃光啦 {ref:kaomoji_warn}",
            "{time} 高危告急：{count} 处额度超过 90% 啦！",
        ],
        "multi_celebrate": [
            "好耶✦ {count} 处星海同时传来喜报，能量满满继续起飞喵 {ref:kaomoji_happy}",
            "双喜临门～{count} 处算力同时满血复活，今天状态拉满 {ref:kaomoji_happy}",
            "叮咚✦ {count} 处星域齐刷刷清零回血，开心转圈圈喵！",
            "{period}好运降临！{count} 处额度同步重置完成 {ref:kaomoji_happy}",
        ],
        "streak": [
            "哇啊！连续 {streak} 次刷新都有高能产出（{source} {pct} {delta}），生产力爆棚喵 {ref:kaomoji_happy}",
            "达成 {streak} 连击专注状态！{source} 已推进到 {pct}，记得偶尔喝口水哦✦",
            "连击 x{streak} ✦ {source}（{pct}）火力全开中，哈基米给你打 Call {ref:kaomoji_happy}",
            "太能干啦！连续 {streak} 轮保持高效输出，{source} 进度 {pct} 喵 {ref:kaomoji_happy}",
        ],
        "warn_75": [
            "啊！{source} 已经到 {pct} 了！猫猫尾巴开始摇晃预警咯～{ref:kaomoji_warn}",
            "{source} 突破 75% 警戒线（当前 {pct}），要稍微悠着点使唤我呀 {ref:kaomoji_warn}",
            "琥珀星灯亮起：{source} 已用 {pct}，注意分配剩余小鱼干喵✦",
            "呼噜…{source} 用量来到 {pct} 啦，猫猫竖起耳朵提醒一下 {ref:kaomoji_warn}",
        ],
        "warn_90": [
            "救命喵！{source} 已经到 {pct} 了！哈基米快要进省电梦乡了…{ref:kaomoji_warn}",
            "高危红灯！{source} 飙升至 {pct}，小鱼干只剩最后一点点啦 {ref:kaomoji_warn}",
            "呜哇！{source} 已经消耗 {pct}，随时可能触顶休息哦 {ref:kaomoji_warn}",
            "{source} 告急（{pct}）！建议切换备用星域缓一缓喵 {ref:kaomoji_warn}",
        ],
        "countdown": [
            "啊，{source} 还有 {countdown} 就重置了，再坚持一下喵✦（当前 {pct}）",
            "{source} 倒计时 {countdown} 满血复活！当前 {pct}，马上就能回满咯 {ref:kaomoji_happy}",
            "再撑 {countdown}，{source} 的算力小鱼干就要重新补满啦✦",
            "冲刺倒计时：{source} 距离重置仅剩 {countdown}（已用 {pct}）{ref:kaomoji_happy}",
        ],
        "reset_5h": [
            "叮咚✦ {source} 睡醒伸个懒腰～5 小时额度满血复活，继续起飞喵 {ref:kaomoji_happy}",
            "{source} 5h 星海重新铺满啦！能量槽 100% 回归，随时出发✦",
            "满血复活喵！{source} 5 小时限额已清零，小鱼干管够 {ref:kaomoji_happy}",
            "咻——{source} 5h 算力刷新完成，又是一条神采奕奕的猫猫✦",
        ],
        "reset_wk": [
            "{source} 本周星海重新铺满啦✦ 额度大清零，这周也要一起玩得开心喵 {ref:kaomoji_happy}",
            "周度大满血！{source} 本周限额归零重启，新的一周冲鸭 {ref:kaomoji_happy}",
            "叮咚✦ {source} 迎来每周大重置，星图全亮待命喵！",
            "好耶！{source} 本周算力仓库重新装满啦，一起探索新宇宙吧 {ref:kaomoji_happy}",
        ],
        "idle_companion": [
            "{period_greeting} 已经安静陪伴 {idle_min} 分钟啦，随时叫我喵✦",
            "呼噜…{time} 轻轻探出猫耳看看你，有需要随时使唤我呀 {ref:kaomoji_happy}",
            "{period_greeting} 算力小鱼干我都帮你看得好好的，放心忙吧✦",
            "静静在桌角陪你度过{period}时光（{time}），记得活动一下肩膀哦 {ref:kaomoji_sleepy}",
        ],
        "lock_on": [
            "已锁定穿透啦✦ 按 Ctrl+Alt+L 或双击托盘四芒星随时唤醒我喵",
            "进入隐身守护模式～鼠标会直接穿透我，需要时按 Ctrl+Alt+L 即可 {ref:kaomoji_happy}",
            "防误触锁定开启✦ 我会乖乖贴在桌面上不动哦 {ref:kaomoji_happy}",
            "锁定完成！按 Ctrl+Alt+L 随时解除穿透喵✦",
        ],
        "lock_off": [
            "解除锁定啦～现在可以自由拖动我咯 {ref:kaomoji_happy}",
            "穿透已解除✦ 拖我去桌面任何喜欢的角落吧 {ref:kaomoji_happy}",
            "哈基米恢复可交互状态啦！悬停可以查看详情哦✦",
            "解锁成功～随时可以拖动或右键调整设置喵 {ref:kaomoji_happy}",
        ],
    },
}


class _SafeDict(dict):
    def __missing__(self, key):
        return "{" + str(key) + "}"


class BubbleDialogueEngine:
    _REF_RE = re.compile(r"\{ref:([a-zA-Z0-9_.-]+)\}")
    _VAR_RE = re.compile(r"\{([a-zA-Z0-9_]+)\}")

    def __init__(self, file_path: Path = BUBBLES_FILE):
        self.file_path = file_path
        self._mtime: float | None = None
        self._data: dict = json.loads(json.dumps(DEFAULT_BUBBLES_CONFIG))
        self._last_idx: dict[str, int] = {}
        self._ensure_loaded()

    def _merge_with_default(self, loaded: dict) -> dict:
        merged = json.loads(json.dumps(DEFAULT_BUBBLES_CONFIG))
        for k in ("settings", "refs", "scenes"):
            if isinstance(loaded.get(k), dict):
                merged[k].update(loaded[k])
        if isinstance(loaded.get("time_periods"), list) and loaded["time_periods"]:
            merged["time_periods"] = loaded["time_periods"]
        return merged

    def _ensure_loaded(self):
        try:
            if not self.file_path.exists():
                self.file_path.write_text(
                    json.dumps(DEFAULT_BUBBLES_CONFIG, ensure_ascii=False, indent=2),
                    encoding="utf-8",
                )
                self._data = json.loads(json.dumps(DEFAULT_BUBBLES_CONFIG))
                self._mtime = self.file_path.stat().st_mtime
                return
            mtime = self.file_path.stat().st_mtime
            if self._mtime is None or mtime != self._mtime:
                self._mtime = mtime
                raw = json.loads(self.file_path.read_text(encoding="utf-8"))
                if isinstance(raw, dict):
                    self._data = self._merge_with_default(raw)
                else:
                    raise ValueError("根节点必须是 JSON 对象")
        except Exception as e:
            self._data = json.loads(json.dumps(DEFAULT_BUBBLES_CONFIG))
            write_log(f"bubbles.json 热加载失败，已回退内置默认语录: {e}")

    def get_setting(self, key: str, default):
        self._ensure_loaded()
        return (self._data.get("settings") or {}).get(key, default)

    def _resolve_period(self, now: datetime) -> tuple[str, str]:
        periods = self._data.get("time_periods") or DEFAULT_BUBBLES_CONFIG["time_periods"]
        h = now.hour
        for tp in periods:
            if not isinstance(tp, dict):
                continue
            try:
                s = int(tp.get("start_hour", 0))
                e = int(tp.get("end_hour", 24))
            except Exception:
                continue
            pid = str(tp.get("id") or "morning")
            label = str(tp.get("label") or "白天")
            if s == e:
                return pid, label
            if s < e:
                if s <= h < e:
                    return pid, label
            else:
                if h >= s or h < e:
                    return pid, label
        return "morning", "上午"

    def _pick_non_repeat(self, key: str, pool: list) -> str:
        if not pool:
            return ""
        if len(pool) == 1:
            return str(pool[0])
        prev = self._last_idx.get(key)
        cands = [i for i in range(len(pool)) if i != prev]
        idx = random.choice(cands)
        self._last_idx[key] = idx
        return str(pool[idx])

    def _expand_refs(self, text: str, refs: dict, period_greeting: str) -> str:
        out = text
        for _ in range(2):
            if "{period_greeting}" in out:
                out = out.replace("{period_greeting}", period_greeting)

            def _rep_ref(m: re.Match) -> str:
                rkey = m.group(1)
                val = refs.get(rkey)
                if isinstance(val, list) and val:
                    return str(random.choice(val))
                if isinstance(val, str):
                    return val
                return m.group(0)

            nxt = self._REF_RE.sub(_rep_ref, out)
            if nxt == out and "{period_greeting}" not in nxt:
                break
            out = nxt
        return out

    def render(self, scene: str, **ctx) -> str:
        self._ensure_loaded()
        scenes = self._data.get("scenes") or {}
        pool = scenes.get(scene)
        if not pool:
            pool = (DEFAULT_BUBBLES_CONFIG["scenes"]).get(scene) or []
        if isinstance(pool, str):
            pool = [pool]
        if not pool:
            return ""

        tmpl = self._pick_non_repeat(scene, list(pool))
        now = datetime.now()
        period_id, period_label = self._resolve_period(now)

        refs = self._data.get("refs") or {}
        pg_map = refs.get("period_greeting") or (DEFAULT_BUBBLES_CONFIG["refs"]["period_greeting"])
        pg_pool = pg_map.get(period_id) if isinstance(pg_map, dict) else None
        if not pg_pool and isinstance(pg_map, dict) and pg_map:
            pg_pool = next(iter(pg_map.values()))
        period_greeting = self._pick_non_repeat(f"pg_{period_id}", list(pg_pool)) if isinstance(pg_pool, list) and pg_pool else ""

        full_ctx = _SafeDict({
            "time": now.strftime("%H:%M"),
            "hour": now.hour,
            "period": period_label,
            "period_id": period_id,
            "period_greeting": period_greeting,
        })
        full_ctx.update(ctx)

        expanded = self._expand_refs(tmpl, refs, period_greeting)
        return self._VAR_RE.sub(
            lambda m: str(full_ctx[m.group(1)]) if m.group(1) in full_ctx else m.group(0),
            expanded,
        )


# ================= 2.5 猫耳梦境思考气泡（透明度同步） =================
class DreamBubble(QWidget):
    THEMES = {
        "normal": QColor(167, 139, 250, 70),
        "warn": QColor(245, 158, 11, 120),
        "danger": QColor(248, 113, 113, 135),
        "celebrate": QColor(52, 211, 153, 115),
    }

    def __init__(self):
        super().__init__(None, Qt.Tool | Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.WindowTransparentForInput)
        self.setAttribute(Qt.WA_TranslucentBackground, True)
        self._theme_key = "charcoal"
        self._text = ""
        self._lines: list[str] = []
        self._items: list[dict] = []
        self._measured_items: list[tuple[dict, float, str, float]] = []
        self._single_accent: QColor | None = None
        self._theme = "normal"
        self._above = True
        self._opacity = 0.0
        self._target_opacity = 0.92
        self._float_y = 0.0
        self._phase = 0.0
        self._state = "hidden"
        self._hold_ticks = 0
        self._hovered = False
        self._queue: list[dict] = []
        self._base_pos = QPoint(0, 0)
        self._box_w = 160.0
        self._box_h = 44.0
        self._font = QFont("Microsoft YaHei UI")
        self._font.setPointSizeF(8.5)
        self._font_tag = QFont("Microsoft YaHei UI", 8)
        self._font_tag.setBold(True)
        self._font_val = _make_mono_font(9.2, bold=True)
        self._font_delta = _make_mono_font(8.0, bold=True)

        self._timer = QTimer(self)
        self._timer.timeout.connect(self._tick)

    def set_theme(self, theme_key: str):
        self._theme_key = theme_key if theme_key in UI_THEMES else "charcoal"
        self.update()

    def set_target_opacity(self, alpha: float):
        self._target_opacity = max(0.3, min(1.0, float(alpha)))
        if self._state == "hold":
            self._opacity = self._target_opacity
            self.setWindowOpacity(self._opacity)

    def dismiss(self):
        self._timer.stop()
        self._queue.clear()
        self._state = "hidden"
        self._hovered = False
        self._opacity = 0.0
        self._hold_ticks = 0
        self.setWindowOpacity(0.0)
        self.hide()

    def popup(
        self,
        text: str,
        card_global_rect: QRectF,
        theme: str = "normal",
        hold_sec: float = 4.6,
        target_opacity: float = 0.92,
        items: list[dict] | None = None,
        priority: str = "auto",
    ):
        if priority != "manual" and self._state != "hidden":
            if len(self._queue) < 3:
                self._queue.append({
                    "text": text,
                    "card_global_rect": QRectF(card_global_rect),
                    "theme": theme,
                    "hold_sec": hold_sec,
                    "target_opacity": target_opacity,
                    "items": list(items) if items is not None else None,
                })
            return

        self._text = text or ""
        self._items = list(items or [])
        self._theme = theme if theme in self.THEMES else "normal"
        self._single_accent = None

        self._target_opacity = max(0.3, min(1.0, float(target_opacity)))
        if self._items:
            auto_sec = min(5.2, 3.2 + len(self._items) * 0.45)
            eff_sec = min(5.2, max(float(hold_sec), auto_sec))
        else:
            eff_sec = min(5.2, float(hold_sec))
        self._hold_ticks = int(eff_sec * 60)
        self._hovered = False

        fm_tag = QFontMetricsF(self._font_tag)
        fm_val = QFontMetricsF(self._font_val)
        fm_delta = QFontMetricsF(self._font_delta)
        measured: list[tuple[dict, float, str, float]] = []
        items_w = 0.0
        for item in self._items:
            tag = str(item.get("tag", ""))
            val = str(item.get("val", ""))
            delta = str(item.get("delta") or "").strip()
            tag_w = 13.0 + fm_tag.horizontalAdvance(tag)
            val_w = fm_val.horizontalAdvance(val)
            delta_w = fm_delta.horizontalAdvance(delta) if delta else 0.0
            row_w = tag_w + 16.0 + val_w + ((6.0 + delta_w) if delta else 0.0)
            items_w = max(items_w, row_w)
            measured.append((item, tag_w, delta, delta_w))
        self._measured_items = measured

        fm_msg = QFontMetricsF(self._font)
        star_indent = 19.0
        max_text_w = (max(252.0, min(296.0, items_w)) if self._items else 262.0) - star_indent
        if self._text:
            self._lines = self._wrap_text(self._text, fm_msg, max_text_w)
            text_w = max(fm_msg.horizontalAdvance(line) for line in self._lines) + star_indent
        else:
            self._lines = []
            text_w = 0.0

        content_w = max(text_w, items_w)
        self._box_w = max(164.0, content_w + 28.0)

        content_h = 0.0
        if self._measured_items:
            n_it = len(self._measured_items)
            content_h += n_it * 21.0 + (n_it - 1) * 3.0
            if self._lines:
                content_h += 12.0 if n_it > 1 else 6.0
        if self._lines:
            line_h = fm_msg.height()
            content_h += len(self._lines) * line_h + (len(self._lines) - 1) * 3.0
        self._box_h = max(38.0, math.ceil(content_h + 20.0))

        ear_h = 13
        tail_h = 24
        pad = 10

        total_w = int(math.ceil(self._box_w)) + pad * 2
        total_h = int(math.ceil(self._box_h)) + ear_h + tail_h + pad * 2
        self.resize(total_w, total_h)

        screen = QApplication.primaryScreen().availableGeometry()
        self._above = (card_global_rect.top() - total_h - 4) >= screen.top()

        bx = int(card_global_rect.left() - 4)
        bx = max(screen.left() + 8, min(screen.right() - total_w - 8, bx))
        if self._above:
            by = int(card_global_rect.top() - total_h + 6)
        else:
            by = int(card_global_rect.bottom() - 4)

        self._base_pos = QPoint(bx, by)
        self._opacity = 0.0
        self._float_y = 8.0 if self._above else -8.0
        self._state = "fadein"
        self.setWindowOpacity(0.0)
        self.move(self._base_pos + QPoint(0, int(self._float_y)))
        self.show()
        if not self._timer.isActive():
            self._timer.start(16)

    def _wrap_text(self, text: str, fm, max_w: float) -> list[str]:
        lines = []
        for para in text.split("\n"):
            cur = ""
            for ch in para:
                if fm.horizontalAdvance(cur + ch) > max_w and cur:
                    lines.append(cur)
                    cur = ch
                else:
                    cur += ch
            if cur:
                lines.append(cur)
        return lines or [""]

    def _tick(self):
        hovered = self.isVisible() and self.geometry().contains(QCursor.pos())
        self._hovered = hovered
        self._phase = (self._phase + 0.065) % (math.pi * 2)
        if self._state == "fadein":
            self._opacity = min(self._target_opacity, self._opacity + 0.08 * self._target_opacity)
            self._float_y *= 0.82
            if self._opacity >= self._target_opacity - 0.005:
                self._opacity = self._target_opacity
                self._state = "hold"
        elif self._state == "hold":
            if self._opacity < self._target_opacity - 0.005:
                self._opacity = min(self._target_opacity, self._opacity + 0.12 * self._target_opacity)
            else:
                self._opacity = self._target_opacity
            self._float_y = math.sin(self._phase) * 2.5
            if hovered:
                self._hold_ticks = max(self._hold_ticks, 48)
            else:
                self._hold_ticks -= 1
                if self._hold_ticks <= 0:
                    self._state = "fadeout"
        elif self._state == "fadeout":
            if hovered:
                self._state = "hold"
                self._opacity = min(self._target_opacity, self._opacity + 0.12 * self._target_opacity)
                self._float_y = math.sin(self._phase) * 2.5
                self._hold_ticks = max(self._hold_ticks, 48)
            else:
                self._opacity = max(0.0, self._opacity - 0.055 * self._target_opacity)
                self._float_y += (-0.5 if self._above else 0.5)
                if self._opacity <= 0.005:
                    self._state = "hidden"
                    self._hovered = False
                    if self._queue:
                        nxt = self._queue.pop(0)
                        self.popup(
                            nxt["text"],
                            nxt["card_global_rect"],
                            theme=nxt["theme"],
                            hold_sec=nxt["hold_sec"],
                            target_opacity=nxt["target_opacity"],
                            items=nxt["items"],
                            priority="auto",
                        )
                        return
                    self._timer.stop()
                    self.hide()
                    return

        self.setWindowOpacity(self._opacity)
        self.move(self._base_pos + QPoint(0, int(round(self._float_y))))
        self.update()

    def _build_cat_bubble_path(self, box: QRectF) -> QPainterPath:
        r = 14.0
        x1, y1, x2, y2 = box.left(), box.top(), box.right(), box.bottom()
        path = QPainterPath()
        ear_l1, ear_l_tip, ear_l2 = x1 + 22, x1 + 30, x1 + 42
        ear_r1, ear_r_tip, ear_r2 = x2 - 42, x2 - 30, x2 - 22

        path.moveTo(x1 + r, y1)
        path.lineTo(ear_l1, y1)
        path.quadTo(ear_l_tip - 3, y1 - 12, ear_l_tip, y1 - 11.5)
        path.quadTo(ear_l_tip + 4, y1 - 11, ear_l2, y1)

        path.lineTo(ear_r1, y1)
        path.quadTo(ear_r_tip - 4, y1 - 11, ear_r_tip, y1 - 11.5)
        path.quadTo(ear_r_tip + 3, y1 - 12, ear_r2, y1)

        path.lineTo(x2 - r, y1)
        path.quadTo(x2, y1, x2, y1 + r)
        path.lineTo(x2, y2 - r)
        path.quadTo(x2, y2, x2 - r, y2)
        path.lineTo(x1 + r, y2)
        path.quadTo(x1, y2, x1, y2 - r)
        path.lineTo(x1, y1 + r)
        path.quadTo(x1, y1, x1 + r, y1)
        path.closeSubpath()
        return path

    def paintEvent(self, _event):
        if self._state == "hidden":
            return
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing, True)
        p.setRenderHint(QPainter.TextAntialiasing, True)
        t = get_theme(self._theme_key)

        border_map = {
            "normal": t["bubble_border"],
            "warn": t["bubble_warn"],
            "danger": t["bubble_danger"],
            "celebrate": t["bubble_celebrate"],
        }
        border_col = QColor(*border_map.get(self._theme, t["bubble_border"]))
        if self._hovered:
            border_col.setAlpha(min(220, border_col.alpha() + 35))

        pad = 10.0
        ear_h = 13.0
        tail_h = 24.0
        box_top = pad + ear_h if self._above else pad + tail_h
        box = QRectF(pad, box_top, self._box_w, self._box_h)
        bubble_path = self._build_cat_bubble_path(box)

        # 柔和中性阴影
        for offset, alpha in ((2.0, 22), (1.0, 36)):
            p.save()
            p.translate(0.0, offset)
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(0, 0, 0, alpha))
            p.drawPath(bubble_path)
            p.restore()

        bg = QLinearGradient(box.topLeft(), box.bottomRight())
        bg.setColorAt(0.0, QColor(*t["bubble_bg_start"]))
        bg.setColorAt(1.0, QColor(*t["bubble_bg_end"]))
        p.setPen(QPen(border_col, 1.0))
        p.setBrush(QBrush(bg))
        p.drawPath(bubble_path)

        ear_alpha = 165 if self._hovered else 132
        for tip_x in (box.left() + 30, box.right() - 30):
            inner_ear = QPainterPath()
            inner_ear.moveTo(tip_x, box.top() - 7.0)
            inner_ear.lineTo(tip_x - 4.0, box.top() - 1.2)
            inner_ear.lineTo(tip_x + 4.0, box.top() - 1.2)
            inner_ear.closeSubpath()
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(244, 114, 182, ear_alpha))
            p.drawPath(inner_ear)

        anchor_x = box.left() + 32.0
        if self._above:
            dots = [
                (anchor_x + 5, box.bottom() + 6, 4.4),
                (anchor_x + 1, box.bottom() + 14, 3.0),
                (anchor_x - 3, box.bottom() + 20, 1.9),
            ]
        else:
            dots = [
                (anchor_x + 5, box.top() - 14, 4.4),
                (anchor_x + 1, box.top() - 22, 3.0),
                (anchor_x - 3, box.top() - 28, 1.9),
            ]
        for idx, (dx, dy, dr) in enumerate(dots):
            tw = 0.8 + 0.2 * math.sin(self._phase * 1.1 - idx * 0.8)
            dot_bd = QColor(border_col)
            dot_bd.setAlpha(int(min(180, border_col.alpha() + 30) * tw))
            dot_fill = QColor(*t["bubble_dot_fill"])
            dot_fill.setAlpha(int(dot_fill.alpha() * tw))
            p.setPen(QPen(dot_bd, 1.0))
            p.setBrush(dot_fill)
            p.drawEllipse(QPointF(dx, dy), dr, dr)

        left_x = box.left() + 14.0
        right_x = box.right() - 14.0
        y = box.top() + 10.0

        if self._measured_items:
            n_it = len(self._measured_items)
            for idx, (item, tag_w, delta_txt, delta_w) in enumerate(self._measured_items):
                c = QColor(item.get("color", t["sources"]["gemini"]))
                if not c.isValid():
                    c = QColor(t["sources"]["gemini"])

                p.setPen(Qt.NoPen)
                p.setBrush(c)
                p.drawEllipse(QPointF(left_x + 3.0, y + 10.5), 3.0, 3.0)

                p.setFont(self._font_tag)
                p.setPen(QColor(t["text_primary"]))
                p.drawText(
                    QRectF(left_x + 13.0, y, tag_w - 13.0 + 4.0, 21.0),
                    Qt.AlignVCenter | Qt.AlignLeft,
                    str(item.get("tag", "")),
                )

                val_txt = str(item.get("val", ""))
                val_col = QColor(item.get("val_color", t["text_primary"]))
                if delta_txt:
                    p.setFont(self._font_delta)
                    p.setPen(QColor(item.get("delta_color", t["bubble_delta"])))
                    p.drawText(
                        QRectF(right_x - delta_w, y, delta_w, 21.0),
                        Qt.AlignVCenter | Qt.AlignRight,
                        delta_txt,
                    )
                    val_right = right_x - delta_w - 6.0
                else:
                    val_right = right_x

                p.setFont(self._font_val)
                p.setPen(val_col)
                p.drawText(
                    QRectF(left_x + tag_w + 8.0, y, max(10.0, val_right - (left_x + tag_w + 8.0)), 21.0),
                    Qt.AlignVCenter | Qt.AlignRight,
                    val_txt,
                )
                y += 21.0 + (3.0 if idx < n_it - 1 else 0.0)

            if self._lines:
                if n_it > 1:
                    y += 6.0
                    p.setPen(QPen(QColor(*t["divider"]), 1.0))
                    p.drawLine(QPointF(left_x, y), QPointF(right_x, y))
                    y += 6.0
                else:
                    y += 6.0

        if self._lines:
            p.setFont(self._font)
            fm_msg = QFontMetricsF(self._font)
            line_h = fm_msg.height()
            _draw_gemini_star(p, left_x + 6.5, y + line_h / 2.0, 6.5, 0.25)
            p.setPen(QColor(t["text_primary"]))
            for idx, line in enumerate(self._lines):
                p.drawText(
                    QRectF(left_x + 19.0, y, box.width() - 28.0 - 19.0, line_h),
                    Qt.AlignVCenter | Qt.AlignLeft,
                    line,
                )
                y += line_h + (3.0 if idx < len(self._lines) - 1 else 0.0)


# ================= 3. 结构化分区悬停详情浮窗（双子卡防串行 + 胶囊模型分组） =================
class CosmicTooltip(QWidget):
    TIP_W = 388

    def __init__(self):
        super().__init__(None, Qt.Tool | Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.WindowTransparentForInput)
        self.setAttribute(Qt.WA_TranslucentBackground, True)
        self._theme_key = "charcoal"
        self._payload: dict = {}
        self._font_title = QFont("Microsoft YaHei UI", 10)
        self._font_title.setBold(True)
        self._font_sub = QFont("Microsoft YaHei UI")
        self._font_sub.setPointSizeF(8.5)
        self._font_sub.setBold(True)
        self._font_val = _make_mono_font(15.5, bold=True)
        self._font_mono = _make_mono_font(8.3, bold=False)
        self._font_mono_bold = _make_mono_font(8.5, bold=True)
        self._font_mono_sm = _make_mono_font(7.6, bold=False)
        self._font_body = QFont("Microsoft YaHei UI")
        self._font_body.setPointSizeF(8.5)
        self._font_pill = QFont("Microsoft YaHei UI", 8)
        self._font_small = QFont("Microsoft YaHei UI")
        self._font_small.setPointSizeF(7.5)

    def _layout_pills(self, items: list[dict], max_w: float) -> list[list[tuple[dict, float]]]:
        fm_p = QFontMetricsF(self._font_pill)
        rows: list[list[tuple[dict, float]]] = []
        cur_row: list[tuple[dict, float]] = []
        cur_x = 0.0
        gap = 6.0
        for item in items:
            name = item.get("name", "")
            depth = item.get("depth", "")
            txt = f"{name}  {depth}" if depth else name
            pw = min(max_w, fm_p.horizontalAdvance(txt) + 14.0)
            if cur_row and cur_x + pw > max_w:
                rows.append(cur_row)
                cur_row = []
                cur_x = 0.0
            cur_row.append((item, pw))
            cur_x += pw + gap
        if cur_row:
            rows.append(cur_row)
        return rows

    def _cards_rows_with_heights(self, cards: list[dict]) -> list[tuple[list[dict], float]]:
        rows: list[tuple[list[dict], float]] = []
        for i in range(0, len(cards), 2):
            chunk = cards[i:i + 2]
            has_qty = any((c.get("qty") or "").strip() not in ("", "—") for c in chunk)
            ch = 92.0 if has_qty else 78.0
            rows.append((chunk, ch))
        return rows

    def _measure_height(self) -> float:
        inner_w = self.TIP_W - 28.0
        cards = self._payload.get("cards") or []
        chan_rows = self._payload.get("channels") or []
        usage_rows = self._payload.get("usageDetails") or []
        groups = self._payload.get("modelGroups") or []
        foot = self._payload.get("foot", "")

        h = 14.0  # top pad
        h += 30.0  # header (22.0 + 8.0)

        if cards:
            card_rows = self._cards_rows_with_heights(cards)
            for r_idx, (_, ch) in enumerate(card_rows):
                h += ch
                if r_idx < len(card_rows) - 1:
                    h += 8.0
            if chan_rows or usage_rows or groups or foot:
                h += 10.0

        if chan_rows:
            h += len(chan_rows) * 26.0
            if usage_rows or groups or foot:
                h += 6.0

        if usage_rows:
            h += 12.0  # divider top 2.0 + bottom 10.0
            h += 22.0  # section title
            h += len(usage_rows) * 40.0 + max(0, len(usage_rows) - 1) * 4.0
            if groups or foot:
                h += 8.0

        if groups:
            h += 12.0  # divider top 2.0 + bottom 10.0
            for g_idx, g in enumerate(groups):
                h += 22.0  # group title
                pill_rows = self._layout_pills(g.get("items") or [], inner_w)
                h += len(pill_rows) * 27.0
                if g_idx < len(groups) - 1:
                    h += 6.0

        if foot:
            h += 8.0 + 16.0

        h += 14.0  # bottom pad
        return h

    def set_theme(self, theme_key: str):
        self._theme_key = theme_key if theme_key in UI_THEMES else "charcoal"
        self.update()

    def set_payload_and_show(self, payload: dict, anchor_rect: QRectF):
        self._payload = payload or {}
        h = self._measure_height()
        self.resize(int(self.TIP_W + 12), int(math.ceil(h) + 12))

        screen = QApplication.primaryScreen().availableGeometry()
        x = int(anchor_rect.left())
        y = int(anchor_rect.bottom() + 6)
        if x + self.width() > screen.right() - 8:
            x = screen.right() - self.width() - 8
        if y + self.height() > screen.bottom() - 8:
            y = int(anchor_rect.top() - self.height() - 6)
        self.move(max(8, x), max(8, y))
        self.show()
        self.update()

    def paintEvent(self, _event):
        if not self._payload:
            return
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing, True)
        p.setRenderHint(QPainter.TextAntialiasing, True)
        t = get_theme(self._theme_key)

        rect = QRectF(6, 6, self.width() - 12, self.height() - 12)
        for i, alpha in ((3, 20), (2, 34), (1, 50)):
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(0, 0, 0, alpha))
            p.drawRoundedRect(rect.adjusted(-i, -i + 1, i, i + 2), 14 + i, 14 + i)

        bg = QLinearGradient(rect.topLeft(), rect.bottomRight())
        c0 = QColor(t["bg_start"])
        c1 = QColor(t["bg_end"])
        c0.setAlpha(t["bg_alpha"])
        c1.setAlpha(t["bg_alpha"])
        bg.setColorAt(0.0, c0)
        bg.setColorAt(1.0, c1)
        p.setBrush(QBrush(bg))
        p.setPen(QPen(QColor(*t["border"]), 1.0))
        p.drawRoundedRect(rect, 14, 14)

        left = rect.left() + 14.0
        right = rect.right() - 14.0
        inner_w = right - left
        y = rect.top() + 14.0

        # 标题 + 来源色圆点 + 等级徽标
        dot_col_hex = self._payload.get("dotColor")
        if dot_col_hex:
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(dot_col_hex))
            p.drawEllipse(QPointF(left + 3.0, y + 11.0), 3.0, 3.0)
            head_x = left + 12.0
        else:
            _draw_gemini_star(p, left + 6.0, y + 11.0, 6.0, 0.25)
            head_x = left + 16.0

        p.setFont(self._font_title)
        p.setPen(QColor(t["text_primary"]))
        p.drawText(QRectF(head_x, y, inner_w * 0.65, 22), Qt.AlignVCenter | Qt.AlignLeft, self._payload.get("head", ""))

        sub = self._payload.get("sub", "")
        if sub:
            p.setFont(self._font_sub)
            sub_col = QColor(self._payload.get("subColor", t["text_secondary"]))
            sub_dot = self._payload.get("subDotColor")
            if sub_dot:
                fm_sub = QFontMetricsF(self._font_sub)
                sw = fm_sub.horizontalAdvance(sub)
                p.setPen(Qt.NoPen)
                p.setBrush(QColor(sub_dot))
                p.drawEllipse(QPointF(right - sw - 8.5, y + 11.0), 2.8, 2.8)
            p.setPen(sub_col)
            p.drawText(QRectF(left + inner_w * 0.48, y, inner_w * 0.52, 22), Qt.AlignVCenter | Qt.AlignRight, sub)
        y += 30.0

        cards = self._payload.get("cards") or []
        chan_rows = self._payload.get("channels") or []
        usage_rows = self._payload.get("usageDetails") or []
        groups = self._payload.get("modelGroups") or []
        foot = self._payload.get("foot", "")

        # 左右独立双子卡（5h vs 每周）
        if cards:
            gap = 8.0
            cw = (inner_w - gap) / 2.0
            fm_s = QFontMetricsF(self._font_small)
            fm_m = QFontMetricsF(self._font_mono)
            card_rows = self._cards_rows_with_heights(cards)
            for r_idx, (chunk, ch) in enumerate(card_rows):
                for col, c in enumerate(chunk):
                    cx = left + col * (cw + gap)
                    cy = y
                    box = QRectF(cx, cy, cw, ch)
                    p.setPen(QPen(QColor(*t["subcard_border"]), 1.0))
                    p.setBrush(QColor(t["subcard"]))
                    p.drawRoundedRect(box, 10, 10)

                    p.setFont(self._font_small)
                    p.setPen(QColor(t["text_secondary"]))
                    title_txt = fm_s.elidedText(c.get("title", ""), Qt.ElideRight, cw - 20)
                    p.drawText(QRectF(cx + 10, cy + 7, cw - 20, 16), Qt.AlignVCenter | Qt.AlignLeft, title_txt)

                    p.setFont(self._font_val)
                    p.setPen(QColor(c.get("color", t["text_primary"])))
                    p.drawText(QRectF(cx + 10, cy + 24, cw - 20, 28), Qt.AlignVCenter | Qt.AlignLeft, c.get("pct", ""))

                    qty_txt = (c.get("qty") or "").strip()
                    if qty_txt and qty_txt != "—":
                        if fm_m.horizontalAdvance(qty_txt) <= cw - 20:
                            p.setFont(self._font_mono)
                            disp_qty = qty_txt
                        else:
                            p.setFont(self._font_mono_sm)
                            disp_qty = QFontMetricsF(self._font_mono_sm).elidedText(qty_txt, Qt.ElideRight, cw - 20)
                        p.setPen(QColor(t["text_primary"]))
                        p.drawText(QRectF(cx + 10, cy + 54, cw - 20, 16), Qt.AlignVCenter | Qt.AlignLeft, disp_qty)

                        p.setFont(self._font_small)
                        p.setPen(QColor(t["text_secondary"]))
                        rst_txt = fm_s.elidedText(c.get("reset", ""), Qt.ElideRight, cw - 20)
                        p.drawText(QRectF(cx + 10, cy + 72, cw - 20, 14), Qt.AlignVCenter | Qt.AlignLeft, rst_txt)
                    else:
                        p.setFont(self._font_small)
                        p.setPen(QColor(t["text_secondary"]))
                        rst_txt = fm_s.elidedText(c.get("reset", ""), Qt.ElideRight, cw - 20)
                        p.drawText(QRectF(cx + 10, cy + 58, cw - 20, 16), Qt.AlignVCenter | Qt.AlignLeft, rst_txt)

                y += ch
                if r_idx < len(card_rows) - 1:
                    y += gap
            if chan_rows or usage_rows or groups or foot:
                y += 10.0

        # 通道总览行（星核悬停专用）
        if chan_rows:
            for ch_item in chan_rows:
                dot_hex = ch_item.get("dotColor")
                if dot_hex:
                    p.setPen(Qt.NoPen)
                    p.setBrush(QColor(dot_hex))
                    p.drawEllipse(QPointF(left + 3.0, y + 11.0), 3.0, 3.0)
                    name_x = left + 12.0
                else:
                    name_x = left
                p.setFont(self._font_body)
                p.setPen(QColor(t["text_primary"]))
                p.drawText(QRectF(name_x, y, inner_w * 0.45, 22), Qt.AlignVCenter | Qt.AlignLeft, ch_item.get("name", ""))
                p.setFont(self._font_mono)
                p.setPen(QColor(ch_item.get("color", t["text_secondary"])))
                p.drawText(QRectF(left + inner_w * 0.36, y, inner_w * 0.64, 22), Qt.AlignVCenter | Qt.AlignRight, ch_item.get("status", ""))
                y += 26.0
            if usage_rows or groups or foot:
                y += 6.0

        # 按模型拆分的调用明细（AI Studio 专用）
        if usage_rows:
            y += 2.0
            p.setPen(QPen(QColor(*t["divider"]), 1.0))
            p.drawLine(QPointF(left, y), QPointF(right, y))
            y += 10.0

            p.setFont(self._font_sub)
            p.setPen(QColor(t["text_secondary"]))
            p.drawText(QRectF(left, y, inner_w, 18), Qt.AlignVCenter | Qt.AlignLeft, "按模型调用明细")
            y += 22.0

            fm_sub = QFontMetricsF(self._font_sub)
            fm_mono_b = QFontMetricsF(self._font_mono_bold)
            fm_ms = QFontMetricsF(self._font_mono_sm)
            for u_idx, u in enumerate(usage_rows):
                row_box = QRectF(left, y, inner_w, 40.0)
                p.setPen(QPen(QColor(*t["subcard_border"]), 1.0))
                p.setBrush(QColor(t["subcard"]))
                p.drawRoundedRect(row_box, 8.0, 8.0)

                pct_txt = f"{float(u.get('pct', 0)):.1f}%"
                pct_w = max(46.0, fm_mono_b.horizontalAdvance(pct_txt) + 6.0)
                p.setFont(self._font_mono_bold)
                p.setPen(QColor(u.get("color", t["ok"])))
                p.drawText(QRectF(left + inner_w - 10.0 - pct_w, y + 5.0, pct_w, 15.0), Qt.AlignVCenter | Qt.AlignRight, pct_txt)

                name_max_w = inner_w - 20.0 - pct_w - 8.0
                name_txt = fm_sub.elidedText(u.get("name", "模型"), Qt.ElideRight, name_max_w)
                p.setFont(self._font_sub)
                p.setPen(QColor(t["text_primary"]))
                p.drawText(QRectF(left + 10.0, y + 5.0, name_max_w, 15.0), Qt.AlignVCenter | Qt.AlignLeft, name_txt)

                p.setFont(self._font_mono_sm)
                p.setPen(QColor(t["text_secondary"]))
                det_txt = fm_ms.elidedText(u.get("detail", ""), Qt.ElideRight, inner_w - 20.0)
                p.drawText(QRectF(left + 10.0, y + 21.0, inner_w - 20.0, 14.0), Qt.AlignVCenter | Qt.AlignLeft, det_txt)

                y += 40.0
                if u_idx < len(usage_rows) - 1:
                    y += 4.0
            if groups or foot:
                y += 8.0

        # 分组模型标签列表
        if groups:
            y += 2.0
            p.setPen(QPen(QColor(*t["divider"]), 1.0))
            p.drawLine(QPointF(left, y), QPointF(right, y))
            y += 10.0

            fm_p = QFontMetricsF(self._font_pill)
            for g_idx, g in enumerate(groups):
                locked = bool(g.get("locked"))
                p.setFont(self._font_sub)
                if locked:
                    _draw_lock_icon(p, left, y + 3.0, 12.0, QColor(t["text_muted"]))
                    p.setPen(QColor(t["text_muted"]))
                    p.drawText(QRectF(left + 17.0, y, inner_w - 17.0, 18), Qt.AlignVCenter | Qt.AlignLeft, g.get("group", ""))
                else:
                    p.setPen(QColor(t["text_secondary"]))
                    p.drawText(QRectF(left, y, inner_w, 18), Qt.AlignVCenter | Qt.AlignLeft, g.get("group", ""))
                y += 22.0

                pill_rows = self._layout_pills(g.get("items") or [], inner_w)
                for prow in pill_rows:
                    px = left
                    for item, pw in prow:
                        pr = QRectF(px, y, pw, 22.0)
                        if locked:
                            p.setPen(QPen(QColor(*t["tooltip_lock_bd"]), 1.0))
                            p.setBrush(QColor(*t["tooltip_lock_bg"]))
                        else:
                            p.setPen(QPen(QColor(*t["tooltip_pill_bd"]), 1.0))
                            p.setBrush(QColor(*t["tooltip_pill_bg"]))
                        p.drawRoundedRect(pr, 6.0, 6.0)

                        p.setFont(self._font_pill)
                        name = item.get("name", "")
                        depth = item.get("depth", "")
                        p.setPen(QColor(t["text_muted"]) if locked else QColor(t["text_primary"]))
                        p.drawText(QRectF(px + 7, y, pw - 14, 22), Qt.AlignVCenter | Qt.AlignLeft, name)
                        if depth:
                            nw = fm_p.horizontalAdvance(name + "  ")
                            p.setPen(QColor(t["text_muted"]) if locked else QColor(t["text_secondary"]))
                            p.drawText(QRectF(px + 7 + nw, y, max(0.0, pw - 14 - nw), 22), Qt.AlignVCenter | Qt.AlignLeft, depth)
                        px += pw + 6.0
                    y += 27.0
                if g_idx < len(groups) - 1:
                    y += 6.0

        if foot:
            p.setPen(QPen(QColor(*t["divider"]), 1.0))
            p.drawLine(QPointF(left, y), QPointF(right, y))
            y += 8.0
            p.setFont(self._font_small)
            p.setPen(QColor(t["text_secondary"]))
            p.drawText(QRectF(left, y, inner_w, 16), Qt.AlignVCenter | Qt.AlignLeft, foot)


# ================= 4. 偏好设置浮窗 =================
class _StatusLine(QWidget):
    def __init__(self, text: str = "", color: str = "#7c8391", parent=None):
        super().__init__(parent)
        self._dot_color = QColor(color)
        self._text_color = QColor(color)
        self._text = text
        self._font = QFont("Microsoft YaHei UI")
        self._font.setPointSizeF(8.3)
        self._font.setBold(True)
        self.setFixedHeight(20)

    def set_status(self, color: str, text: str):
        self._dot_color = QColor(color)
        self._text_color = QColor(color)
        self._text = text
        fm = QFontMetricsF(self._font)
        self.setMinimumWidth(int(math.ceil(12.0 + fm.horizontalAdvance(text) + 4.0)))
        self.update()

    def paintEvent(self, _event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing, True)
        p.setRenderHint(QPainter.TextAntialiasing, True)
        cy = self.height() / 2.0
        p.setPen(Qt.NoPen)
        p.setBrush(self._dot_color)
        p.drawEllipse(QPointF(3.5, cy), 3.0, 3.0)
        p.setFont(self._font)
        p.setPen(self._text_color)
        p.drawText(QRectF(11.0, 0.0, max(0.0, self.width() - 11.0), float(self.height())), Qt.AlignVCenter | Qt.AlignLeft, self._text)


class CosmicSettingsWindow(QWidget):
    def __init__(self, owner: "GeminiQuotaWidget"):
        super().__init__(None, Qt.Tool | Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint)
        self.owner = owner
        self.setAttribute(Qt.WA_TranslucentBackground, True)
        self.setFixedWidth(426)
        self._theme_key = "charcoal"
        self._drag_offset: QPoint | None = None
        self._freq_buttons: dict[int, QPushButton] = {}
        self._studio_iv_buttons: dict[int, QPushButton] = {}
        self._theme_buttons: dict[str, QPushButton] = {}
        self._build_ui()

    def _make_card(self) -> tuple[QFrame, QVBoxLayout]:
        card = QFrame()
        card.setObjectName("subCard")
        lay = QVBoxLayout(card)
        lay.setContentsMargins(14, 11, 14, 11)
        lay.setSpacing(9)
        return card, lay

    def _apply_theme_stylesheet(self, theme_key: str):
        t = get_theme(theme_key)
        close_hover_bg = "rgba(15, 23, 42, 0.08)" if theme_key == "light" else "rgba(255, 255, 255, 0.09)"
        self.setStyleSheet(f"""
            QFrame#subCard {{
                background: {t["settings_card_bg"]};
                border: 1px solid {t["settings_card_bd"]};
                border-radius: 10px;
            }}
            QLabel {{ color: {t["text_primary"]}; font-family: "Microsoft YaHei UI"; font-size: 9pt; background: transparent; }}
            QLabel#title {{ color: {t["text_primary"]}; font-size: 10.5pt; font-weight: bold; }}
            QLabel#sec {{ color: {t["text_primary"]}; font-size: 8.8pt; font-weight: bold; }}
            QLabel#hint {{ color: {t["text_secondary"]}; font-size: 8.2pt; }}
            QLabel#kbd {{
                background: {t["kbd_bg"]};
                color: {t["text_primary"]};
                border: 1px solid {t["kbd_bd"]};
                border-bottom: 2px solid {t["kbd_bd_b"]};
                border-radius: 5px;
                padding: 1px 6px;
                font-family: "Cascadia Mono", "Consolas", "Microsoft YaHei UI";
                font-size: 8pt;
            }}
            QPushButton#closeBtn {{
                background: transparent; color: {t["text_secondary"]}; border: none; font-size: 13pt; border-radius: 7px;
            }}
            QPushButton#closeBtn:hover {{ background: {close_hover_bg}; color: {t["text_primary"]}; }}
            QPushButton#pillBtn {{
                background: {t["pill_bg"]}; color: {t["text_secondary"]};
                border: 1px solid {t["pill_bd"]}; border-radius: 6px;
                padding: 6px 0px; font-family: "Microsoft YaHei UI"; font-size: 8.5pt;
            }}
            QPushButton#pillBtn:hover {{ border-color: {t["pill_hover_bd"]}; color: {t["text_primary"]}; }}
            QPushButton#pillBtn[active="true"] {{
                background: {t["pill_active_bg"]};
                color: {t["pill_active_fg"]}; border: 1px solid {t["pill_active_bg"]}; font-weight: bold;
            }}
            QPushButton#actionBtn {{
                background: {t["btn_bg"]}; color: {t["text_primary"]};
                border: 1px solid {t["btn_bd"]}; border-radius: 6px;
                padding: 5px 12px; font-family: "Microsoft YaHei UI"; font-size: 8.5pt;
            }}
            QPushButton#actionBtn:hover {{
                background: {t["btn_hover_bg"]}; border-color: {t["pill_hover_bd"]}; color: {t["text_primary"]};
            }}
            CleanCheckBox {{
                color: {t["text_primary"]}; font-family: "Microsoft YaHei UI"; font-size: 8.8pt;
            }}
            QSlider::groove:horizontal {{
                height: 5px; border-radius: 2px; background: {t["slider_track"]};
            }}
            QSlider::sub-page:horizontal {{
                height: 5px; border-radius: 2px; background: {t["slider_fill"]};
            }}
            QSlider::handle:horizontal {{
                width: 14px; height: 14px; margin: -5px 0; border-radius: 7px;
                background: {t["slider_handle"]}; border: 1px solid {t["slider_handle_bd"]};
            }}
        """)

    def set_theme(self, theme_key: str):
        self._theme_key = theme_key if theme_key in UI_THEMES else "charcoal"
        t = get_theme(self._theme_key)
        self._apply_theme_stylesheet(self._theme_key)
        self.channel_badge.set_theme(self._theme_key)
        self.chk_src_gemini.set_theme(self._theme_key, t["sources"]["gemini"])
        self.chk_src_ag_gem.set_theme(self._theme_key, t["sources"]["ag_gem"])
        self.chk_src_ag_cg.set_theme(self._theme_key, t["sources"]["ag_cg"])
        self.chk_src_studio.set_theme(self._theme_key, t["sources"]["studio"])
        for chk in (
            self.chk_warm, self.chk_topmost, self.chk_bubble_master,
            self.chk_b_change, self.chk_b_warn, self.chk_b_countdown, self.chk_b_reset, self.chk_b_idle,
        ):
            chk.set_theme(self._theme_key)
        for key, btn in self._theme_buttons.items():
            btn.setProperty("active", self._theme_key == key)
            btn.style().unpolish(btn)
            btn.style().polish(btn)
        self.update()

    def _build_ui(self):
        self._apply_theme_stylesheet(self._theme_key)

        root = QVBoxLayout(self)
        root.setContentsMargins(20, 18, 20, 20)
        root.setSpacing(10)

        top = QHBoxLayout()
        top.setSpacing(8)
        star_badge = GeminiStarBadge(14.0)
        title = QLabel("偏好设置")
        title.setObjectName("title")
        close_btn = QPushButton("×")
        close_btn.setObjectName("closeBtn")
        close_btn.setFixedSize(28, 28)
        close_btn.clicked.connect(self.hide)
        top.addWidget(star_badge)
        top.addWidget(title)
        top.addStretch()
        top.addWidget(close_btn)
        root.addLayout(top)

        # 卡片 0：显示来源开关
        c0, l0 = self._make_card()
        h0 = QHBoxLayout()
        sec0 = QLabel("显示来源")
        sec0.setObjectName("sec")
        h0_hint = QLabel("数据随目录便携存储")
        h0_hint.setObjectName("hint")
        h0.addWidget(sec0)
        h0.addStretch()
        h0.addWidget(h0_hint)
        l0.addLayout(h0)

        sgrid = QGridLayout()
        sgrid.setHorizontalSpacing(14)
        sgrid.setVerticalSpacing(7)
        t0 = get_theme(self._theme_key)
        self.chk_src_gemini = CleanCheckBox("Gemini", t0["sources"]["gemini"])
        self.chk_src_ag_gem = CleanCheckBox("反重力 · Gemini", t0["sources"]["ag_gem"])
        self.chk_src_ag_cg = CleanCheckBox("反重力 · Claude & GPT", t0["sources"]["ag_cg"])
        self.chk_src_studio = CleanCheckBox("AI Studio (API 限额)", t0["sources"]["studio"])
        for chk in (self.chk_src_gemini, self.chk_src_ag_gem, self.chk_src_ag_cg, self.chk_src_studio):
            chk.toggled.connect(self._on_sources_changed)
        sgrid.addWidget(self.chk_src_gemini, 0, 0)
        sgrid.addWidget(self.chk_src_ag_gem, 0, 1)
        sgrid.addWidget(self.chk_src_ag_cg, 1, 0)
        sgrid.addWidget(self.chk_src_studio, 1, 1)
        l0.addLayout(sgrid)
        root.addWidget(c0)

        c1, l1 = self._make_card()
        h1 = QHBoxLayout()
        h1.setSpacing(6)
        sec1 = QLabel("同步频率")
        sec1.setObjectName("sec")
        cal_btn = QPushButton("校准模型")
        cal_btn.setObjectName("actionBtn")
        cal_btn.clicked.connect(self._on_calibrate_models)
        self.channel_badge = ChannelBadge()
        h1.addWidget(sec1)
        h1.addStretch()
        h1.addWidget(cal_btn)
        h1.addWidget(self.channel_badge)
        l1.addLayout(h1)

        freq_row = QHBoxLayout()
        freq_row.setSpacing(5)
        for label, secs in REFRESH_OPTIONS:
            btn = QPushButton(label)
            btn.setObjectName("pillBtn")
            btn.setMinimumHeight(28)
            btn.clicked.connect(lambda _=False, s=secs: self._select_freq(s))
            self._freq_buttons[secs] = btn
            freq_row.addWidget(btn)
        l1.addLayout(freq_row)

        studio_iv_row = QHBoxLayout()
        studio_iv_row.setSpacing(5)
        lbl_studio_iv = QLabel("AI Studio 用量")
        lbl_studio_iv.setObjectName("hint")
        studio_iv_row.addWidget(lbl_studio_iv)
        for label, mins in STUDIO_USAGE_INTERVAL_OPTIONS:
            btn = QPushButton(label)
            btn.setObjectName("pillBtn")
            btn.setMinimumHeight(28)
            btn.clicked.connect(lambda _=False, m=mins: self._select_studio_interval(m))
            self._studio_iv_buttons[mins] = btn
            studio_iv_row.addWidget(btn, 1)
        l1.addLayout(studio_iv_row)

        self.chk_warm = CleanCheckBox("直连失效时保留后台浏览器（省去重启耗时）")
        self.chk_warm.toggled.connect(self._on_warm_toggled)
        l1.addWidget(self.chk_warm)

        acc_row = QHBoxLayout()
        self.lbl_login_status = _StatusLine("检测登录状态中...", "#8e95a4")
        login_btn = QPushButton("登录 / 切换账号")
        login_btn.setObjectName("actionBtn")
        login_btn.clicked.connect(self.owner.open_login_window)
        acc_row.addWidget(self.lbl_login_status, 1)
        acc_row.addWidget(login_btn)
        l1.addLayout(acc_row)
        root.addWidget(c1)

        c2, l2 = self._make_card()
        sec2 = QLabel("外观与防误触")
        sec2.setObjectName("sec")
        l2.addWidget(sec2)

        theme_row = QHBoxLayout()
        theme_row.setSpacing(5)
        lbl_theme = QLabel("外观主题")
        lbl_theme.setObjectName("hint")
        lbl_theme.setFixedWidth(84)
        theme_row.addWidget(lbl_theme)
        for label, tkey in THEME_OPTIONS:
            btn = QPushButton(label)
            btn.setObjectName("pillBtn")
            btn.setMinimumHeight(28)
            btn.clicked.connect(lambda _=False, k=tkey: self._select_theme(k))
            self._theme_buttons[tkey] = btn
            theme_row.addWidget(btn, 1)
        l2.addLayout(theme_row)

        alpha_row = QHBoxLayout()
        alpha_row.setSpacing(12)
        self.lbl_alpha = QLabel("透明度：92%")
        self.lbl_alpha.setFixedWidth(84)
        self.slider_alpha = QSlider(Qt.Horizontal)
        self.slider_alpha.setRange(30, 100)
        self.slider_alpha.valueChanged.connect(self._on_alpha_changed)
        alpha_row.addWidget(self.lbl_alpha)
        alpha_row.addWidget(self.slider_alpha)
        l2.addLayout(alpha_row)

        self.chk_topmost = CleanCheckBox("始终置顶（悬停于其他常规窗口上方，全屏应用自动避让）")
        self.chk_topmost.toggled.connect(self._on_topmost_toggled)
        l2.addWidget(self.chk_topmost)

        hotkey_row = QHBoxLayout()
        hotkey_row.setSpacing(4)
        hotkey_row.setContentsMargins(0, 1, 0, 0)
        lbl_hk_pre = QLabel("穿透快捷键：")
        lbl_hk_pre.setObjectName("hint")
        hotkey_row.addWidget(lbl_hk_pre)
        for idx_k, k_txt in enumerate(("Ctrl", "Alt", "L")):
            if idx_k > 0:
                plus = QLabel("+")
                plus.setObjectName("hint")
                hotkey_row.addWidget(plus)
            cap = QLabel(k_txt)
            cap.setObjectName("kbd")
            hotkey_row.addWidget(cap)
        lbl_hk_suf = QLabel(" · 双击托盘四芒星强制解锁")
        lbl_hk_suf.setObjectName("hint")
        hotkey_row.addWidget(lbl_hk_suf)
        hotkey_row.addStretch()
        l2.addLayout(hotkey_row)
        root.addWidget(c2)

        c3, l3 = self._make_card()
        b_top = QHBoxLayout()
        sec3 = QLabel("梦境气泡")
        sec3.setObjectName("sec")
        lib_btn = QPushButton("语录库")
        lib_btn.setObjectName("actionBtn")
        lib_btn.clicked.connect(self.owner.open_bubbles_file)
        test_btn = QPushButton("测试冒泡")
        test_btn.setObjectName("actionBtn")
        test_btn.clicked.connect(self.owner.poke_hakimi)
        b_top.addWidget(sec3)
        b_top.addStretch()
        b_top.addWidget(lib_btn)
        b_top.addWidget(test_btn)
        l3.addLayout(b_top)

        self.chk_bubble_master = CleanCheckBox("开启彩蛋气泡提醒（双击星核可随时召唤）")
        self.chk_bubble_master.toggled.connect(self._on_bubble_changed)
        l3.addWidget(self.chk_bubble_master)

        grid = QGridLayout()
        grid.setHorizontalSpacing(14)
        grid.setVerticalSpacing(7)
        self.chk_b_change = CleanCheckBox("用量变动提醒")
        self.chk_b_warn = CleanCheckBox("高额预警 (75% · 90%)")
        self.chk_b_countdown = CleanCheckBox("重置倒计时坚持提醒")
        self.chk_b_reset = CleanCheckBox("额度重置满血庆祝")
        self.chk_b_idle = CleanCheckBox("空闲陪伴冒泡（含时段问候）")
        for chk in (self.chk_b_change, self.chk_b_warn, self.chk_b_countdown, self.chk_b_reset, self.chk_b_idle):
            chk.toggled.connect(self._on_bubble_changed)
        grid.addWidget(self.chk_b_change, 0, 0)
        grid.addWidget(self.chk_b_warn, 0, 1)
        grid.addWidget(self.chk_b_countdown, 1, 0)
        grid.addWidget(self.chk_b_reset, 1, 1)
        grid.addWidget(self.chk_b_idle, 2, 0, 1, 2)
        l3.addLayout(grid)
        root.addWidget(c3)

        self.adjustSize()

    def sync_from_config(self):
        cfg = self.owner.config
        d = self.owner.data
        tkey = cfg.get("theme", "charcoal")
        if tkey != self._theme_key:
            self.set_theme(tkey)
        t = get_theme(self._theme_key)

        mode = d.get("mode", "")
        el = d.get("elapsed", 0)
        if mode == "api":
            self.channel_badge.set_status(t["ok"], f"API · {el}s")
        elif mode == "cdp+api":
            self.channel_badge.set_status(t["ok"], "已锁定直连")
        elif mode == "cdp":
            self.channel_badge.set_status(t["cdp"], f"内核 · {el}s")
        else:
            self.channel_badge.set_status(t["text_secondary"], "待同步")

        logged_in, login_summary = self.owner._login_status()
        if logged_in:
            detail = login_summary.replace("已登录 · ", "", 1)
            self.lbl_login_status.set_status(t["ok"], f"已登录（{detail}）" if detail != "已登录" else "已登录")
        else:
            self.lbl_login_status.set_status(t["danger"], "未登录（请点击右侧登录）")

        self._block_signals(True)
        self.chk_src_gemini.setChecked(cfg["show_gemini"])
        self.chk_src_ag_gem.setChecked(cfg["show_ag_gemini"])
        self.chk_src_ag_cg.setChecked(cfg["show_ag_cg"])
        self.chk_src_studio.setChecked(cfg["show_studio"])
        for key, btn in self._theme_buttons.items():
            btn.setProperty("active", self._theme_key == key)
            btn.style().unpolish(btn)
            btn.style().polish(btn)
        for secs, btn in self._freq_buttons.items():
            btn.setProperty("active", cfg["refresh_seconds"] == secs)
            btn.style().unpolish(btn)
            btn.style().polish(btn)
        studio_iv = int(cfg.get("studio_usage_interval_min", 5))
        for mins, btn in self._studio_iv_buttons.items():
            btn.setProperty("active", studio_iv == mins)
            btn.style().unpolish(btn)
            btn.style().polish(btn)
        self.chk_warm.setChecked(cfg["keep_warm"])
        self.slider_alpha.setValue(cfg["alpha_pct"])
        self.lbl_alpha.setText(f"透明度：{cfg['alpha_pct']}%")
        self.chk_topmost.setChecked(cfg.get("always_on_top", True))

        master = cfg["bubble_enabled"]
        self.chk_bubble_master.setChecked(master)
        self.chk_b_change.setChecked(cfg["bubble_on_change"])
        self.chk_b_warn.setChecked(cfg["bubble_on_warn"])
        self.chk_b_countdown.setChecked(cfg["bubble_on_countdown"])
        self.chk_b_reset.setChecked(cfg["bubble_on_reset"])
        self.chk_b_idle.setChecked(cfg.get("bubble_on_idle", True))
        for chk in (self.chk_b_change, self.chk_b_warn, self.chk_b_countdown, self.chk_b_reset, self.chk_b_idle):
            chk.setEnabled(master)
        self._block_signals(False)

    def _block_signals(self, block: bool):
        for w in (
            self.chk_src_gemini, self.chk_src_ag_gem, self.chk_src_ag_cg, self.chk_src_studio,
            self.chk_warm, self.slider_alpha, self.chk_topmost, self.chk_bubble_master,
            self.chk_b_change, self.chk_b_warn, self.chk_b_countdown, self.chk_b_reset, self.chk_b_idle,
        ):
            w.blockSignals(block)

    def _on_sources_changed(self):
        g = self.chk_src_gemini.isChecked()
        ag = self.chk_src_ag_gem.isChecked()
        cg = self.chk_src_ag_cg.isChecked()
        st = self.chk_src_studio.isChecked()
        if not (g or ag or cg or st):
            self.chk_src_gemini.blockSignals(True)
            self.chk_src_gemini.setChecked(True)
            self.chk_src_gemini.blockSignals(False)
            g = True
        self.owner.update_sources_config(g, ag, cg, st)

    def _select_theme(self, theme_key: str):
        self.owner.set_theme(theme_key)
        self.sync_from_config()

    def _select_freq(self, secs: int):
        self.owner.set_refresh_seconds(secs)
        self.sync_from_config()

    def _select_studio_interval(self, mins: int):
        self.owner.set_studio_usage_interval(mins)
        self.sync_from_config()

    def _on_warm_toggled(self, checked: bool):
        self.owner.set_keep_warm(checked)

    def _on_calibrate_models(self):
        if not self.owner.busy:
            self.channel_badge.set_status("#4285f4", "校准中...")
        self.owner.trigger_refresh(manual=True, force_model_sync=True)

    def _on_alpha_changed(self, val: int):
        self.lbl_alpha.setText(f"透明度：{val}%")
        self.owner.set_alpha(val)

    def _on_topmost_toggled(self, checked: bool):
        self.owner.set_always_on_top(checked)

    def _on_bubble_changed(self):
        master = self.chk_bubble_master.isChecked()
        for chk in (self.chk_b_change, self.chk_b_warn, self.chk_b_countdown, self.chk_b_reset, self.chk_b_idle):
            chk.setEnabled(master)
        self.owner.update_bubble_config(
            enabled=master,
            on_change=self.chk_b_change.isChecked(),
            on_warn=self.chk_b_warn.isChecked(),
            on_countdown=self.chk_b_countdown.isChecked(),
            on_reset=self.chk_b_reset.isChecked(),
            on_idle=self.chk_b_idle.isChecked(),
        )

    def open_near(self, anchor_rect: QRectF):
        self.sync_from_config()
        screen = QApplication.primaryScreen().availableGeometry()
        x = int(anchor_rect.right() - self.width())
        y = int(anchor_rect.bottom() + 8)
        if x < screen.left() + 10:
            x = int(anchor_rect.left())
        if x + self.width() > screen.right() - 10:
            x = screen.right() - self.width() - 10
        if y + self.height() > screen.bottom() - 10:
            y = int(anchor_rect.top() - self.height() - 8)
        self.move(max(10, x), max(10, y))
        self.show()
        self.raise_()
        self.activateWindow()

    def paintEvent(self, _event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing, True)
        t = get_theme(self._theme_key)
        rect = QRectF(6, 6, self.width() - 12, self.height() - 12)

        for i, a in ((4, 18), (2.5, 32), (1, 50)):
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(0, 0, 0, a))
            p.drawRoundedRect(rect.adjusted(-i, -i + 1, i, i + 2), 14 + i, 14 + i)

        bg = QLinearGradient(rect.topLeft(), rect.bottomRight())
        c0 = QColor(t["bg_start"])
        c1 = QColor(t["bg_end"])
        c0.setAlpha(t["bg_alpha"])
        c1.setAlpha(t["bg_alpha"])
        bg.setColorAt(0.0, c0)
        bg.setColorAt(1.0, c1)
        p.setBrush(QBrush(bg))
        p.setPen(QPen(QColor(*t["border"]), 1.0))
        p.drawRoundedRect(rect, 14, 14)

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self._drag_offset = event.globalPosition().toPoint() - self.frameGeometry().topLeft()

    def mouseMoveEvent(self, event):
        if self._drag_offset is not None and (event.buttons() & Qt.LeftButton):
            self.move(event.globalPosition().toPoint() - self._drag_offset)

    def mouseReleaseEvent(self, _event):
        self._drag_offset = None

    def hideEvent(self, event):
        super().hideEvent(event)
        if hasattr(self, "owner") and self.owner is not None:
            self.owner._schedule_reinforce_topmost()


# ================= 5. 主悬浮 HUD 卡片（304×78，右对齐紧凑数字框） =================
class WorkerSignals(QObject):
    stage = Signal(str)
    done = Signal(dict)


class GeminiQuotaWidget(QWidget):
    CARD_W = 336
    PAD = 12
    LEFT_W = 56

    def __init__(self):
        super().__init__(None)
        prune_debug_log()
        write_log("=== Google AI 多源额度监控挂件启动 ===")
        cleanup_orphan_headless_fast()
        auto_trim_browser_cache()

        self.browser_path = find_browser()
        self.engine = ExtremeQuotaEngine(self.browser_path)
        self.signals = WorkerSignals()
        self.signals.stage.connect(self._on_stage)
        self.signals.done.connect(self._on_refresh_done)

        self.data = self._load_json(DATA_FILE, {
            "currentPct": None, "currentReset": "", "currentResetTs": None, "currentRemaining": "",
            "weeklyPct": None, "weeklyReset": "", "weeklyResetTs": None, "weeklyRemaining": "",
            "updatedAt": 0, "elapsed": 0, "mode": "", "planName": "",
            "geminiModels": None, "geminiModelsUpdatedAt": 0,
            "agy": {}, "studio": {},
        })
        self.config = self._load_config()

        self._warned_flags = set()
        self._countdown_notified_resets: dict[str, str] = {}
        self._last_change_bubble_ts = 0.0
        self._usage_streak = 0
        self._last_usage_ts = 0.0
        self._last_activity_ts = time.time()
        self.dialogue = BubbleDialogueEngine(BUBBLES_FILE)

        self.disp_vals: dict[str, float] = {
            "gem_cur": float(self.data.get("currentPct") or 0.0),
            "gem_wk": float(self.data.get("weeklyPct") or 0.0),
            "ag_gem_cur": float((self.data.get("agy") or {}).get("gemCurPct") or 0.0),
            "ag_gem_wk": float((self.data.get("agy") or {}).get("gemWkPct") or 0.0),
            "ag_cg_cur": float((self.data.get("agy") or {}).get("cgCurPct") or 0.0),
            "ag_cg_wk": float((self.data.get("agy") or {}).get("cgWkPct") or 0.0),
            "studio_peak": float((self.data.get("studio") or {}).get("peakPct") or 0.0),
        }
        self.busy = False
        self.manual_busy = False
        self._pending_model_sync = False
        self._login_proc: subprocess.Popen | None = None
        self._orbit_boost = 1.0
        self.has_error = False
        self.hovering = False
        self.hover_star = False
        self.hover_zone: str | None = None
        self._group_rects: dict[str, QRectF] = {}
        self.status_hint = ""
        self._drag_offset: QPoint | None = None

        self._border_angle = 0.0
        self._orbit_angle = 0.0
        self._orbit_span = 0.0
        self._pulse_phase = 0.0
        self._wave_phase = 0.0
        self.CARD_H = 82
        self._star_rect = QRectF(self.PAD + 4, self.PAD + 6, self.LEFT_W, 70)

        self._star_click_timer = QTimer(self)
        self._star_click_timer.setSingleShot(True)
        self._star_click_timer.timeout.connect(lambda: self.trigger_refresh(manual=True))

        flags = Qt.Tool | Qt.FramelessWindowHint
        if self.config.get("always_on_top", True):
            flags |= Qt.WindowStaysOnTopHint
        self.setWindowFlags(flags)
        self.setAttribute(Qt.WA_TranslucentBackground, True)
        self.setMouseTracking(True)
        self._recompute_layout_size()
        init_pct, _ = self._overall_max_pct_and_mode()
        self._orbit_span = 0.0 if init_pct <= 0.05 else max(8.0, min(360.0, init_pct * 3.6))
        self.setWindowOpacity(self.config["alpha_pct"] / 100.0)

        self.tooltip = CosmicTooltip()
        self.bubble = DreamBubble()
        self.bubble.set_target_opacity(self.config["alpha_pct"] / 100.0)
        self.settings_win = CosmicSettingsWindow(self)
        self._place_window()
        self._init_menus_and_tray()
        self._apply_theme_to_all()

        app_icon = self._make_star_icon()
        if QApplication.instance() is not None:
            QApplication.instance().setWindowIcon(app_icon)
        self.settings_win.setWindowIcon(app_icon)

        self.anim_timer = QTimer(self)
        self.anim_timer.timeout.connect(self._tick_animation)
        self.anim_timer.start(16)

        self.refresh_timer = QTimer(self)
        self.refresh_timer.timeout.connect(self._on_auto_refresh_tick)
        self._apply_refresh_schedule()

        self.log_prune_timer = QTimer(self)
        self.log_prune_timer.timeout.connect(prune_debug_log)
        self.log_prune_timer.start(6 * 3600 * 1000)

        self.idle_timer = QTimer(self)
        self.idle_timer.timeout.connect(self._on_idle_check_tick)
        self.idle_timer.start(60 * 1000)

        self.topmost_timer = QTimer(self)
        self.topmost_timer.timeout.connect(self._on_topmost_guard_tick)
        if self.config.get("always_on_top", True):
            self.topmost_timer.start(3000)

        self._hotkey_registered = False
        self._register_global_hotkey()

        if self.config.get("locked"):
            QTimer.singleShot(120, lambda: self._apply_lock_state(True, silent=True))

        if PROFILE_DIR.exists() or self.engine.api_session or self.engine.agy_session:
            QTimer.singleShot(450, self.trigger_refresh)
        else:
            self.status_hint = "首次使用请右键 → 偏好设置登录账号"

    def _enabled_groups(self) -> list[dict]:
        t = get_theme(self.config.get("theme"))
        srcs = t["sources"]
        title_col = QColor(t["text_primary"])
        agy = self.data.get("agy") or {}
        studio = self.data.get("studio") or {}
        groups = []
        if self.config.get("show_gemini", True):
            groups.append({
                "key": "gemini",
                "title": "Gemini",
                "color": QColor(srcs["gemini"]),
                "title_color": title_col,
                "rows": [
                    ("gem_cur", "当前", self.data.get("currentPct")),
                    ("gem_wk", "本周", self.data.get("weeklyPct")),
                ],
            })
        if self.config.get("show_ag_gemini", True):
            groups.append({
                "key": "ag_gem",
                "title": "反重力 · Gemini",
                "color": QColor(srcs["ag_gem"]),
                "title_color": title_col,
                "rows": [
                    ("ag_gem_cur", "当前", agy.get("gemCurPct")),
                    ("ag_gem_wk", "本周", agy.get("gemWkPct")),
                ],
            })
        if self.config.get("show_ag_cg", True):
            groups.append({
                "key": "ag_cg",
                "title": "反重力 · Claude & GPT",
                "color": QColor(srcs["ag_cg"]),
                "title_color": title_col,
                "rows": [
                    ("ag_cg_cur", "当前", agy.get("cgCurPct")),
                    ("ag_cg_wk", "本周", agy.get("cgWkPct")),
                ],
            })
        if self.config.get("show_studio", False):
            studio_top = studio.get("topUsage") or []
            studio_metric = studio.get("peakMetric")
            if not studio_metric and studio_top:
                q0 = str(studio_top[0].get("qty") or "").upper()
                studio_metric = "TPM" if q0.startswith("TPM") else ("RPM" if q0.startswith("RPM") else "RPD")
            studio_lbl = "速率" if (studio_top and studio_metric in ("TPM", "RPM")) else "今日"
            groups.append({
                "key": "studio",
                "title": "AI Studio",
                "color": QColor(srcs["studio"]),
                "title_color": title_col,
                "rows": [
                    ("studio_peak", studio_lbl, studio.get("peakPct")),
                ],
            })
        if not groups:
            groups.append({
                "key": "gemini",
                "title": "Gemini",
                "color": QColor(srcs["gemini"]),
                "title_color": title_col,
                "rows": [
                    ("gem_cur", "当前", self.data.get("currentPct")),
                    ("gem_wk", "本周", self.data.get("weeklyPct")),
                ],
            })
        return groups

    def _recompute_layout_size(self):
        groups = self._enabled_groups()
        y = 10.0
        for idx, g in enumerate(groups):
            if idx > 0:
                y += 6.0
            y += 32.0 + len(g["rows"]) * 20.0
        self.CARD_H = max(92, int(y + 10.0))
        self.setFixedSize(self.CARD_W + self.PAD * 2, self.CARD_H + self.PAD * 2)
        self._star_rect = QRectF(self.PAD + 4, self.PAD + 6, self.LEFT_W, self.CARD_H - 12)

    # ---------- 配置与持久化 ----------
    def _load_json(self, path: Path, default: dict) -> dict:
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            return dict(default)

    def _load_config(self) -> dict:
        raw = self._load_json(CONFIG_FILE, {})
        if "refresh_seconds" in raw:
            ref_sec = int(raw["refresh_seconds"])
        elif "refresh_minutes" in raw:
            old_m = int(raw["refresh_minutes"])
            ref_sec = 0 if old_m <= 0 else (1200 if old_m > 20 else old_m * 60)
        else:
            ref_sec = DEFAULT_CONFIG["refresh_seconds"]

        try:
            raw_studio_iv = raw.get("studio_usage_interval_min", DEFAULT_CONFIG["studio_usage_interval_min"])
            studio_iv = DEFAULT_CONFIG["studio_usage_interval_min"] if raw_studio_iv is None else max(0, int(raw_studio_iv))
        except (TypeError, ValueError):
            studio_iv = DEFAULT_CONFIG["studio_usage_interval_min"]

        raw_theme = raw.get("theme", DEFAULT_CONFIG["theme"])
        theme_key = raw_theme if raw_theme in UI_THEMES else DEFAULT_CONFIG["theme"]

        return {
            "x": raw.get("x", DEFAULT_CONFIG["x"]),
            "y": raw.get("y", DEFAULT_CONFIG["y"]),
            "refresh_seconds": ref_sec,
            "studio_usage_interval_min": studio_iv,
            "alpha_pct": max(30, min(100, int(raw.get("alpha_pct", DEFAULT_CONFIG["alpha_pct"])))),
            "theme": theme_key,
            "keep_warm": bool(raw.get("keep_warm", DEFAULT_CONFIG["keep_warm"])),
            "locked": bool(raw.get("locked", DEFAULT_CONFIG["locked"])),
            "always_on_top": bool(raw.get("always_on_top", DEFAULT_CONFIG["always_on_top"])),
            "show_gemini": bool(raw.get("show_gemini", DEFAULT_CONFIG["show_gemini"])),
            "show_ag_gemini": bool(raw.get("show_ag_gemini", DEFAULT_CONFIG["show_ag_gemini"])),
            "show_ag_cg": bool(raw.get("show_ag_cg", DEFAULT_CONFIG["show_ag_cg"])),
            "show_studio": bool(raw.get("show_studio", DEFAULT_CONFIG["show_studio"])),
            "bubble_enabled": bool(raw.get("bubble_enabled", DEFAULT_CONFIG["bubble_enabled"])),
            "bubble_on_change": bool(raw.get("bubble_on_change", DEFAULT_CONFIG["bubble_on_change"])),
            "bubble_on_warn": bool(raw.get("bubble_on_warn", DEFAULT_CONFIG["bubble_on_warn"])),
            "bubble_on_countdown": bool(raw.get("bubble_on_countdown", DEFAULT_CONFIG["bubble_on_countdown"])),
            "bubble_on_reset": bool(raw.get("bubble_on_reset", DEFAULT_CONFIG["bubble_on_reset"])),
            "bubble_on_idle": bool(raw.get("bubble_on_idle", DEFAULT_CONFIG["bubble_on_idle"])),
        }

    def _save_config(self):
        CONFIG_FILE.write_text(json.dumps(self.config, ensure_ascii=False, indent=2), encoding="utf-8")

    def _save_data(self):
        DATA_FILE.write_text(json.dumps(self.data, ensure_ascii=False, indent=2), encoding="utf-8")

    def _place_window(self):
        screen = QApplication.primaryScreen().availableGeometry()
        x = self.config.get("x")
        y = self.config.get("y")
        if x is None or y is None or x < screen.left() - 40 or x > screen.right() - 40 or y < screen.top() - 20 or y > screen.bottom() - 40:
            x = screen.right() - self.width() - 20
            y = screen.top() + 24
        self.move(int(x), int(y))

    def _card_global_rect(self) -> QRectF:
        tl = self.mapToGlobal(QPoint(self.PAD, self.PAD))
        return QRectF(tl.x(), tl.y(), self.CARD_W, self.CARD_H)

    def _show_bubble(
        self,
        msg: str,
        theme: str = "normal",
        hold_sec: float = 4.6,
        items: list[dict] | None = None,
        priority: str = "auto",
    ):
        self.bubble.popup(
            msg,
            self._card_global_rect(),
            theme=theme,
            hold_sec=hold_sec,
            target_opacity=self.config["alpha_pct"] / 100.0,
            items=items,
            priority=priority,
        )

    # ---------- 全局热键与 Win32 穿透 ----------
    def _register_global_hotkey(self):
        try:
            ok = ctypes.windll.user32.RegisterHotKey(None, HOTKEY_ID_LOCK, MOD_CONTROL | MOD_ALT, VK_L)
            self._hotkey_registered = bool(ok)
            if ok:
                self._hotkey_filter = GlobalHotkeyFilter(self.toggle_lock)
                QApplication.instance().installNativeEventFilter(self._hotkey_filter)
                write_log("全局热键 Ctrl+Alt+L 注册成功")
            else:
                write_log("全局热键 Ctrl+Alt+L 注册失败")
        except Exception as e:
            write_log(f"注册全局热键异常: {e}")

    def _unregister_global_hotkey(self):
        if self._hotkey_registered:
            try:
                ctypes.windll.user32.UnregisterHotKey(None, HOTKEY_ID_LOCK)
            except Exception:
                pass
            self._hotkey_registered = False

    def toggle_lock(self):
        new_state = not self.config["locked"]
        self.config["locked"] = new_state
        self._save_config()
        self._apply_lock_state(new_state, silent=False)

    def _apply_lock_state(self, locked: bool, silent: bool = False):
        self.tooltip.hide()
        set_win32_click_through(int(self.winId()), locked)
        if self.config.get("always_on_top", True):
            set_win32_topmost(int(self.winId()), True)
        self.update()
        if not silent:
            msg = self.dialogue.render("lock_on" if locked else "lock_off")
            self._show_bubble(msg, theme="normal", hold_sec=3.0, priority="manual")

    # ---------- 右键菜单与托盘 ----------
    def _make_star_icon(self) -> QIcon:
        s = 128.0
        hi = QPixmap(int(s), int(s))
        hi.fill(Qt.transparent)
        p = QPainter(hi)
        p.setRenderHint(QPainter.Antialiasing, True)

        cx, cy, r = s * 0.50, s * 0.57, s * 0.39
        head = QPainterPath()
        head.addEllipse(QPointF(cx, cy), r, r * 0.94)

        ear_l = QPainterPath()
        ear_l.moveTo(0.14 * s, 0.48 * s)
        ear_l.quadTo(0.12 * s, 0.12 * s, 0.22 * s, 0.11 * s)
        ear_l.quadTo(0.33 * s, 0.11 * s, 0.44 * s, 0.24 * s)
        ear_l.closeSubpath()

        ear_r = QPainterPath()
        ear_r.moveTo(0.86 * s, 0.48 * s)
        ear_r.quadTo(0.88 * s, 0.12 * s, 0.78 * s, 0.11 * s)
        ear_r.quadTo(0.67 * s, 0.11 * s, 0.56 * s, 0.24 * s)
        ear_r.closeSubpath()

        silhouette = head.united(ear_l).united(ear_r)
        p.setBrush(Qt.NoBrush)
        p.setPen(QPen(QColor("#8391AB"), max(2.2, s * 0.062), Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
        p.drawPath(silhouette)

        inner_l = QPainterPath()
        inner_l.moveTo(0.22 * s, 0.34 * s)
        inner_l.lineTo(0.23 * s, 0.19 * s)
        inner_l.lineTo(0.35 * s, 0.26 * s)
        inner_l.closeSubpath()

        inner_r = QPainterPath()
        inner_r.moveTo(0.78 * s, 0.34 * s)
        inner_r.lineTo(0.77 * s, 0.19 * s)
        inner_r.lineTo(0.65 * s, 0.26 * s)
        inner_r.closeSubpath()

        p.setPen(Qt.NoPen)
        p.setBrush(QColor(244, 114, 182, 225))
        p.drawPath(inner_l)
        p.drawPath(inner_r)

        _draw_gemini_star(p, cx, cy + s * 0.01, s * 0.27, 0.26)
        p.end()

        icon = QIcon()
        for px in (16, 24, 32, 48, 64):
            icon.addPixmap(hi.scaled(px, px, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        return icon

    def _init_menus_and_tray(self):
        self.card_menu = CosmicMenu(self)
        self.act_refresh = self.card_menu.addAction("立即刷新用量", lambda _=False: self.trigger_refresh(manual=True))
        self.act_lock = self.card_menu.addAction("锁定防误触 (Ctrl+Alt+L)", self.toggle_lock)
        self.act_topmost = self.card_menu.addAction("取消始终置顶", self.toggle_always_on_top)
        self.act_hide = self.card_menu.addAction("隐藏悬浮卡片", self._toggle_visibility)
        self.card_menu.addSeparator()
        self.act_settings = self.card_menu.addAction("偏好设置...", self.open_settings)
        self.act_exit = self.card_menu.addAction("退出挂件", self._on_exit)
        self.card_menu.aboutToShow.connect(self._sync_menu_labels)
        self.card_menu.aboutToHide.connect(self._schedule_reinforce_topmost)

        self.tray_menu = CosmicMenu(self)
        self.t_act_vis = self.tray_menu.addAction("隐藏悬浮卡片", self._toggle_visibility)
        self.t_act_lock = self.tray_menu.addAction("锁定防误触 (Ctrl+Alt+L)", self.toggle_lock)
        self.t_act_topmost = self.tray_menu.addAction("取消始终置顶", self.toggle_always_on_top)
        self.tray_menu.addSeparator()
        self.tray_menu.addAction("立即刷新用量", lambda _=False: self.trigger_refresh(manual=True))
        self.tray_menu.addAction("偏好设置...", self.open_settings)
        self.tray_menu.addSeparator()
        self.tray_menu.addAction("退出挂件", self._on_exit)
        self.tray_menu.aboutToShow.connect(self._sync_menu_labels)
        self.tray_menu.aboutToHide.connect(self._schedule_reinforce_topmost)

        self.tray = QSystemTrayIcon(self._make_star_icon(), self)
        self.tray.setToolTip("Google AI 多源额度监控挂件\n单击：显示/隐藏 | 双击：强制解锁")
        self.tray.setContextMenu(self.tray_menu)
        self.tray.activated.connect(self._on_tray_activated)
        self.tray.show()

    def _sync_menu_labels(self):
        lock_txt = "解除穿透锁定 (Ctrl+Alt+L)" if self.config["locked"] else "锁定防误触 (Ctrl+Alt+L)"
        top_txt = "取消始终置顶" if self.config.get("always_on_top", True) else "始终置顶"
        self.act_lock.setText(lock_txt)
        self.t_act_lock.setText(lock_txt)
        self.act_topmost.setText(top_txt)
        self.t_act_topmost.setText(top_txt)
        self.t_act_vis.setText("隐藏悬浮卡片" if self.isVisible() else "显示悬浮卡片")

    def _apply_topmost_state(self):
        if not self.isVisible():
            return
        set_win32_topmost(int(self.winId()), bool(self.config.get("always_on_top", True)))

    def _reinforce_topmost(self):
        if (
            self.card_menu.isVisible()
            or self.tray_menu.isVisible()
            or self.settings_win.isVisible()
            or self.tooltip.isVisible()
        ):
            return
        if self.isVisible() and self.config.get("always_on_top", True):
            set_win32_topmost(int(self.winId()), True)

    def _schedule_reinforce_topmost(self):
        QTimer.singleShot(20, self._reinforce_topmost)

    def _on_topmost_guard_tick(self):
        if not self.config.get("always_on_top", True) or not self.isVisible():
            return
        if (
            self.card_menu.isVisible()
            or self.tray_menu.isVisible()
            or self.settings_win.isVisible()
            or self.tooltip.isVisible()
        ):
            return
        if is_foreground_fullscreen(exclude_hwnds=(int(self.winId()), int(self.settings_win.winId()))):
            return
        set_win32_topmost(int(self.winId()), True)
        if self.bubble.isVisible():
            set_win32_topmost(int(self.bubble.winId()), True)

    def set_always_on_top(self, enabled: bool):
        enabled = bool(enabled)
        self.config["always_on_top"] = enabled
        self._save_config()
        set_win32_topmost(int(self.winId()), enabled)
        if enabled:
            if not self.topmost_timer.isActive():
                self.topmost_timer.start(3000)
        else:
            self.topmost_timer.stop()
        self._sync_menu_labels()
        if self.settings_win.isVisible():
            self.settings_win.sync_from_config()

    def toggle_always_on_top(self):
        self.set_always_on_top(not self.config.get("always_on_top", True))

    def _toggle_visibility(self):
        if self.isVisible():
            self.tooltip.hide()
            self.bubble.dismiss()
            self.hide()
        else:
            self.show()
            self.raise_()
            self._apply_topmost_state()

    def _on_tray_activated(self, reason):
        if reason == QSystemTrayIcon.Trigger:
            self._toggle_visibility()
        elif reason == QSystemTrayIcon.DoubleClick:
            if not self.isVisible():
                self.show()
            self.raise_()
            self._apply_topmost_state()
            if self.config["locked"]:
                self.toggle_lock()

    def open_settings(self):
        self.tooltip.hide()
        self.settings_win.open_near(self._card_global_rect())

    # ---------- 设置回调 ----------
    def set_refresh_seconds(self, secs: int):
        self.config["refresh_seconds"] = secs
        self._save_config()
        self._apply_refresh_schedule()

    def set_studio_usage_interval(self, mins: int):
        self.config["studio_usage_interval_min"] = max(0, int(mins))
        self._save_config()

    def _apply_refresh_schedule(self):
        self.refresh_timer.stop()
        secs = self.config["refresh_seconds"]
        if secs > 0:
            self.refresh_timer.start(secs * 1000)

    def set_alpha(self, pct: int):
        pct = max(30, min(100, int(pct)))
        self.config["alpha_pct"] = pct
        alpha = pct / 100.0
        self.setWindowOpacity(alpha)
        self.bubble.set_target_opacity(alpha)
        self._save_config()

    def _apply_theme_to_all(self):
        tkey = self.config.get("theme", "charcoal")
        if tkey not in UI_THEMES:
            tkey = "charcoal"
        if hasattr(self, "card_menu"):
            self.card_menu.set_theme(tkey)
        if hasattr(self, "tray_menu"):
            self.tray_menu.set_theme(tkey)
        if hasattr(self, "tooltip"):
            self.tooltip.set_theme(tkey)
        if hasattr(self, "bubble"):
            self.bubble.set_theme(tkey)
        if hasattr(self, "settings_win"):
            self.settings_win.set_theme(tkey)
        self._refresh_tooltip()
        self.update()

    def set_theme(self, theme_key: str):
        key = theme_key if theme_key in UI_THEMES else "charcoal"
        self.config["theme"] = key
        self._save_config()
        self._apply_theme_to_all()

    def set_keep_warm(self, enabled: bool):
        self.config["keep_warm"] = enabled
        self._save_config()
        if not enabled:
            threading.Thread(target=self.engine.stop, daemon=True).start()

    def update_sources_config(self, show_gemini: bool, show_ag_gemini: bool, show_ag_cg: bool, show_studio: bool):
        need_refresh = (
            (show_ag_gemini or show_ag_cg) and not (self.data.get("agy") or {}).get("ok")
        ) or (
            show_studio and not (self.data.get("studio") or {}).get("ok")
        )
        self.config.update({
            "show_gemini": show_gemini,
            "show_ag_gemini": show_ag_gemini,
            "show_ag_cg": show_ag_cg,
            "show_studio": show_studio,
        })
        self._save_config()
        self._recompute_layout_size()
        self.update()
        if need_refresh and not self.busy:
            self.trigger_refresh()

    def open_bubbles_file(self):
        self.dialogue._ensure_loaded()
        try:
            os.startfile(str(BUBBLES_FILE))
        except Exception as e:
            write_log(f"打开语录库失败: {e}")

    def update_bubble_config(
        self,
        enabled: bool,
        on_change: bool,
        on_warn: bool,
        on_countdown: bool,
        on_reset: bool,
        on_idle: bool = True,
    ):
        self.config.update({
            "bubble_enabled": enabled,
            "bubble_on_change": on_change,
            "bubble_on_warn": on_warn,
            "bubble_on_countdown": on_countdown,
            "bubble_on_reset": on_reset,
            "bubble_on_idle": on_idle,
        })
        self._save_config()

    # ---------- HUD 渲染与省电动画调度 ----------
    def _tick_animation(self):
        needs_redraw = False
        max_pct, _ = self._overall_max_pct_and_mode()
        idle_span = 0.0 if max_pct <= 0.05 else max(8.0, min(360.0, max_pct * 3.6))

        if self.busy:
            target_boost = 2.0 if self.manual_busy else 1.0
            self._orbit_boost += (target_boost - self._orbit_boost) * 0.12
            self._orbit_angle = (self._orbit_angle + 2.6 * self._orbit_boost) % 360.0
            self._orbit_span += (75.0 - self._orbit_span) * 0.22
            needs_redraw = True
        else:
            self._orbit_boost = 1.0
            ang = self._orbit_angle % 360.0
            if ang > 180.0:
                ang -= 360.0
            if abs(ang) > 0.4:
                self._orbit_angle = (ang * 0.80) % 360.0
                needs_redraw = True
            elif self._orbit_angle != 0.0:
                self._orbit_angle = 0.0
                needs_redraw = True

            if abs(idle_span - self._orbit_span) > 0.3:
                self._orbit_span += (idle_span - self._orbit_span) * 0.18
                needs_redraw = True
            elif self._orbit_span != idle_span:
                self._orbit_span = idle_span
                needs_redraw = True

        agy = self.data.get("agy") or {}
        studio = self.data.get("studio") or {}
        targets = {
            "gem_cur": float(self.data.get("currentPct") or 0.0),
            "gem_wk": float(self.data.get("weeklyPct") or 0.0),
            "ag_gem_cur": float(agy.get("gemCurPct") or 0.0),
            "ag_gem_wk": float(agy.get("gemWkPct") or 0.0),
            "ag_cg_cur": float(agy.get("cgCurPct") or 0.0),
            "ag_cg_wk": float(agy.get("cgWkPct") or 0.0),
            "studio_peak": float(studio.get("peakPct") or 0.0),
        }
        for k, tv in targets.items():
            cur = self.disp_vals.get(k, 0.0)
            diff = tv - cur
            if abs(diff) > 0.05:
                self.disp_vals[k] = cur + diff * 0.16
                needs_redraw = True
            elif cur != tv:
                self.disp_vals[k] = tv
                needs_redraw = True

        if needs_redraw and self.isVisible():
            self.update()

    def _draw_energy_bar(
        self,
        p: QPainter,
        sub_rect: QRectF,
        y: float,
        label: str,
        pct: float | None,
        disp_pct: float,
        bar_color: QColor | None = None,
        theme: dict | None = None,
    ):
        t = theme or get_theme(self.config.get("theme"))
        label_x = sub_rect.left() + 10.0
        p.setFont(QFont("Microsoft YaHei UI", 8))
        p.setPen(QColor(t["text_secondary"]))
        p.drawText(QRectF(label_x, y - 10, 28, 20), Qt.AlignVCenter | Qt.AlignLeft, label)

        bar_x = label_x + 31.0
        pct_right = sub_rect.right() - 10.0
        pct_w = 48.0
        bar_w = pct_right - pct_w - 6.0 - bar_x
        bar_h = 7.0
        bar_rect = QRectF(bar_x, y - bar_h / 2, bar_w, bar_h)

        p.setPen(QPen(QColor(*t["track_border"]), 0.8))
        p.setBrush(QColor(*t["track_bg"]))
        p.drawRoundedRect(bar_rect, bar_h / 2, bar_h / 2)

        if pct is not None and disp_pct > 0.05:
            ratio = max(0.0, min(1.0, disp_pct / 100.0))
            fill_w = max(bar_h, bar_w * ratio)
            fill_rect = QRectF(bar_x, y - bar_h / 2, fill_w, bar_h)

            if pct >= 90:
                fill_col = QColor(t["danger"])
            elif pct >= 75:
                fill_col = QColor(t["warn"])
            else:
                fill_col = QColor(bar_color) if bar_color is not None else QColor(t["sources"]["gemini"])

            bar_clip = QPainterPath()
            bar_clip.addRoundedRect(bar_rect, bar_h / 2, bar_h / 2)
            p.save()
            p.setClipPath(bar_clip)
            p.setPen(Qt.NoPen)
            p.setBrush(fill_col)
            p.drawRoundedRect(fill_rect, bar_h / 2, bar_h / 2)
            p.restore()

        val_txt = f"{pct:.1f}%" if pct is not None else "--"
        if pct is None:
            val_color = QColor(t["text_muted"])
        elif pct >= 90:
            val_color = QColor(t["danger"])
        elif pct >= 75:
            val_color = QColor(t["warn"])
        else:
            val_color = QColor(t["text_primary"])

        p.setFont(_make_mono_font(8.6, bold=True))
        p.setPen(val_color)
        p.drawText(QRectF(bar_x + bar_w + 6.0, y - 10, pct_w, 20), Qt.AlignVCenter | Qt.AlignRight, val_txt)

    def _login_status(self) -> tuple[bool, str]:
        d = self.data
        agy = d.get("agy") or {}
        studio = d.get("studio") or {}

        gem_ready = self.engine.api_session is not None or d.get("currentPct") is not None
        agy_ready = self.engine.agy_session is not None or bool(agy.get("ok"))
        studio_ready = self.engine.studio_session is not None or bool(studio.get("ok"))

        checks = []
        if self.config.get("show_gemini", True):
            checks.append(gem_ready)
        if self.config.get("show_ag_gemini", True):
            checks.append(agy_ready)
        if self.config.get("show_ag_cg", True):
            checks.append(agy_ready)
        if self.config.get("show_studio", False):
            checks.append(studio_ready)
        total_cnt = len(checks)
        ready_cnt = sum(1 for ok in checks if ok)

        is_unauth_err = self.has_error and ("未登录" in (self.status_hint or ""))
        has_any_auth = bool(
            self.engine.api_session
            or self.engine.agy_session
            or self.engine.studio_session
            or d.get("currentPct") is not None
            or agy.get("ok")
            or studio.get("ok")
        )
        if has_any_auth and not is_unauth_err:
            plan = d.get("planName") or agy.get("plan") or ""
            parts = ["已登录"]
            if plan:
                parts.append(plan)
            parts.append(f"{ready_cnt}/{total_cnt} 源就绪")
            return True, " · ".join(parts)
        return False, "未登录 · 请点击右侧登录"

    def _overall_max_pct_and_mode(self) -> tuple[float, bool]:
        groups = self._enabled_groups()
        non_studio = [g for g in groups if g.get("key") != "studio"]
        if non_studio:
            primary_vals = [float(v) for g in non_studio for _, _, v in g["rows"] if v is not None]
            max_pct = max(primary_vals) if primary_vals else 0.0
        else:
            vals = [float(v) for g in groups for _, _, v in g["rows"] if v is not None]
            max_pct = max(vals) if vals else 0.0
        any_cdp = False
        if self.config.get("show_gemini") and self.data.get("mode") == "cdp":
            any_cdp = True
        if (self.config.get("show_ag_gemini") or self.config.get("show_ag_cg")) and (self.data.get("agy") or {}).get("mode") == "cdp":
            any_cdp = True
        if self.config.get("show_studio") and (self.data.get("studio") or {}).get("mode") == "cdp":
            any_cdp = True
        return max_pct, any_cdp

    def _draw_star_core(self, p: QPainter, card: QRectF, theme: dict | None = None):
        t = theme or get_theme(self.config.get("theme"))
        cx = card.left() + (self.LEFT_W + 4.0) / 2.0
        cy = card.center().y()
        max_pct, any_cdp = self._overall_max_pct_and_mode()

        # 悬停星核纵柱时的柔和底衬
        if self.hover_zone == "star":
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(*t["track_bg"]))
            p.drawRoundedRect(QRectF(card.left() + 6, card.top() + 8, self.LEFT_W - 6, card.height() - 16), 9, 9)

        if card.height() >= 115:
            # 顶部简洁状态圆点 + 等宽小字（无发光边框）
            logged_in, _ = self._login_status()
            if not logged_in:
                dot_col = QColor(t["text_muted"])
                txt_col = QColor(t["text_muted"])
                label_txt = "未登录"
            elif any_cdp:
                dot_col = QColor(t["cdp"])
                txt_col = QColor(t["text_primary"])
                label_txt = "内核"
            else:
                dot_col = QColor(t["ok"])
                txt_col = QColor(t["text_primary"])
                label_txt = "API"

            bf = _make_mono_font(7.4, bold=True)
            p.setFont(bf)
            fm_b = QFontMetricsF(bf)
            dot_r = 2.4
            dot_d = dot_r * 2.0
            gap = 4.0
            text_w = fm_b.horizontalAdvance(label_txt)
            total_w = dot_d + gap + text_w
            start_x = cx - total_w / 2.0
            top_cy = card.top() + 19.0
            p.setPen(Qt.NoPen)
            p.setBrush(dot_col)
            p.drawEllipse(QPointF(start_x + dot_r, top_cy), dot_r, dot_r)
            p.setPen(txt_col)
            p.drawText(
                QRectF(start_x + dot_d + gap, top_cy - 8.0, text_w + 2.0, 16.0),
                Qt.AlignVCenter | Qt.AlignLeft,
                label_txt,
            )

            # 底部：等宽字体统一 1 位小数总峰值（无发光底框）
            pf = _make_mono_font(8.2, bold=True)
            p.setFont(pf)
            pk_col = QColor(t["danger"]) if max_pct >= 90 else (QColor(t["warn"]) if max_pct >= 75 else QColor(t["text_secondary"]))
            p.setPen(pk_col)
            p.drawText(QRectF(cx - 24.0, card.bottom() - 25.0, 48.0, 16.0), Qt.AlignCenter, f"{max_pct:.1f}%")

        # 外圈细轨道弧（底环 1.5px；同步弧纯净 Google 蓝，预警切琥珀/红；平时静止，仅同步中原地无缝旋转）
        orbit_r = 21.0
        orbit_rect = QRectF(cx - orbit_r, cy - orbit_r, orbit_r * 2, orbit_r * 2)

        if max_pct >= 90:
            arc_col = QColor(t["danger"])
        elif max_pct >= 75:
            arc_col = QColor(t["warn"])
        else:
            arc_col = QColor(t["orbit_accent"])

        if self.has_error:
            err_col = QColor(t["danger"])
            err_col.setAlpha(185)
            p.setPen(QPen(err_col, 1.4, Qt.DashLine))
            p.setBrush(Qt.NoBrush)
            p.drawEllipse(orbit_rect)
        else:
            p.setPen(QPen(QColor(*t["orbit_base"]), 1.5))
            p.setBrush(Qt.NoBrush)
            p.drawEllipse(orbit_rect)

            if self._orbit_span > 0.5:
                start_deg = 90.0 - self._orbit_angle
                arc_draw_col = QColor(arc_col)
                if not self.busy:
                    arc_draw_col.setAlpha(215)
                arc_pen = QPen(arc_draw_col, 2.0 if self.busy else 1.8)
                arc_pen.setCapStyle(Qt.RoundCap)
                p.setPen(arc_pen)
                p.drawArc(orbit_rect, int(round(start_deg * 16)), int(round(-self._orbit_span * 16)))

        if self.config["locked"]:
            p.setPen(QPen(QColor(*t["border"]), 1.0, Qt.DashLine))
            p.setBrush(Qt.NoBrush)
            p.drawEllipse(QPointF(cx, cy), 23.5, 23.5)

        # 官方 Gemini 四色饱满四芒星（永远端正静止，r = 11.5px）
        _draw_gemini_star(p, cx, cy, 11.5)

    def paintEvent(self, _event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing, True)
        p.setRenderHint(QPainter.TextAntialiasing, True)
        t = get_theme(self.config.get("theme"))

        card = QRectF(self.PAD, self.PAD, self.CARD_W, self.CARD_H)
        radius = 14.0

        for i, alpha in ((5, 12), (3, 24), (1.2, 46)):
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(0, 0, 0, alpha))
            p.drawRoundedRect(card.adjusted(-i, -i + 1.5, i, i + 2.5), radius + i, radius + i)

        bg_grad = QLinearGradient(card.topLeft(), card.bottomRight())
        c0 = QColor(t["bg_start"])
        c1 = QColor(t["bg_end"])
        c0.setAlpha(t["bg_alpha"])
        c1.setAlpha(t["bg_alpha"])
        bg_grad.setColorAt(0.0, c0)
        bg_grad.setColorAt(1.0, c1)
        p.setBrush(QBrush(bg_grad))
        bd_col = QColor(*(t["border_hover"] if self.hovering else t["border"]))
        p.setPen(QPen(bd_col, 1.1))
        p.drawRoundedRect(card, radius, radius)

        # 左侧星核柱与右侧模块区 1px 清晰竖分隔线
        div_x = card.left() + self.LEFT_W + 4.0
        p.setPen(QPen(QColor(*t["divider"]), 1.0))
        p.drawLine(QPointF(div_x, card.top() + 12.0), QPointF(div_x, card.bottom() - 12.0))

        self._draw_star_core(p, card, t)

        # 右侧独立圆角子卡渲染 + 分区悬停高亮
        groups = self._enabled_groups()
        self._group_rects = {}
        y = card.top() + 10.0
        sec_left = div_x + 8.0
        sec_w = card.right() - 10.0 - sec_left
        hdr_font = QFont("Microsoft YaHei UI")
        hdr_font.setPointSizeF(8.5)
        hdr_font.setBold(True)

        for idx, g in enumerate(groups):
            if idx > 0:
                y += 6.0

            gh = 32.0 + len(g["rows"]) * 20.0
            g_rect = QRectF(sec_left, y, sec_w, gh)
            self._group_rects[g["key"]] = g_rect

            hovered_group = (self.hover_zone == g["key"])
            sub_bg = QColor(t["subcard_hover"] if hovered_group else t["subcard"])
            sub_bd = QColor(*(t["subcard_hover_border"] if hovered_group else t["subcard_border"]))
            p.setPen(QPen(sub_bd, 1.0))
            p.setBrush(sub_bg)
            p.drawRoundedRect(g_rect, 9.0, 9.0)

            # 子卡标题（左侧 3×11px 来源色竖条 + 高对比标题）
            bar_col = g["color"]
            title_y = y + 6.0
            p.setPen(Qt.NoPen)
            p.setBrush(bar_col)
            p.drawRoundedRect(QRectF(sec_left + 10.0, title_y + 3.5, 3.0, 11.0), 1.5, 1.5)

            p.setFont(hdr_font)
            p.setPen(g.get("title_color", QColor(t["text_primary"])))
            p.drawText(QRectF(sec_left + 19.0, title_y, sec_w - 26.0, 18.0), Qt.AlignVCenter | Qt.AlignLeft, g["title"])

            row_y = y + 26.0
            for r_key, r_lbl, r_val in g["rows"]:
                self._draw_energy_bar(p, g_rect, row_y + 10.0, r_lbl, r_val, self.disp_vals.get(r_key, 0.0), bar_col, t)
                row_y += 20.0
            y += gh

    # ---------- 分区悬停详情浮窗与鼠标交互 ----------
    def _pct_color_hex(self, val: float | None) -> str:
        t = get_theme(self.config.get("theme"))
        if val is None:
            return t["text_muted"]
        if val >= 90:
            return t["danger"]
        if val >= 75:
            return t["warn"]
        return t["text_primary"]

    def _fmt_ago(self, ts: float) -> str:
        if not ts:
            return "尚未同步"
        diff = max(0, int(time.time() - ts))
        if diff < 60:
            return "刚刚"
        if diff < 3600:
            return f"{diff // 60}分钟前"
        return f"{diff // 3600}小时前"

    def _build_tooltip_payload(self, zone: str) -> dict:
        t = get_theme(self.config.get("theme"))
        srcs = t["sources"]
        d = self.data
        agy = d.get("agy") or {}
        studio = d.get("studio") or {}
        plan = d.get("planName") or agy.get("plan") or "Google AI Pro"

        if zone == "star":
            # 纯多源通道总览（不重复展示额度百分比）
            chans = []
            def _ch_str(mode: str, el: float, ts: float, ok: bool) -> tuple[str, str]:
                if not ts and not ok:
                    return "待同步", t["text_muted"]
                tag = "API 直连" if mode in ("api", "cdp+api") else ("后台内核" if mode == "cdp" else "异常")
                col = t["ok"] if mode in ("api", "cdp+api") else (t["cdp"] if mode == "cdp" else t["danger"])
                return f"{tag} · {el}s · {self._fmt_ago(ts)}", col

            if self.config.get("show_gemini", True):
                st, col = _ch_str(d.get("mode", ""), d.get("elapsed", 0), d.get("updatedAt", 0), d.get("currentPct") is not None)
                chans.append({"name": "Gemini", "dotColor": srcs["gemini"], "status": st, "color": col})
            if self.config.get("show_ag_gemini", True) or self.config.get("show_ag_cg", True):
                st, col = _ch_str(agy.get("mode", ""), agy.get("elapsed", 0), agy.get("updatedAt", 0), bool(agy.get("ok")))
                chans.append({"name": "反重力 (AGY)", "dotColor": srcs["ag_gem"], "status": st, "color": col})
            if self.config.get("show_studio", False):
                st, col = _ch_str(studio.get("mode", ""), studio.get("elapsed", 0), studio.get("updatedAt", 0), bool(studio.get("ok")))
                chans.append({"name": "AI Studio (API)", "dotColor": srcs["studio"], "status": st, "color": col})

            freq_txt = format_interval_text(self.config["refresh_seconds"])
            foot = self.status_hint or f"刷新：{freq_txt}  |  透明：{self.config['alpha_pct']}%"
            logged_in, _ = self._login_status()
            return {
                "head": "多源通道总览",
                "sub": f"已登录 · {plan}" if logged_in else "未登录",
                "subDotColor": t["ok"] if logged_in else t["danger"],
                "subColor": t["ok"] if logged_in else t["danger"],
                "channels": chans,
                "modelGroups": [{
                    "group": "快捷交互",
                    "locked": False,
                    "items": [
                        {"name": "单击星核刷新", "depth": ""},
                        {"name": "双击星核冒泡", "depth": ""},
                        {"name": "右键偏好设置", "depth": ""},
                        {"name": "Ctrl+Alt+L 穿透", "depth": ""},
                    ],
                }],
                "foot": foot,
            }

        if zone == "gemini":
            cp, wp = d.get("currentPct"), d.get("weeklyPct")
            c_rst, w_rst = d.get("currentReset") or "--", d.get("weeklyReset") or "--"
            left_m = parse_reset_minutes_left(c_rst, d.get("currentResetTs"))
            c_rst_txt = f"{c_rst}（剩 {format_countdown_cn(left_m)}）" if left_m is not None else f"{c_rst} 重置"
            c_rem = _fmt_credits(d.get("currentRemaining", ""))
            w_rem = _fmt_credits(d.get("weeklyRemaining", ""))

            gm = d.get("geminiModels") or {}
            depths_str = "/".join(gm.get("depths") or ["低", "中", "高"])
            chat_list = gm.get("chat") or ["自动", "4 Hydrogen", "4 Neon", "4 Carbon"]
            task_list = gm.get("task") or []
            task_depths = gm.get("taskDepths") or []
            locked_list = gm.get("locked") or []
            mgroups = [{
                "group": f"对话模式（可选思考深度：{depths_str}）",
                "locked": False,
                "items": [{"name": m, "depth": "自适应" if m in ("自动", "Auto") else depths_str} for m in chat_list],
            }]
            if task_list:
                t_depths_str = "/".join(task_depths)
                t_title = f"任务模式（可选深度：{t_depths_str}）" if t_depths_str else "任务模式"
                mgroups.append({
                    "group": t_title,
                    "locked": False,
                    "items": [
                        {
                            "name": m,
                            "depth": "自适应" if m in ("自动", "Auto") else (t_depths_str or "可用"),
                        }
                        for m in task_list
                    ],
                })
            elif gm.get("hasTask", True):
                mgroups.append({
                    "group": "任务模式（暂无深度选择）",
                    "locked": False,
                    "items": [{"name": "任务模式", "depth": "默认"}],
                })
            if locked_list:
                mgroups.append({
                    "group": "未开放 / 需升级",
                    "locked": True,
                    "items": [{"name": m, "depth": "需升级"} for m in locked_list],
                })

            return {
                "head": "Gemini",
                "dotColor": srcs["gemini"],
                "sub": plan,
                "cards": [
                    {
                        "title": "5 小时已用",
                        "pct": f"{cp:.1f}%" if cp is not None else "未获取",
                        "color": self._pct_color_hex(cp),
                        "qty": f"剩余 {c_rem} Credits" if c_rem else "",
                        "reset": c_rst_txt,
                    },
                    {
                        "title": "每周已用",
                        "pct": f"{wp:.1f}%" if wp is not None else "未获取",
                        "color": self._pct_color_hex(wp),
                        "qty": f"剩余 {w_rem} Credits" if w_rem else "",
                        "reset": f"{w_rst} 重置",
                    },
                ],
                "modelGroups": mgroups,
            }

        if zone == "ag_gem":
            cp, wp = agy.get("gemCurPct"), agy.get("gemWkPct")
            c_rst, w_rst = agy.get("gemCurReset") or "--", agy.get("gemWkReset") or "--"
            left_m = parse_reset_minutes_left(c_rst, agy.get("gemCurResetTs"))
            c_rst_txt = f"{c_rst}（剩 {format_countdown_cn(left_m)}）" if left_m is not None else (f"{c_rst} 重置" if c_rst != "--" else "当前满额")

            models = agy.get("gemModels") or []
            g4 = [m for m in models if "orchestrator" not in m["name"].lower()]
            orch = [m for m in models if "orchestrator" in m["name"].lower()]
            mgroups = []
            if g4:
                mgroups.append({
                    "group": "Gemini 系列（可用 · 含思考深度）",
                    "locked": False,
                    "items": [{"name": m["name"].replace("Gemini ", ""), "depth": " / ".join(m["depths"])} for m in g4],
                })
            if orch:
                mgroups.append({
                    "group": "Orchestrator 系列（可用）",
                    "locked": False,
                    "items": [{"name": m["name"], "depth": " / ".join(m["depths"])} for m in orch],
                })
            if not mgroups:
                mgroups.append({"group": "可用模型", "locked": False, "items": [{"name": "同步后自动解析", "depth": ""}]})

            return {
                "head": "反重力 · Gemini 模型组",
                "dotColor": srcs["ag_gem"],
                "sub": plan,
                "cards": [
                    {
                        "title": "5 小时已用",
                        "pct": f"{cp:.1f}%" if cp is not None else "未获取",
                        "color": self._pct_color_hex(cp),
                        "qty": "",
                        "reset": c_rst_txt,
                    },
                    {
                        "title": "每周已用",
                        "pct": f"{wp:.1f}%" if wp is not None else "未获取",
                        "color": self._pct_color_hex(wp),
                        "qty": "",
                        "reset": f"{w_rst} 重置" if w_rst != "--" else "当前满额",
                    },
                ],
                "modelGroups": mgroups,
            }

        if zone == "ag_cg":
            cp, wp = agy.get("cgCurPct"), agy.get("cgWkPct")
            c_rst, w_rst = agy.get("cgCurReset") or "", agy.get("cgWkReset") or ""
            left_m = parse_reset_minutes_left(c_rst, agy.get("cgCurResetTs"))
            c_rst_txt = f"{c_rst}（剩 {format_countdown_cn(left_m)}）" if left_m is not None else (f"{c_rst} 重置" if c_rst else "当前满额")

            models = agy.get("cgModels") or []
            mgroups = [{
                "group": "Claude & GPT 系列（可用 · 含思考深度）",
                "locked": False,
                "items": [{"name": m["name"], "depth": " / ".join(m["depths"])} for m in models] if models else [{"name": "同步后自动解析", "depth": ""}],
            }]
            return {
                "head": "反重力 · Claude & GPT 模型组",
                "dotColor": srcs["ag_cg"],
                "sub": plan,
                "cards": [
                    {
                        "title": "5 小时已用",
                        "pct": f"{cp:.1f}%" if cp is not None else "未获取",
                        "color": self._pct_color_hex(cp),
                        "qty": "",
                        "reset": c_rst_txt,
                    },
                    {
                        "title": "每周已用",
                        "pct": f"{wp:.1f}%" if wp is not None else "未获取",
                        "color": self._pct_color_hex(wp),
                        "qty": "",
                        "reset": f"{w_rst} 重置" if w_rst else "当前满额",
                    },
                ],
                "modelGroups": mgroups,
            }

        # AI Studio
        tier = studio.get("tier") or "免费层级"
        top_u = studio.get("topUsage") or []
        peak_pct = studio.get("peakPct")
        peak_metric = studio.get("peakMetric")
        if not peak_metric and top_u:
            q0 = str(top_u[0].get("qty") or "").upper()
            peak_metric = "TPM" if q0.startswith("TPM") else ("RPM" if q0.startswith("RPM") else "RPD")
        peak_metric = peak_metric or "RPD"

        left_title = "24h 速率峰值" if (top_u and peak_metric in ("TPM", "RPM")) else "今日 API 用量"
        if top_u:
            top0 = top_u[0]
            top0_name = top0.get("name") or "模型"
            top0_qty = top0.get("qty") or ""
            if not top0_qty:
                if top0.get("rpdRaw"):
                    top0_qty = f"RPD {top0['rpdRaw']}"
                elif top0.get("tpmRaw"):
                    top0_qty = f"TPM {top0['tpmRaw']}"
                elif top0.get("rpmRaw"):
                    top0_qty = f"RPM {top0['rpmRaw']}"
            left_sub = f"{top0_name} · {top0_qty}" if top0_qty else top0_name
            left_pct_val = peak_pct if peak_pct is not None else top0.get("pct", 0)
            left_pct_str = f"{left_pct_val:.1f}%"
            left_col = self._pct_color_hex(left_pct_val)
            left_rst = top0.get("reset") or "太平洋时间 00:00 重置"
        else:
            left_pct_str = f"{peak_pct:.1f}%" if peak_pct is not None else "0.0%"
            left_col = t["text_primary"]
            left_sub = "今日暂无 API 调用记录"
            left_rst = "太平洋时间 00:00 重置"

        cards = [
            {
                "title": left_title,
                "pct": left_pct_str,
                "color": left_col,
                "qty": left_sub,
                "reset": left_rst,
            },
            {
                "title": "模型统计",
                "pct": f"{studio.get('availCount', 0)} 可用",
                "color": srcs["studio"],
                "qty": f"{studio.get('lockedCount', 0)} 个当前层级未开放",
                "reset": "按最新主力自动排序",
            },
        ]

        usage_rows = []
        for item in top_u:
            parts = []
            if item.get("rpdRaw"):
                parts.append(f"RPD {item['rpdRaw']}")
            if item.get("rpmRaw"):
                parts.append(f"RPM {item['rpmRaw']}")
            if item.get("tpmRaw"):
                parts.append(f"TPM {item['tpmRaw']}")
            if not parts and item.get("qty"):
                parts.append(str(item["qty"]))
            ipct = item.get("pct", 0)
            usage_rows.append({
                "name": item.get("name", "模型"),
                "pct": ipct,
                "color": self._pct_color_hex(ipct),
                "detail": " · ".join(parts) if parts else "已调用",
            })

        av = studio.get("availModels") or []
        lk = studio.get("lockedModels") or []
        mgroups = []
        if av:
            mgroups.append({
                "group": f"最新主力可用（共 {studio.get('availCount', len(av))} 个）",
                "locked": False,
                "items": [{"name": m["name"], "depth": m.get("limit", "")} for m in av],
            })
        if lk:
            mgroups.append({
                "group": f"当前层级未开放（共 {studio.get('lockedCount', len(lk))} 个）",
                "locked": True,
                "items": [{"name": m["name"], "depth": "限额 0"} for m in lk],
            })
        return {
            "head": "AI Studio API 速率限制",
            "dotColor": srcs["studio"],
            "sub": tier,
            "cards": cards,
            "usageDetails": usage_rows,
            "modelGroups": mgroups,
        }

    def _detect_hover_zone(self, pos: QPointF) -> str:
        if self._star_rect.contains(pos):
            return "star"
        for k, rect in self._group_rects.items():
            if rect.contains(pos):
                return k
        groups = self._enabled_groups()
        return groups[0]["key"] if groups else "star"

    def _refresh_tooltip(self):
        if not self.hovering or self._drag_offset is not None or self.config["locked"]:
            return
        zone = self.hover_zone or "star"
        self.tooltip.set_payload_and_show(self._build_tooltip_payload(zone), self._card_global_rect())

    def enterEvent(self, event):
        self.hovering = True
        try:
            self.hover_zone = self._detect_hover_zone(event.position())
        except Exception:
            self.hover_zone = "star"
        self._refresh_tooltip()
        self.update()

    def leaveEvent(self, _event):
        self.hovering = False
        self.hover_star = False
        self.hover_zone = None
        self.tooltip.hide()
        self.update()

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            pos = event.position()
            if self._star_rect.contains(pos):
                self._star_click_timer.start(220)
                return
            self._drag_offset = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            self.tooltip.hide()
        elif event.button() == Qt.RightButton:
            self.tooltip.hide()
            self.card_menu.exec(QCursor.pos())

    def mouseDoubleClickEvent(self, event):
        if event.button() == Qt.LeftButton and self._star_rect.contains(event.position()):
            self._star_click_timer.stop()
            self.poke_hakimi()

    def mouseMoveEvent(self, event):
        if self._drag_offset is not None and (event.buttons() & Qt.LeftButton):
            self.move(event.globalPosition().toPoint() - self._drag_offset)
            return
        pos = event.position()
        in_star = self._star_rect.contains(pos)
        new_zone = self._detect_hover_zone(pos)
        changed = (in_star != self.hover_star) or (new_zone != self.hover_zone)
        if in_star != self.hover_star:
            self.hover_star = in_star
            self.setCursor(Qt.PointingHandCursor if in_star else Qt.ArrowCursor)
        if new_zone != self.hover_zone:
            self.hover_zone = new_zone
            self._refresh_tooltip()
        if changed:
            self.update()

    def mouseReleaseEvent(self, _event):
        if self._drag_offset is not None:
            self._drag_offset = None
            self.config["x"] = self.x()
            self.config["y"] = self.y()
            self._save_config()

    def wheelEvent(self, event):
        step = 5 if event.angleDelta().y() > 0 else -5
        self.set_alpha(self.config["alpha_pct"] + step)
        if self.settings_win.isVisible():
            self.settings_win.sync_from_config()
        self._refresh_tooltip()

    # ---------- 哈基米梦境思考气泡逻辑 ----------
    def poke_hakimi(self):
        t = get_theme(self.config.get("theme"))
        srcs = t["sources"]
        d = self.data
        agy = d.get("agy") or {}
        studio = d.get("studio") or {}

        items: list[dict] = []
        vals: list[float] = []
        primary_vals: list[float] = []
        left_cands: list[tuple[int, str]] = []

        if self.config.get("show_gemini", True):
            cp = d.get("currentPct")
            items.append({
                "tag": "Gemini · 5h",
                "color": srcs["gemini"],
                "val": f"{cp:.1f}%" if cp is not None else "--",
                "delta": "",
                "val_color": self._pct_color_hex(cp),
            })
            if cp is not None:
                vals.append(float(cp))
                primary_vals.append(float(cp))
            lm = parse_reset_minutes_left(d.get("currentReset", ""), d.get("currentResetTs"))
            if lm is not None:
                left_cands.append((lm, "Gemini"))

        if self.config.get("show_ag_gemini", True):
            ag_cp = agy.get("gemCurPct")
            items.append({
                "tag": "反重力·Gem · 5h",
                "color": srcs["ag_gem"],
                "val": f"{ag_cp:.1f}%" if ag_cp is not None else "--",
                "delta": "",
                "val_color": self._pct_color_hex(ag_cp),
            })
            if ag_cp is not None:
                vals.append(float(ag_cp))
                primary_vals.append(float(ag_cp))
            lm = parse_reset_minutes_left(agy.get("gemCurReset", ""), agy.get("gemCurResetTs"))
            if lm is not None:
                left_cands.append((lm, "反重力·Gem"))

        if self.config.get("show_ag_cg", True):
            cg_cp = agy.get("cgCurPct")
            items.append({
                "tag": "反重力·C&G · 5h",
                "color": srcs["ag_cg"],
                "val": f"{cg_cp:.1f}%" if cg_cp is not None else "--",
                "delta": "",
                "val_color": self._pct_color_hex(cg_cp),
            })
            if cg_cp is not None:
                vals.append(float(cg_cp))
                primary_vals.append(float(cg_cp))
            lm = parse_reset_minutes_left(agy.get("cgCurReset", ""), agy.get("cgCurResetTs"))
            if lm is not None:
                left_cands.append((lm, "反重力·C&G"))

        if self.config.get("show_studio", False):
            sp = studio.get("peakPct")
            items.append({
                "tag": "AI Studio · 今日",
                "color": srcs["studio"],
                "val": f"{sp:.1f}%" if sp is not None else "--",
                "delta": "",
                "val_color": self._pct_color_hex(sp),
            })
            if sp is not None:
                vals.append(float(sp))

        has_primary_src = bool(
            self.config.get("show_gemini", True)
            or self.config.get("show_ag_gemini", True)
            or self.config.get("show_ag_cg", True)
        )
        if has_primary_src:
            max_pct = max(primary_vals) if primary_vals else 0.0
        else:
            max_pct = max(vals) if vals else 0.0
        self._last_activity_ts = time.time()
        if not vals:
            msg = self.dialogue.render("poke_unauth")
        elif left_cands:
            left_m, near_label = min(left_cands, key=lambda x: x[0])
            if left_m <= 45 and max_pct >= 50:
                msg = self.dialogue.render(
                    "poke_near_reset",
                    near_label=near_label,
                    countdown=format_countdown_cn(left_m),
                    left_min=left_m,
                )
            else:
                msg = self.dialogue.render(
                    "poke_normal",
                    near_label=near_label,
                    countdown=format_countdown_cn(left_m),
                    left_min=left_m,
                )
        else:
            msg = self.dialogue.render("poke_steady")

        theme = "danger" if max_pct >= 90 else ("warn" if max_pct >= 75 else "normal")
        self._show_bubble(msg, theme=theme, hold_sec=4.8, items=items, priority="manual")

    def _on_idle_check_tick(self):
        if not self.config.get("bubble_enabled", True) or not self.config.get("bubble_on_idle", True):
            return
        if self.config.get("locked", False) or self.bubble._state != "hidden":
            return
        logged_in, _ = self._login_status()
        if not logged_in:
            return
        idle_min = float(self.dialogue.get_setting("idle_interval_min", 45) or 45)
        if idle_min <= 0:
            return
        now_ts = time.time()
        elapsed_min = int((now_ts - self._last_activity_ts) // 60)
        if (now_ts - self._last_activity_ts) >= idle_min * 60.0:
            self._last_activity_ts = now_ts
            msg = self.dialogue.render("idle_companion", idle_min=elapsed_min)
            if msg:
                self._show_bubble(msg, theme="normal", hold_sec=4.2, priority="auto")

    def _is_quota_reset(self, old_pct, new_pct, old_ts, new_ts, min_jump_sec: int) -> bool:
        if old_pct is None or new_pct is None or old_pct < 5:
            return False
        # 优先：重置时间戳明显向后推进 + 用量回落
        if old_ts and new_ts and (new_ts - old_ts) >= min_jump_sec and new_pct < old_pct:
            return True
        # 兜底（无时间戳时）：重置前 ≥ 10% 且掉回 0% 或骤降 ≥ 20%
        if not (old_ts and new_ts) and old_pct >= 10 and (new_pct == 0 or old_pct - new_pct >= 20):
            return True
        return False

    def _evaluate_dream_bubbles(self, old_data: dict, new_data: dict):
        if not self.config["bubble_enabled"]:
            return

        t = get_theme(self.config.get("theme"))
        srcs = t["sources"]
        old_agy = old_data.get("agy") or {}
        new_agy = new_data.get("agy") or {}
        sources = []
        if self.config.get("show_gemini", True):
            sources.append((
                "gem", "Gemini", srcs["gemini"],
                old_data.get("currentPct"), new_data.get("currentPct"),
                old_data.get("currentResetTs"), new_data.get("currentResetTs"),
                new_data.get("currentReset", ""),
                old_data.get("weeklyPct"), new_data.get("weeklyPct"),
                old_data.get("weeklyResetTs"), new_data.get("weeklyResetTs"),
                new_data.get("weeklyReset", ""),
            ))
        if self.config.get("show_ag_gemini", True):
            sources.append((
                "ag_gem", "反重力·Gem", srcs["ag_gem"],
                old_agy.get("gemCurPct"), new_agy.get("gemCurPct"),
                old_agy.get("gemCurResetTs"), new_agy.get("gemCurResetTs"),
                new_agy.get("gemCurReset", ""),
                old_agy.get("gemWkPct"), new_agy.get("gemWkPct"),
                old_agy.get("gemWkResetTs"), new_agy.get("gemWkResetTs"),
                new_agy.get("gemWkReset", ""),
            ))
        if self.config.get("show_ag_cg", True):
            sources.append((
                "ag_cg", "反重力·C&G", srcs["ag_cg"],
                old_agy.get("cgCurPct"), new_agy.get("cgCurPct"),
                old_agy.get("cgCurResetTs"), new_agy.get("cgCurResetTs"),
                new_agy.get("cgCurReset", ""),
                old_agy.get("cgWkPct"), new_agy.get("cgWkPct"),
                old_agy.get("cgWkResetTs"), new_agy.get("cgWkResetTs"),
                new_agy.get("cgWkReset", ""),
            ))

        events: list[dict] = []
        covered_metrics: set[str] = set()
        pending_changes: list[dict] = []

        for (
            src_key, src_label, src_color,
            old_c, new_c, old_c_ts, new_c_ts, c_rst,
            old_w, new_w, old_w_ts, new_w_ts, _w_rst,
        ) in sources:
            left_m = parse_reset_minutes_left(c_rst, new_c_ts)

            # 1. 额度重置庆祝（基于重置时间戳跳变 + 回落双锚点）
            if self.config["bubble_on_reset"]:
                if self._is_quota_reset(old_w, new_w, old_w_ts, new_w_ts, 86400):
                    self._warned_flags.discard((f"{src_key}_wk", 75))
                    self._warned_flags.discard((f"{src_key}_wk", 90))
                    covered_metrics.add(f"{src_key}_wk")
                    events.append({
                        "theme": "celebrate",
                        "tag": f"{src_label} · 本周",
                        "color": src_color,
                        "val": "满血复活",
                        "delta": "已重置",
                        "val_color": t["ok"],
                        "delta_color": t["ok"],
                        "_source_key": src_key,
                        "single_msg": self.dialogue.render("reset_wk", source=src_label, pct=f"{new_w:g}%"),
                    })
                if self._is_quota_reset(old_c, new_c, old_c_ts, new_c_ts, 3600):
                    self._warned_flags.discard((f"{src_key}_cur", 75))
                    self._warned_flags.discard((f"{src_key}_cur", 90))
                    covered_metrics.add(f"{src_key}_cur")
                    events.append({
                        "theme": "celebrate",
                        "tag": f"{src_label} · 5h",
                        "color": src_color,
                        "val": "满血复活",
                        "delta": "已重置",
                        "val_color": t["ok"],
                        "delta_color": t["ok"],
                        "_source_key": src_key,
                        "single_msg": self.dialogue.render("reset_5h", source=src_label, pct=f"{new_c:g}%"),
                    })

            # 2. 高额预警（75%・90%）
            if self.config["bubble_on_warn"]:
                for m_key, sub_label, val in ((f"{src_key}_cur", "5h", new_c), (f"{src_key}_wk", "本周", new_w)):
                    if val is None:
                        continue
                    if val < 70:
                        self._warned_flags.discard((m_key, 75))
                        self._warned_flags.discard((m_key, 90))
                    if val >= 90 and (m_key, 90) not in self._warned_flags:
                        self._warned_flags.add((m_key, 90))
                        self._warned_flags.add((m_key, 75))
                        covered_metrics.add(m_key)
                        events.append({
                            "theme": "danger",
                            "tag": f"{src_label} · {sub_label}",
                            "color": src_color,
                            "val": f"{val:g}% 高危",
                            "delta": "",
                            "val_color": t["danger"],
                            "_source_key": src_key,
                            "single_msg": self.dialogue.render(
                                "warn_90",
                                source=f"{src_label} {sub_label}",
                                pct=f"{val:g}%",
                                left_min=left_m if left_m is not None else "",
                                countdown=format_countdown_cn(left_m) if left_m is not None else "",
                            ),
                        })
                    elif 75 <= val < 90 and (m_key, 75) not in self._warned_flags:
                        self._warned_flags.add((m_key, 75))
                        covered_metrics.add(m_key)
                        events.append({
                            "theme": "warn",
                            "tag": f"{src_label} · {sub_label}",
                            "color": src_color,
                            "val": f"{val:g}% 预警",
                            "delta": "",
                            "val_color": t["warn"],
                            "_source_key": src_key,
                            "single_msg": self.dialogue.render(
                                "warn_75",
                                source=f"{src_label} {sub_label}",
                                pct=f"{val:g}%",
                                left_min=left_m if left_m is not None else "",
                                countdown=format_countdown_cn(left_m) if left_m is not None else "",
                            ),
                        })

            # 3. 5h 重置倒计时坚持提醒
            if self.config["bubble_on_countdown"] and new_c is not None and new_c >= 50 and left_m is not None and 1 <= left_m <= 30:
                rst_token = str(c_rst or new_c_ts or "")
                if rst_token and self._countdown_notified_resets.get(src_key) != rst_token:
                    self._countdown_notified_resets[src_key] = rst_token
                    events.append({
                        "theme": "normal",
                        "tag": f"{src_label} · 5h",
                        "color": src_color,
                        "val": f"剩 {left_m} 分钟重置",
                        "delta": f"{new_c:g}%",
                        "val_color": t["bubble_delta"],
                        "delta_color": t["text_primary"],
                        "_source_key": src_key,
                        "single_msg": self.dialogue.render(
                            "countdown",
                            source=src_label,
                            pct=f"{new_c:g}%",
                            left_min=left_m,
                            countdown=format_countdown_cn(left_m),
                        ),
                    })

            # 4. 收集本源 5h / 本周用量上涨变动
            if self.config["bubble_on_change"]:
                cur_up = (
                    old_c is not None and new_c is not None and new_c > old_c
                    and f"{src_key}_cur" not in covered_metrics
                )
                wk_up = (
                    old_w is not None and new_w is not None and new_w > old_w
                    and f"{src_key}_wk" not in covered_metrics
                )
                if cur_up:
                    dc = round(new_c - old_c, 1)
                    d_str = f"+{dc:g}%"
                    pending_changes.append({
                        "theme": "normal",
                        "tag": f"{src_label} · 5h",
                        "color": src_color,
                        "val": f"{new_c:g}%",
                        "delta": d_str,
                        "val_color": t["text_primary"],
                        "delta_color": t["bubble_delta"],
                        "_source_key": src_key,
                        "_src": f"{src_label} 5h",
                        "_pct": f"{new_c:g}%",
                        "_delta": d_str,
                        "single_msg": self.dialogue.render(
                            "change_big" if dc >= 4 else "change_small",
                            source=src_label,
                            scope="5h",
                            pct=f"{new_c:g}%",
                            delta=d_str,
                        ),
                    })
                if wk_up:
                    dw = round(new_w - old_w, 1)
                    d_str = f"+{dw:g}%"
                    pending_changes.append({
                        "theme": "normal",
                        "tag": f"{src_label} · 本周",
                        "color": src_color,
                        "val": f"{new_w:g}%",
                        "delta": d_str,
                        "val_color": t["text_primary"],
                        "delta_color": t["bubble_delta"],
                        "_source_key": src_key,
                        "_src": f"{src_label} 本周",
                        "_pct": f"{new_w:g}%",
                        "_delta": d_str,
                        "single_msg": self.dialogue.render(
                            "change_big" if dw >= 4 else "change_small",
                            source=f"{src_label} 本周",
                            scope="本周",
                            pct=f"{new_w:g}%",
                            delta=d_str,
                        ),
                    })

        is_streak_hit = False
        if pending_changes:
            now_ts = time.time()
            self._last_activity_ts = now_ts
            streak_win = float(self.dialogue.get_setting("streak_window_sec", 300) or 300)
            streak_thr = int(self.dialogue.get_setting("streak_threshold", 3) or 3)
            if self._last_usage_ts > 0 and (now_ts - self._last_usage_ts) <= streak_win:
                self._usage_streak += 1
            else:
                self._usage_streak = 1
            self._last_usage_ts = now_ts
            is_streak_hit = self._usage_streak >= streak_thr and (
                self._usage_streak == streak_thr or (self._usage_streak - streak_thr) % 2 == 0
            )

            ref_sec = int(self.config.get("refresh_seconds", 30) or 0)
            change_cooldown = 0.0 if ref_sec <= 0 else max(10.0, ref_sec * 0.85)
            if now_ts - self._last_change_bubble_ts >= change_cooldown:
                self._last_change_bubble_ts = now_ts
                if is_streak_hit and len(pending_changes) == 1:
                    pc = pending_changes[0]
                    pc["single_msg"] = self.dialogue.render(
                        "streak",
                        streak=self._usage_streak,
                        source=pc.get("_src", pc["tag"]),
                        pct=pc.get("_pct", pc["val"]),
                        delta=pc.get("_delta", pc.get("delta", "")),
                    )
                events.extend(pending_changes)

        if not events:
            return

        self._last_activity_ts = time.time()
        rank = {"normal": 0, "celebrate": 1, "warn": 2, "danger": 3}
        top_theme = max(events, key=lambda e: rank[e["theme"]])["theme"]
        items = [
            {
                "tag": e["tag"],
                "color": e["color"],
                "val": e["val"],
                "delta": e.get("delta", ""),
                "val_color": e.get("val_color", t["text_primary"]),
                "delta_color": e.get("delta_color", t["bubble_delta"]),
            }
            for e in events
        ]

        if len(events) == 1:
            msg = events[0]["single_msg"]
            hold_sec = 5.2 if top_theme in ("danger", "celebrate") else (5.0 if top_theme == "warn" else 4.6)
        else:
            distinct_sources = len({e.get("_source_key") for e in events if e.get("_source_key")})
            if top_theme == "danger":
                msg = self.dialogue.render("multi_danger", count=len(events))
            elif top_theme == "warn":
                msg = self.dialogue.render("multi_warn", count=len(events))
            elif top_theme == "celebrate":
                msg = self.dialogue.render("multi_celebrate", count=len(events))
            elif is_streak_hit and pending_changes:
                pc0 = pending_changes[0]
                msg = self.dialogue.render(
                    "streak",
                    streak=self._usage_streak,
                    source=f"{distinct_sources} 处星域" if distinct_sources >= 2 else pc0.get("_src", pc0["tag"]),
                    pct=pc0.get("_pct", pc0["val"]),
                    delta=pc0.get("_delta", ""),
                )
            elif distinct_sources >= 2:
                msg = self.dialogue.render("change_multi", count=distinct_sources)
            else:
                msg = events[0]["single_msg"]
            hold_sec = min(6.2, 4.6 + 0.45 * (len(events) - 1))

        self._show_bubble(msg, theme=top_theme, hold_sec=hold_sec, items=items, priority="auto")

    # ---------- 同步与登录 ----------
    def _is_login_window_open(self) -> bool:
        return self._login_proc is not None and self._login_proc.poll() is None

    def open_login_window(self):
        if not self.browser_path:
            self.status_hint = "未检测到 Edge 或 Chrome"
            self._refresh_tooltip()
            return
        write_log("打开登录窗口（强杀后台内核并清空旧 API 会话）")
        self.engine.force_stop()
        self.engine.clear_all_sessions()
        time.sleep(0.25)
        self.status_hint = "登录完成后请关闭浏览器，再单击星核刷新"
        self._refresh_tooltip()
        try:
            self._login_proc = subprocess.Popen(
                [
                    self.browser_path,
                    f"--user-data-dir={PROFILE_DIR}",
                    "--disable-background-mode",
                    "--disable-component-update",
                    "--disable-background-networking",
                    "--disk-cache-size=10485760",
                    "--disable-default-apps",
                    "--no-first-run",
                    GEMINI_URL,
                ],
                stdin=subprocess.DEVNULL,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            write_log(f"登录浏览器已启动 PID={self._login_proc.pid}")
        except Exception as e:
            self._login_proc = None
            write_log(f"打开登录窗口失败: {e}\n{traceback.format_exc()}")
            self.status_hint = f"打开浏览器失败: {e}"
            self._refresh_tooltip()

    def _on_auto_refresh_tick(self):
        if self._is_login_window_open():
            return
        if not self.busy and (PROFILE_DIR.exists() or self.engine.api_session):
            self.trigger_refresh()

    def trigger_refresh(self, manual: bool = False, force_model_sync: bool = False):
        if self._is_login_window_open():
            if manual:
                self.status_hint = "请先关闭登录浏览器窗口后再刷新"
                self._refresh_tooltip()
                self.update()
            return
        if self.busy:
            if force_model_sync:
                self._pending_model_sync = True
                self.status_hint = "当前同步完成后将自动校准模型..."
                self._refresh_tooltip()
                self.update()
            return
        self.busy = True
        self.manual_busy = bool(manual)
        if force_model_sync:
            self._pending_model_sync = False
        self.status_hint = "正在校准 Gemini 模型列表..." if force_model_sync else "正在同步多源额度..."
        self._refresh_tooltip()
        keep_warm = self.config["keep_warm"]
        want_gem = self.config.get("show_gemini", True)
        want_agy = self.config.get("show_ag_gemini", True) or self.config.get("show_ag_cg", True)
        want_studio = self.config.get("show_studio", False)
        models_ts = float(self.data.get("geminiModelsUpdatedAt") or 0)
        force_gemini_cdp = want_gem and (force_model_sync or (time.time() - models_ts >= 86400))
        force_studio_cdp = want_studio and (manual or force_model_sync)
        studio_usage_interval_min = int(self.config.get("studio_usage_interval_min", 5))

        def worker():
            try:
                res = self.engine.fetch_all(
                    want_gemini=want_gem,
                    want_agy=want_agy,
                    want_studio=want_studio,
                    keep_warm=keep_warm,
                    on_stage=lambda s: self.signals.stage.emit(s),
                    force_gemini_cdp=force_gemini_cdp,
                    force_studio_cdp=force_studio_cdp,
                    studio_usage_interval_min=studio_usage_interval_min,
                )
            except Exception as e:
                write_log(f"worker 未捕获异常: {e}\n{traceback.format_exc()}")
                res = {"ok": False, "error": f"内部错误: {e}"}
            self.signals.done.emit(res)

        threading.Thread(target=worker, daemon=True).start()

    def _on_stage(self, text: str):
        self.status_hint = text
        self._refresh_tooltip()

    def _on_refresh_done(self, res: dict):
        self.busy = False
        self.manual_busy = False
        self._login_proc: subprocess.Popen | None = None
        if res.get("ok"):
            self.has_error = False
            old_snapshot = dict(self.data)
            g = res.get("gemini")
            if isinstance(g, dict) and g.get("ok"):
                self.data.update({
                    "currentPct": g.get("currentPct"),
                    "currentReset": g.get("currentReset") or self.data.get("currentReset", ""),
                    "currentResetTs": g.get("currentResetTs") or self.data.get("currentResetTs"),
                    "currentRemaining": g.get("currentRemaining") or self.data.get("currentRemaining", ""),
                    "weeklyPct": g.get("weeklyPct"),
                    "weeklyReset": g.get("weeklyReset") or self.data.get("weeklyReset", ""),
                    "weeklyResetTs": g.get("weeklyResetTs") or self.data.get("weeklyResetTs"),
                    "weeklyRemaining": g.get("weeklyRemaining") or self.data.get("weeklyRemaining", ""),
                    "updatedAt": time.time(),
                    "elapsed": g.get("elapsed", 0),
                    "mode": g.get("mode", ""),
                })
                if g.get("geminiModels"):
                    self.data["geminiModels"] = g["geminiModels"]
                    self.data["geminiModelsUpdatedAt"] = time.time()
                    gm = g["geminiModels"]
                    chat_names = gm.get("chat") or []
                    task_names = gm.get("task") or []
                    locked_names = gm.get("locked") or []
                    write_log(
                        f"Gemini 模型列表已校准: chat={len(chat_names)} {chat_names}, "
                        f"task={len(task_names)} {task_names}, locked={len(locked_names)} {locked_names}"
                    )

            a = res.get("agy")
            if isinstance(a, dict) and a.get("ok"):
                self.data["agy"] = a
                if a.get("plan"):
                    self.data["planName"] = a["plan"]

            s = res.get("studio")
            if isinstance(s, dict) and s.get("ok"):
                self.data["studio"] = s

            self._save_data()
            self.status_hint = ""
            self._evaluate_dream_bubbles(old_snapshot, self.data)
        else:
            if self._is_login_window_open():
                self.status_hint = "登录完成后请关闭浏览器，再单击星核刷新"
            else:
                self.has_error = True
                self.status_hint = res.get("error", "同步失败")

        if self.settings_win.isVisible():
            self.settings_win.sync_from_config()
        self._refresh_tooltip()
        self.update()
        if self._pending_model_sync:
            self._pending_model_sync = False
            QTimer.singleShot(150, lambda: self.trigger_refresh(manual=True, force_model_sync=True))

    def _on_exit(self):
        self._unregister_global_hotkey()
        self.topmost_timer.stop()
        self.tooltip.hide()
        self.bubble.hide()
        self.settings_win.hide()
        self.tray.hide()
        self.engine.stop()
        cleanup_orphan_headless_fast()
        QApplication.quit()


def main():
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)
    w = GeminiQuotaWidget()
    w.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()