#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
████████╗██████╗  ██████╗ ██╗  ██╗██╗   ██╗
╚══██╔══╝██╔══██╗██╔═══██╗╚██╗██╔╝╚██╗ ██╔╝
   ██║   ██████╔╝██║   ██║ ╚███╔╝  ╚████╔╝
   ██║   ██╔══██╗██║   ██║ ██╔██╗   ╚██╔╝
   ██║   ██║  ██║╚██████╔╝██╔╝ ██╗   ██║
   ╚═╝   ╚═╝  ╚═╝ ╚═════╝ ╚═╝  ╚═╝   ╚═╝

Troxy v1.0.0  — Tor + Proxy IP Rotation Tool
Cross-platform: Linux & Termux (Android)
"""

# ══════════════════════════════════════════════════════════════════
#  IMPORTS & DEPENDENCY VERIFICATION
# ══════════════════════════════════════════════════════════════════

import sys
import os
import re
import time
import signal
import random
import platform
import threading
import subprocess
import datetime
import textwrap
from typing import Optional, Dict, List

# ── Dependency guard ────────────────────────────────────────────────
_MISSING: List[str] = []
for _mod, _pkg in [
    ("requests", "requests"),
    ("socks",    "pysocks"),
    ("stem",     "stem"),
    ("colorama", "colorama"),
]:
    try:
        __import__(_mod)
    except ImportError:
        _MISSING.append(_pkg)

if _MISSING:
    print(f"\n  [!] Missing Python packages: {', '.join(_MISSING)}")
    print(f"  [*] Install with: pip install {' '.join(_MISSING)}\n")
    sys.exit(1)

import requests
from stem import Signal
from stem.control import Controller
from colorama import init as _colorama_init, Fore, Style

_colorama_init(autoreset=True)

# ══════════════════════════════════════════════════════════════════
#  CONSTANTS
# ══════════════════════════════════════════════════════════════════

VERSION            = "1.0.0"
TOR_SOCKS_HOST     = "127.0.0.1"
TOR_SOCKS_PORT     = 9050
TOR_CTRL_HOST      = "127.0.0.1"
TOR_CTRL_PORT      = 9051
NEWNYM_DELAY       = 5        # seconds: wait for Tor to build new circuit
REQUEST_TIMEOUT    = 15       # seconds: HTTP request timeout
MAX_IP_RETRIES     = 5        # retries for IP verification

BASE_DIR           = os.path.dirname(os.path.abspath(__file__))
QUOTES_FILE        = os.path.join(BASE_DIR, "quotes.txt")

TROXY_BLOCK_START  = "# ╔═ Troxy Session ════════════════════════════╗"
TROXY_BLOCK_END    = "# ╚═ Troxy Session End ════════════════════════╝"

IP_CHECK_URLS = [
    "https://api.ipify.org",
    "https://icanhazip.com",
    "https://checkip.amazonaws.com",
    "https://ipecho.net/plain",
]

# SOCKS5h: the 'h' forces remote DNS resolution → prevents DNS leaks
PROXIES = {
    "http":  f"socks5h://{TOR_SOCKS_HOST}:{TOR_SOCKS_PORT}",
    "https": f"socks5h://{TOR_SOCKS_HOST}:{TOR_SOCKS_PORT}",
}

TORRC_SEARCH_PATHS = [
    "/etc/tor/torrc",
    "/usr/local/etc/tor/torrc",
    "/data/data/com.termux/files/usr/etc/tor/torrc",   # Termux
    os.path.expanduser("~/.torrc"),
    "/etc/torrc",
    "/usr/share/tor/tor-service-defaults-torrc",
]

# ── Logging mode constants ──────────────────────────────────────────
LOG_VERBOSE = 1
LOG_MINIMAL = 2
LOG_SILENT  = 3

# ── ANSI Rainbow palette ────────────────────────────────────────────
_RAINBOW = [
    "\033[91m",  # Bright Red
    "\033[33m",  # Yellow
    "\033[92m",  # Bright Green
    "\033[96m",  # Bright Cyan
    "\033[94m",  # Bright Blue
    "\033[95m",  # Bright Magenta
    "\033[31m",  # Red
    "\033[93m",  # Bright Yellow
]
_RST  = "\033[0m"
_BOLD = "\033[1m"

# ── Country table (index, ISO-2, full name) ─────────────────────────
COUNTRIES = [
    ( 1, "US", "United States"),        ( 2, "DE", "Germany"),
    ( 3, "GB", "United Kingdom"),       ( 4, "JP", "Japan"),
    ( 5, "FR", "France"),               ( 6, "NL", "Netherlands"),
    ( 7, "SE", "Sweden"),               ( 8, "CH", "Switzerland"),
    ( 9, "NO", "Norway"),               (10, "FI", "Finland"),
    (11, "DK", "Denmark"),              (12, "CA", "Canada"),
    (13, "AU", "Australia"),            (14, "NZ", "New Zealand"),
    (15, "SG", "Singapore"),            (16, "HK", "Hong Kong"),
    (17, "AT", "Austria"),              (18, "BE", "Belgium"),
    (19, "CZ", "Czech Republic"),       (20, "PL", "Poland"),
    (21, "RO", "Romania"),              (22, "HU", "Hungary"),
    (23, "IT", "Italy"),                (24, "ES", "Spain"),
    (25, "PT", "Portugal"),             (26, "GR", "Greece"),
    (27, "BG", "Bulgaria"),             (28, "UA", "Ukraine"),
    (29, "RS", "Serbia"),               (30, "LT", "Lithuania"),
    (31, "LV", "Latvia"),               (32, "EE", "Estonia"),
    (33, "SK", "Slovakia"),             (34, "SI", "Slovenia"),
    (35, "HR", "Croatia"),              (36, "LU", "Luxembourg"),
    (37, "IS", "Iceland"),              (38, "MT", "Malta"),
    (39, "CY", "Cyprus"),               (40, "TR", "Turkey"),
    (41, "RU", "Russia"),               (42, "BY", "Belarus"),
    (43, "MD", "Moldova"),              (44, "AM", "Armenia"),
    (45, "GE", "Georgia"),              (46, "AZ", "Azerbaijan"),
    (47, "KZ", "Kazakhstan"),           (48, "UZ", "Uzbekistan"),
    (49, "TH", "Thailand"),             (50, "KR", "South Korea"),
    (51, "TW", "Taiwan"),               (52, "IN", "India"),
    (53, "ID", "Indonesia"),            (54, "MY", "Malaysia"),
    (55, "PH", "Philippines"),          (56, "VN", "Vietnam"),
    (57, "BD", "Bangladesh"),           (58, "PK", "Pakistan"),
    (59, "LK", "Sri Lanka"),            (60, "NP", "Nepal"),
    (61, "BR", "Brazil"),               (62, "AR", "Argentina"),
    (63, "CL", "Chile"),                (64, "CO", "Colombia"),
    (65, "PE", "Peru"),                 (66, "MX", "Mexico"),
    (67, "ZA", "South Africa"),         (68, "NG", "Nigeria"),
    (69, "EG", "Egypt"),                (70, "KE", "Kenya"),
    (71, "GH", "Ghana"),                (72, "MA", "Morocco"),
    (73, "TN", "Tunisia"),              (74, "IL", "Israel"),
    (75, "AE", "United Arab Emirates"), (76, "SA", "Saudi Arabia"),
    (77, "MN", "Mongolia"),             (78, "IR", "Iran"),
]

# ══════════════════════════════════════════════════════════════════
#  GLOBAL STATE
# ══════════════════════════════════════════════════════════════════

_stop_event       = threading.Event()
_config: Dict     = {}
_original_torrc   = ""          # snapshot of torrc before Troxy touched it
_torrc_path: Optional[str] = None
_torrc_modified   = False
_ipv6_disabled    = False
_rotation_count   = 0
_start_time: Optional[float] = None
_spinner_idx      = 0
_spinner_chars    = ["⠋","⠙","⠹","⠸","⠼","⠴","⠦","⠧","⠇","⠏"]

# ══════════════════════════════════════════════════════════════════
#  DISPLAY UTILITIES
# ══════════════════════════════════════════════════════════════════

_BANNER = r"""
  ████████╗██████╗  ██████╗ ██╗  ██╗██╗   ██╗
  ╚══██╔══╝██╔══██╗██╔═══██╗╚██╗██╔╝╚██╗ ██╔╝
     ██║   ██████╔╝██║   ██║ ╚███╔╝  ╚████╔╝
     ██║   ██╔══██╗██║   ██║ ██╔██╗   ╚██╔╝
     ██║   ██║  ██║╚██████╔╝██╔╝ ██╗   ██║
     ╚═╝   ╚═╝  ╚═╝ ╚═════╝ ╚═╝  ╚═╝   ╚═╝"""


def _rainbow_line(text: str, offset: int = 0) -> str:
    """Colour an entire line with one rainbow colour."""
    c = _RAINBOW[offset % len(_RAINBOW)]
    return f"{c}{_BOLD}{text}{_RST}"


def _rainbow_chars(text: str, start_offset: int = 0) -> str:
    """Apply rainbow colouring character by character."""
    out, i = [], start_offset
    for ch in text:
        if ch.strip():
            out.append(f"{_RAINBOW[i % len(_RAINBOW)]}{_BOLD}{ch}")
            i += 1
        else:
            out.append(ch)
    out.append(_RST)
    return "".join(out)


def print_banner() -> None:
    os.system("clear" if os.name != "nt" else "cls")
    for i, line in enumerate(_BANNER.split("\n")):
        print(_rainbow_line(line, offset=i))
    print(_rainbow_chars("  [ Tor + Proxy — Automated IP Rotation ]", start_offset=2))
    print(f"  {Style.DIM}v{VERSION}  ·  Linux & Termux  ·  Stay Anonymous 🧅{Style.RESET_ALL}")
    print()


def load_quote() -> str:
    try:
        with open(QUOTES_FILE, "r", encoding="utf-8") as fh:
            blocks = [b.strip() for b in fh.read().split("\n\n") if b.strip()]
        if blocks:
            return random.choice(blocks)
    except FileNotFoundError:
        pass
    return "The internet is the last frontier of freedom — guard it."


def ts() -> str:
    return datetime.datetime.now().strftime("%H:%M:%S")


def uptime_str() -> str:
    if _start_time is None:
        return "0s"
    d = int(time.time() - _start_time)
    h, r = divmod(d, 3600)
    m, s = divmod(r, 60)
    if h:
        return f"{h}h {m}m"
    if m:
        return f"{m}m {s}s"
    return f"{s}s"


def _pad(s: str, w: int) -> str:
    """Pad string to width, stripping ANSI codes from count."""
    ansi_re = re.compile(r'\x1b\[[0-9;]*m')
    visible = len(ansi_re.sub("", s))
    return s + " " * max(0, w - visible)


# ── Log helpers ─────────────────────────────────────────────────────

def info(msg: str) -> None:
    print(f"  {Fore.CYAN}[{ts()}]{Fore.RESET} {msg}")

def success(msg: str) -> None:
    print(f"  {Fore.CYAN}[{ts()}]{Fore.RESET} {Fore.GREEN}✔  {msg}{Fore.RESET}")

def warn(msg: str) -> None:
    print(f"  {Fore.CYAN}[{ts()}]{Fore.RESET} {Fore.YELLOW}⚠  {msg}{Fore.RESET}")

def error(msg: str) -> None:
    print(f"  {Fore.CYAN}[{ts()}]{Fore.RESET} {Fore.RED}✘  {msg}{Fore.RESET}")

def alert(msg: str) -> None:
    """High-visibility alert (used in silent mode for drops)."""
    print(f"\n\n  {Fore.RED}{_BOLD}[!] {msg}{_RST}")

def prompt(question: str, default: str = "") -> str:
    hint = f" [{Fore.CYAN}{default}{Fore.RESET}]" if default else ""
    try:
        return input(f"  {Fore.MAGENTA}►{Fore.RESET} {question}{hint}: ").strip()
    except EOFError:
        return default

def section(title: str) -> None:
    W = 58
    print()
    print(f"  {Fore.CYAN}{'─' * W}{Fore.RESET}")
    padding = (W - len(title)) // 2
    print(f"  {Fore.CYAN}{' ' * padding}{Style.BRIGHT}{title}{Style.RESET_ALL}")
    print(f"  {Fore.CYAN}{'─' * W}{Fore.RESET}")
    print()

def divider() -> None:
    print(f"  {Fore.CYAN}{'─' * 58}{Fore.RESET}")


def display_countries() -> None:
    """Print the country table in 3 columns."""
    COLS   = 3
    N_W    = 5    # number column width
    C_W    = 7    # code column width
    NAME_W = 22   # name column width
    COL_W  = N_W + C_W + NAME_W + 2  # total per column

    hdr = (
        f"{Fore.CYAN}{'No.':<{N_W}}{'Code':<{C_W}}{'Country':<{NAME_W}}{Fore.RESET}  "
        * COLS
    )
    print(f"  {hdr}")
    print(f"  {'─' * (COL_W * COLS)}")

    for start in range(0, len(COUNTRIES), COLS):
        chunk = COUNTRIES[start : start + COLS]
        row = "  "
        for entry in chunk:
            idx, code, name = entry
            row += (
                f"{Fore.YELLOW}{idx:<{N_W}}{Fore.RESET}"
                f"{Fore.WHITE}{code:<{C_W}}{Fore.RESET}"
                f"{name:<{NAME_W}}  "
            )
        print(row)
    print()


# ══════════════════════════════════════════════════════════════════
#  TORRC MANAGEMENT
# ══════════════════════════════════════════════════════════════════

def find_torrc() -> Optional[str]:
    """Locate the torrc file on the current system."""
    for path in TORRC_SEARCH_PATHS:
        if os.path.isfile(path):
            return path
    # Try asking Tor itself
    try:
        r = subprocess.run(
            ["tor", "--verify-config", "--quiet"],
            capture_output=True, text=True, timeout=8
        )
        for line in (r.stdout + r.stderr).splitlines():
            m = re.search(r'["\']?(/[^\s"\']*torrc[^\s"\']*)["\']?', line, re.IGNORECASE)
            if m and os.path.isfile(m.group(1)):
                return m.group(1)
    except Exception:
        pass
    return None


def _read_torrc(path: str) -> Optional[str]:
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as fh:
            return fh.read()
    except PermissionError:
        return None
    except Exception:
        return None


def _write_torrc(path: str, content: str) -> bool:
    try:
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(content)
        return True
    except PermissionError:
        return False
    except Exception:
        return False


def save_original_torrc(path: str) -> bool:
    """Snapshot the current torrc before Troxy modifies it."""
    global _original_torrc
    content = _read_torrc(path)
    if content is None:
        return False
    _original_torrc = content
    return True


def check_torrc_required(path: str) -> Dict[str, bool]:
    """Return which required settings are present."""
    content = _read_torrc(path)
    result: Dict[str, bool] = {
        "ControlPort": False,
        "CookieAuthentication": False,
        "readable": content is not None,
    }
    if content is None:
        return result
    for line in content.splitlines():
        stripped = line.strip()
        if stripped.startswith("#"):
            continue
        if re.match(r"^ControlPort\s+9051", stripped, re.I):
            result["ControlPort"] = True
        if re.match(r"^CookieAuthentication\s+1", stripped, re.I):
            result["CookieAuthentication"] = True
    return result


def apply_troxy_torrc(path: str, additions: Dict[str, str]) -> bool:
    """
    Write Troxy's session settings as a clearly-marked block appended
    to the end of torrc.  The original content is untouched.
    """
    global _torrc_modified
    # Filter empty values
    settings = {k: v for k, v in additions.items() if v}
    if not settings:
        return True

    base = _original_torrc.rstrip() if _original_torrc else (_read_torrc(path) or "")
    block  = f"\n\n{TROXY_BLOCK_START}\n"
    block += "# Auto-generated by Troxy — restored on exit\n"
    for key, val in settings.items():
        block += f"{key} {val}\n"
    block += f"{TROXY_BLOCK_END}\n"

    if _write_torrc(path, base + block):
        _torrc_modified = True
        return True
    return False


def restore_torrc(path: str) -> None:
    """Remove the Troxy block and restore the original torrc."""
    global _torrc_modified
    if not _torrc_modified:
        return
    if _original_torrc and _write_torrc(path, _original_torrc):
        _torrc_modified = False
        success("torrc restored to original state.")
    else:
        warn("Could not restore torrc automatically.")
        warn(f"Please remove lines between {TROXY_BLOCK_START!r}")
        warn(f"and {TROXY_BLOCK_END!r} from {path}")


# ══════════════════════════════════════════════════════════════════
#  TOR SERVICE HELPERS
# ══════════════════════════════════════════════════════════════════

def is_tor_running() -> bool:
    """Return True if a Tor process is found."""
    # Method 1: pgrep
    try:
        r = subprocess.run(["pgrep", "-x", "tor"], capture_output=True, timeout=5)
        if r.returncode == 0:
            return True
    except FileNotFoundError:
        pass
    except Exception:
        pass
    # Method 2: ps
    try:
        r = subprocess.run(["ps", "-e"], capture_output=True, text=True, timeout=5)
        if re.search(r'\btor\b', r.stdout):
            return True
    except Exception:
        pass
    return False


def start_tor_service() -> bool:
    """Try common methods to start the Tor service."""
    commands = [
        ["sudo", "systemctl", "start", "tor"],
        ["systemctl",         "start", "tor"],
        ["sudo", "service",   "tor",   "start"],
        ["service",           "tor",   "start"],
    ]
    for cmd in commands:
        try:
            r = subprocess.run(cmd, capture_output=True, timeout=12)
            if r.returncode == 0:
                time.sleep(3)
                return is_tor_running()
        except (FileNotFoundError, subprocess.TimeoutExpired):
            continue
    return False


def connect_tor_controller() -> Optional[Controller]:
    """Connect and authenticate to Tor's control port."""
    try:
        ctrl = Controller.from_port(address=TOR_CTRL_HOST, port=TOR_CTRL_PORT)
        ctrl.authenticate()
        return ctrl
    except Exception as exc:
        error(f"Control port connection failed: {exc}")
        return None


def reload_tor() -> bool:
    """Ask Tor to reload its configuration (SIGHUP)."""
    commands = [
        ["sudo", "systemctl", "reload", "tor"],
        ["systemctl",         "reload", "tor"],
        ["sudo", "service",   "tor",    "reload"],
        ["service",           "tor",    "reload"],
        ["sudo", "killall",   "-HUP",   "tor"],
        ["killall",           "-HUP",   "tor"],
    ]
    for cmd in commands:
        try:
            r = subprocess.run(cmd, capture_output=True, timeout=10)
            if r.returncode == 0:
                time.sleep(2)
                return True
        except (FileNotFoundError, subprocess.TimeoutExpired):
            continue
    return False


# ══════════════════════════════════════════════════════════════════
#  NETWORK UTILITIES
# ══════════════════════════════════════════════════════════════════

def get_current_ip() -> Optional[str]:
    """Fetch current public IP through Tor's SOCKS5 proxy."""
    for url in IP_CHECK_URLS:
        try:
            r = requests.get(url, proxies=PROXIES, timeout=REQUEST_TIMEOUT)
            if r.status_code == 200:
                ip = r.text.strip()
                if ip:
                    return ip
        except Exception:
            continue
    return None


def rotate_ip(controller: Controller) -> bool:
    """Send NEWNYM signal — ask Tor to build a fresh circuit."""
    try:
        controller.signal(Signal.NEWNYM)
        return True
    except Exception as exc:
        error(f"NEWNYM signal failed: {exc}")
        return False


# ══════════════════════════════════════════════════════════════════
#  IPv6 HELPERS
# ══════════════════════════════════════════════════════════════════

def _sysctl_set(key: str, val: str) -> bool:
    try:
        r = subprocess.run(["sysctl", "-w", f"{key}={val}"],
                           capture_output=True, timeout=5)
        return r.returncode == 0
    except Exception:
        return False


def disable_ipv6_system() -> bool:
    """
    Disable IPv6 at OS level via sysctl.
    Requires root.  Returns True on success.
    """
    ok1 = _sysctl_set("net.ipv6.conf.all.disable_ipv6",     "1")
    ok2 = _sysctl_set("net.ipv6.conf.default.disable_ipv6", "1")
    return ok1 and ok2


def enable_ipv6_system() -> None:
    """Re-enable IPv6 at OS level."""
    _sysctl_set("net.ipv6.conf.all.disable_ipv6",     "0")
    _sysctl_set("net.ipv6.conf.default.disable_ipv6", "0")


# ══════════════════════════════════════════════════════════════════
#  ROTATION ENGINE
# ══════════════════════════════════════════════════════════════════

def _heartbeat() -> None:
    """Print a silent-mode heartbeat spinner line."""
    global _spinner_idx
    ch = _spinner_chars[_spinner_idx % len(_spinner_chars)]
    _spinner_idx += 1
    sys.stdout.write(
        f"\r  {Fore.GREEN}{ch}{Fore.RESET}  "
        f"Running · rotations: {Fore.CYAN}{_rotation_count}{Fore.RESET} · "
        f"uptime: {Fore.YELLOW}{uptime_str()}{Fore.RESET}   "
    )
    sys.stdout.flush()


def _verify_new_ip(log_mode: int) -> Optional[str]:
    """Try up to MAX_IP_RETRIES times to confirm the new IP."""
    for attempt in range(1, MAX_IP_RETRIES + 1):
        ip = get_current_ip()
        if ip:
            return ip
        if log_mode == LOG_VERBOSE:
            warn(f"IP check attempt {attempt}/{MAX_IP_RETRIES} failed — retrying...")
        time.sleep(2)
    return None


def _print_verbose_rotation(count: int, prev: Optional[str], curr: str) -> None:
    """Render the verbose rotation box."""
    changed_label = (
        f"{Fore.GREEN}✔ CHANGED{Fore.RESET}"
        if curr != prev
        else f"{Fore.YELLOW}↺ SAME{Fore.RESET}"
    )
    now_str = datetime.datetime.now().strftime("%Y-%m-%d  %H:%M:%S")
    W = 46
    top    = f"  {Fore.GREEN}╔{'═' * W}╗{Fore.RESET}"
    mid    = f"  {Fore.GREEN}╟{'─' * W}╢{Fore.RESET}"
    bot    = f"  {Fore.GREEN}╚{'═' * W}╝{Fore.RESET}"

    def row(label: str, value: str, colour: str = "") -> str:
        l_part  = f"{Fore.CYAN}{label:<12}{Fore.RESET}"
        v_part  = f"{colour}{value}{Fore.RESET if colour else ''}"
        content = f"  {l_part}: {v_part}"
        # right border (approximate pad)
        raw_len = len(re.sub(r'\x1b\[[0-9;]*m', '', content))
        pad = max(0, W - raw_len + 3)
        return f"{content}{' ' * pad}{Fore.GREEN}║{Fore.RESET}"

    print()
    print(top)
    print(f"  {Fore.GREEN}║{Fore.RESET}  {Style.BRIGHT}Rotation #{count}  —  {now_str}{Style.RESET_ALL}" +
          " " * max(0, W - 30) + f"{Fore.GREEN}║{Fore.RESET}")
    print(mid)
    print(row("Previous IP", str(prev or "—")))
    print(row("New IP",      curr, Fore.CYAN))
    print(row("Status",      re.sub(r'\x1b\[[0-9;]*m', '',
                              changed_label.replace(Fore.GREEN, "").replace(Fore.RESET, "")),
              Fore.GREEN if curr != prev else Fore.YELLOW))
    print(row("Uptime",      uptime_str()))
    print(bot)
    print()


def rotation_loop(controller: Controller, interval_sec: int, log_mode: int) -> None:
    """Main IP-rotation loop. Runs until _stop_event is set."""
    global _rotation_count, _start_time

    _start_time  = time.time()
    previous_ip: Optional[str] = None

    if log_mode == LOG_VERBOSE:
        section("TROXY ACTIVE — ROTATING IPs")
        info(f"Interval   : every {interval_sec}s")
        info(f"Mode       : Verbose")
        info(f"Press {Fore.YELLOW}Ctrl+C{Fore.RESET} to stop and restore settings.\n")
    elif log_mode == LOG_MINIMAL:
        print(f"\n  {Fore.GREEN}Troxy running (minimal mode).{Fore.RESET}  "
              f"Ctrl+C to stop.\n")
    elif log_mode == LOG_SILENT:
        print(f"\n  {Fore.GREEN}Troxy running in silent mode.{Fore.RESET}  "
              f"Ctrl+C to stop.")
        print(f"  {Style.DIM}Connection drops will trigger an alert.{Style.RESET_ALL}\n")

    while not _stop_event.is_set():
        loop_start = time.time()

        # ── Rotate ────────────────────────────────────────────────
        if log_mode == LOG_VERBOSE:
            info("Sending NEWNYM — requesting new Tor circuit...")

        sent = rotate_ip(controller)
        if not sent:
            if log_mode == LOG_SILENT:
                alert("CONNECTION ISSUE — NEWNYM signal failed!")
            else:
                error("NEWNYM failed. Will retry next cycle.")
        else:
            if log_mode == LOG_VERBOSE:
                info(f"Circuit building — waiting {NEWNYM_DELAY}s...")
            time.sleep(NEWNYM_DELAY)

            new_ip = _verify_new_ip(log_mode)
            _rotation_count += 1

            if new_ip:
                if log_mode == LOG_VERBOSE:
                    _print_verbose_rotation(_rotation_count, previous_ip, new_ip)
                elif log_mode == LOG_MINIMAL:
                    chg = (Fore.GREEN + "✔" + Fore.RESET if new_ip != previous_ip
                           else Fore.YELLOW + "↺" + Fore.RESET)
                    print(f"  {Fore.CYAN}[{ts()}]{Fore.RESET} {chg} "
                          f"{Fore.CYAN}{new_ip}{Fore.RESET}")
                # LOG_SILENT: heartbeat handles display

                previous_ip = new_ip
            else:
                if log_mode == LOG_SILENT:
                    alert("CONNECTION DROP — could not verify IP!")
                else:
                    error(f"IP verification failed after {MAX_IP_RETRIES} attempts.")

        # ── Countdown sleep ───────────────────────────────────────
        elapsed   = time.time() - loop_start
        remaining = max(0.0, interval_sec - elapsed)

        if log_mode == LOG_VERBOSE:
            info(f"Next rotation in {int(remaining)}s")
            divider()

        deadline = time.time() + remaining
        while not _stop_event.is_set() and time.time() < deadline:
            if log_mode == LOG_SILENT:
                _heartbeat()
            time.sleep(0.4)


# ══════════════════════════════════════════════════════════════════
#  CLEANUP & SIGNAL HANDLING
# ══════════════════════════════════════════════════════════════════

def cleanup() -> None:
    """Undo all changes Troxy made to the system."""
    global _ipv6_disabled

    print()
    section("CLEANUP")
    _stop_event.set()

    # ── Restore torrc ──────────────────────────────────────────────
    if _torrc_modified and _torrc_path:
        info("Restoring torrc...")
        restore_torrc(_torrc_path)
        info("Reloading Tor with original config...")
        if reload_tor():
            success("Tor reloaded.")
        else:
            warn("Auto-reload failed — please restart Tor manually.")

    # ── Re-enable IPv6 ─────────────────────────────────────────────
    if _ipv6_disabled:
        info("Re-enabling system IPv6...")
        enable_ipv6_system()
        success("IPv6 re-enabled.")

    # ── Session summary ────────────────────────────────────────────
    print()
    print(f"  {Style.BRIGHT}Session Summary{Style.RESET_ALL}")
    print(f"  {'Rotations':<18}: {Fore.GREEN}{_rotation_count}{Fore.RESET}")
    print(f"  {'Uptime':<18}: {Fore.GREEN}{uptime_str()}{Fore.RESET}")
    print()
    success("Troxy exited cleanly.  Stay anonymous! 🧅")
    print()


def _sig_handler(sig, frame) -> None:
    """Handle SIGINT / SIGTERM gracefully."""
    print(f"\n\n  {Fore.YELLOW}Interrupt received — shutting down...{Fore.RESET}")
    cleanup()
    sys.exit(0)


# ══════════════════════════════════════════════════════════════════
#  INTERACTIVE SETUP FLOW
# ══════════════════════════════════════════════════════════════════

def setup_flow() -> bool:  # noqa: C901
    """
    Walk the user through configuration.
    Populates _config and _torrc_path globals.
    Returns True if ready to start rotation.
    """
    global _torrc_path, _config, _ipv6_disabled

    # ── Banner + Quote ─────────────────────────────────────────────
    print_banner()
    quote = load_quote()
    wrapped = textwrap.fill(quote, width=55, initial_indent="  ", subsequent_indent="  ")
    print(f"{Fore.YELLOW}{Style.DIM}{wrapped}{Style.RESET_ALL}")
    print(f"  {Style.DIM}                                    — Anonymous{Style.RESET_ALL}\n")

    # ══ STEP 1: Tor service check ══════════════════════════════════
    section("STEP 1 / 8 — TOR SERVICE")

    if is_tor_running():
        success("Tor service is running.")
    else:
        warn("Tor does not appear to be running.")
        info("Attempting to start Tor automatically...")
        if start_tor_service():
            success("Tor started.")
        else:
            error("Could not start Tor automatically.")
            print(f"\n  {Fore.YELLOW}Start it manually:{Fore.RESET}")
            print(f"  • Linux  : {Fore.WHITE}sudo systemctl start tor{Fore.RESET}")
            print(f"  • Termux : {Fore.WHITE}tor &{Fore.RESET}   (runs in background)")
            print()
            ans = prompt("Retry? (y/N)", default="N").lower()
            if ans != "y" or not is_tor_running():
                return False

    # ══ STEP 2: torrc detection & configuration ════════════════════
    section("STEP 2 / 8 — TORRC CONFIGURATION")

    torrc = find_torrc()
    if not torrc:
        warn("Could not locate torrc automatically.")
        torrc = prompt("Full path to your torrc file")
        if not torrc or not os.path.isfile(torrc):
            error("Invalid path. Exiting.")
            return False

    _torrc_path = torrc
    info(f"Found torrc : {Fore.WHITE}{torrc}{Fore.RESET}")

    # Snapshot original content
    if not save_original_torrc(torrc):
        warn("Cannot read torrc (permission denied).")
        warn("Some features may be limited. Run with sudo for full access.")

    status = check_torrc_required(torrc)
    if not status.get("readable"):
        warn("torrc is not readable — continuing without verification.")
    else:
        missing = []
        if not status["ControlPort"]:
            missing.append("ControlPort 9051")
        if not status["CookieAuthentication"]:
            missing.append("CookieAuthentication 1")

        if missing:
            warn("torrc is missing required settings:")
            for m in missing:
                print(f"    {Fore.WHITE}{m}{Fore.RESET}")
            print()
            ans = prompt("Auto-configure torrc? (Y/n)", default="Y").lower()
            if ans in ("", "y"):
                additions = {}
                if not status["ControlPort"]:
                    additions["ControlPort"] = "9051"
                if not status["CookieAuthentication"]:
                    additions["CookieAuthentication"] = "1"
                if apply_troxy_torrc(torrc, additions):
                    success("torrc auto-configured.")
                    info("Reloading Tor...")
                    if reload_tor():
                        success("Tor reloaded.")
                    else:
                        warn("Auto-reload failed.")
                        print(f"  Run: {Fore.WHITE}sudo systemctl restart tor{Fore.RESET}")
                    time.sleep(1)
                else:
                    error("Cannot write to torrc — permission denied.")
                    print(f"\n  {Fore.YELLOW}Add these lines to {torrc} manually:{Fore.RESET}")
                    for m in missing:
                        print(f"    {Fore.WHITE}{m}{Fore.RESET}")
                    print(f"\n  Then: {Fore.WHITE}sudo systemctl restart tor{Fore.RESET}\n")
                    ans2 = prompt("Continue anyway? (y/N)", default="N").lower()
                    if ans2 != "y":
                        return False
            else:
                info("Skipping auto-configure. Ensure torrc is correct.")
        else:
            success("torrc is correctly configured.")

    # ── Verify control-port connection ─────────────────────────────
    info("Connecting to Tor control port...")
    controller = connect_tor_controller()
    if not controller:
        error("Control port unreachable.")
        print(f"\n  {Fore.YELLOW}Checklist:{Fore.RESET}")
        print(f"  1. torrc must have: {Fore.WHITE}ControlPort 9051{Fore.RESET}")
        print(f"  2. torrc must have: {Fore.WHITE}CookieAuthentication 1{Fore.RESET}")
        print(f"  3. Restart Tor:     {Fore.WHITE}sudo systemctl restart tor{Fore.RESET}")
        return False
    success("Connected to Tor control port.")
    _config["controller"] = controller

    # ── Verify SOCKS proxy & show starting IP ──────────────────────
    info("Verifying SOCKS5 proxy and current IP...")
    starting_ip = get_current_ip()
    if starting_ip:
        success(f"Tor SOCKS5 proxy is working.  IP: {Fore.CYAN}{starting_ip}{Fore.RESET}")
    else:
        warn("Could not verify IP via Tor proxy.")
        warn("Ensure SocksPort 9050 is active in torrc.")

    # Accumulate torrc additions in this dict (written in one shot later)
    torrc_additions: Dict[str, str] = {}

    # ══ STEP 3: Rotation interval ══════════════════════════════════
    section("STEP 3 / 8 — ROTATION INTERVAL")
    print(f"  {Style.DIM}Recommendation: 5–10 minutes.  Too-short intervals")
    print(f"  burden the Tor network and may trigger rate limiting.{Style.RESET_ALL}\n")

    while True:
        raw = prompt("Interval in minutes (e.g. 5)", default="5") or "5"
        try:
            mins = float(raw)
            if mins <= 0:
                raise ValueError
            interval_sec = int(mins * 60)
            success(f"IP will rotate every {mins} min ({interval_sec}s).")
            _config["interval_sec"] = interval_sec
            break
        except ValueError:
            warn("Please enter a positive number.")

    # ══ STEP 4: Exit country ═══════════════════════════════════════
    section("STEP 4 / 8 — EXIT NODE LOCATION")
    print(f"  {Fore.YELLOW}⚠  Location assignment is BEST EFFORT.{Fore.RESET}")
    print(f"  {Style.DIM}The Tor network cannot guarantee a specific country")
    print(f"  will always have an available exit node.{Style.RESET_ALL}\n")

    display_countries()
    choice = prompt("Enter a country number (or Enter for random)", default="random")

    exit_country: Optional[str] = None
    if choice and choice.isdigit():
        num = int(choice)
        match = next((c for c in COUNTRIES if c[0] == num), None)
        if match:
            exit_country = match[1]
            success(f"Exit node: {match[2]} ({match[1]})")
            torrc_additions["ExitNodes"]  = "{" + exit_country + "}"
            torrc_additions["StrictNodes"] = "1"
        else:
            warn(f"Number {num} not in list. Using random exits.")
    else:
        success("Using random exit nodes (no ExitNodes restriction).")

    _config["exit_country"] = exit_country

    # ══ STEP 5: Exclude countries ══════════════════════════════════
    section("STEP 5 / 8 — EXCLUDE COUNTRIES")
    print(f"  {Style.DIM}Enter ISO codes separated by commas, e.g.  CN,RU,IR")
    print(f"  Press Enter to skip.{Style.RESET_ALL}\n")

    raw_excl = prompt("Countries to exclude (or Enter to skip)", default="none") or ""
    exclude_codes: List[str] = []

    if raw_excl.lower() not in ("", "none", "n"):
        codes = [c.strip().upper() for c in raw_excl.split(",") if c.strip()]
        for code in codes:
            if len(code) == 2 and code.isalpha():
                exclude_codes.append(code)
            else:
                warn(f"Skipping invalid code: {code!r}")
        if exclude_codes:
            node_str = ",".join("{" + c + "}" for c in exclude_codes)
            torrc_additions["ExcludeNodes"] = node_str
            success(f"Will exclude: {', '.join(exclude_codes)}")
        else:
            info("No valid codes entered — no exclusions.")
    else:
        success("No country exclusions set.")

    _config["exclude_codes"] = exclude_codes

    # ══ STEP 6: DNS leak protection ════════════════════════════════
    section("STEP 6 / 8 — DNS LEAK PROTECTION")
    print(f"  {Fore.WHITE}Troxy uses socks5h:// which already resolves DNS through")
    print(f"  Tor for all of Troxy's own requests.{Fore.RESET}")
    print(f"  {Style.DIM}Enable DNSPort 9053 to route OS-level DNS through Tor?{Style.RESET_ALL}\n")

    dns_ans = prompt("Enable DNSPort 9053 in torrc? (y/N)", default="N").lower()
    if dns_ans == "y":
        torrc_additions["DNSPort"]               = "9053"
        torrc_additions["VirtualAddrNetworkIPv4"] = "10.192.0.0/10"
        torrc_additions["AutomapHostsOnResolve"]  = "1"
        success("DNSPort 9053 will be added to torrc.")
        print()
        print(f"  {Fore.YELLOW}To route ALL system DNS through Tor:{Fore.RESET}")
        print(f"  {Fore.WHITE}  sudo sh -c 'echo nameserver 127.0.0.1 > /etc/resolv.conf'{Fore.RESET}")
        print(f"  {Style.DIM}  Restore: sudo resolvconf -u   (or restart networking){Style.RESET_ALL}")
        _config["dns_protection"] = True
    else:
        info("DNSPort not enabled. Troxy's own traffic is still DNS-safe.")
        _config["dns_protection"] = False

    # ══ STEP 7: IPv6 leak blocking ═════════════════════════════════
    section("STEP 7 / 8 — IPv6 LEAK BLOCKING")
    print(f"  {Style.DIM}IPv6 can bypass Tor and expose your real address.")
    print(f"  Disabling it reduces fingerprinting risk.{Style.RESET_ALL}\n")

    ipv6_ans = prompt("Enable IPv6 leak blocking? (y/N)", default="N").lower()
    if ipv6_ans == "y":
        # Tor-level (always works)
        torrc_additions["ClientUseIPv6"]           = "0"
        torrc_additions["ClientPreferIPv6ORPort"]   = "0"
        success("Tor configured to avoid IPv6 circuits.")

        # System-level (Linux + root only)
        is_root = (os.name == "posix" and os.geteuid() == 0)
        if is_root:
            if disable_ipv6_system():
                success("System IPv6 disabled via sysctl.")
                _ipv6_disabled = True
            else:
                warn("sysctl IPv6 disable failed.")
        else:
            info("System-level IPv6 block skipped (not root).")
            info("Re-run with sudo for full OS-level blocking.")

        _config["ipv6_block"] = True
    else:
        info("IPv6 leak blocking not enabled.")
        _config["ipv6_block"] = False

    # ══ Apply all torrc changes in one write ═══════════════════════
    if torrc_additions:
        section("APPLYING TORRC SETTINGS")
        info("Writing session settings to torrc...")
        if apply_troxy_torrc(torrc, torrc_additions):
            success("torrc updated.")
            info("Reloading Tor...")
            if reload_tor():
                success("Tor reloaded.")
                time.sleep(2)
                # Reconnect after reload
                try:
                    controller.close()
                except Exception:
                    pass
                controller = connect_tor_controller()
                if not controller:
                    error("Could not reconnect to Tor after reload.")
                    return False
                _config["controller"] = controller
                success("Reconnected to Tor control port.")
            else:
                warn("Auto-reload failed — some settings may not be active.")
                print(f"  Run: {Fore.WHITE}sudo systemctl reload tor{Fore.RESET}")
        else:
            warn("Could not write to torrc. Settings may not apply.")

    # ══ STEP 8: Logging mode ═══════════════════════════════════════
    section("STEP 8 / 8 — LOGGING MODE")
    print(f"  {Fore.WHITE}1{Fore.RESET}  Verbose  — Full rotation boxes with timestamps & circuit info  "
          f"{Fore.GREEN}(default){Fore.RESET}")
    print(f"  {Fore.WHITE}2{Fore.RESET}  Minimal  — One-line IP update on each rotation")
    print(f"  {Fore.WHITE}3{Fore.RESET}  Silent   — Spinner heartbeat; only alerts on connection drops")
    print()

    log_raw = prompt("Select mode (1/2/3)", default="1")
    if log_raw == "2":
        log_mode = LOG_MINIMAL
        success("Minimal logging selected.")
    elif log_raw == "3":
        log_mode = LOG_SILENT
        success("Silent mode selected.")
    else:
        log_mode = LOG_VERBOSE
        success("Verbose logging selected.")

    _config["log_mode"] = log_mode

    # ══ Configuration summary ══════════════════════════════════════
    section("CONFIGURATION SUMMARY")
    log_labels = {LOG_VERBOSE: "Verbose", LOG_MINIMAL: "Minimal", LOG_SILENT: "Silent"}
    rows = [
        ("Interval",       f"{_config['interval_sec'] // 60}m {_config['interval_sec'] % 60}s"),
        ("Exit Country",   exit_country or "Random"),
        ("Excluded",       ", ".join(exclude_codes) if exclude_codes else "None"),
        ("DNS Protection", "Enabled" if _config.get("dns_protection") else "Disabled"),
        ("IPv6 Block",     "Enabled" if _config.get("ipv6_block") else "Disabled"),
        ("Logging",        log_labels[log_mode]),
        ("SOCKS5 Proxy",   f"{TOR_SOCKS_HOST}:{TOR_SOCKS_PORT}"),
        ("Control Port",   f"{TOR_CTRL_HOST}:{TOR_CTRL_PORT}"),
        ("torrc",          torrc),
    ]
    for key, val in rows:
        print(f"  {Fore.CYAN}{key:<18}{Fore.RESET}: {Fore.WHITE}{val}{Fore.RESET}")

    print()
    go = prompt("Start Troxy? (Y/n)", default="Y").lower()
    return go in ("", "y")


# ══════════════════════════════════════════════════════════════════
#  ENTRY POINT
# ══════════════════════════════════════════════════════════════════

def main() -> None:
    signal.signal(signal.SIGINT,  _sig_handler)
    signal.signal(signal.SIGTERM, _sig_handler)

    try:
        ready = setup_flow()
    except KeyboardInterrupt:
        print(f"\n\n  {Fore.YELLOW}Setup cancelled.{Fore.RESET}")
        cleanup()
        sys.exit(0)

    if not ready:
        print(f"\n  {Fore.YELLOW}Aborted. Goodbye.{Fore.RESET}\n")
        cleanup()
        sys.exit(0)

    ctrl         = _config["controller"]
    interval_sec = _config["interval_sec"]
    log_mode     = _config["log_mode"]

    try:
        rotation_loop(ctrl, interval_sec, log_mode)
    except KeyboardInterrupt:
        pass
    finally:
        cleanup()
        try:
            ctrl.close()
        except Exception:
            pass


if __name__ == "__main__":
    main()
