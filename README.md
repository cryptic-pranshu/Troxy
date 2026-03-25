<div align="center">

```
████████╗██████╗  ██████╗ ██╗  ██╗██╗   ██╗
╚══██╔══╝██╔══██╗██╔═══██╗╚██╗██╔╝╚██╗ ██╔╝
   ██║   ██████╔╝██║   ██║ ╚███╔╝  ╚████╔╝
   ██║   ██╔══██╗██║   ██║ ██╔██╗   ╚██╔╝
   ██║   ██║  ██║╚██████╔╝██╔╝ ██╗   ██║
   ╚═╝   ╚═╝  ╚═╝ ╚═════╝ ╚═╝  ╚═╝   ╚═╝
```

**Tor + Proxy — Automated IP Rotation Tool**

![Python](https://img.shields.io/badge/Python-3.8%2B-blue?logo=python)
![Platform](https://img.shields.io/badge/Platform-Linux%20%7C%20Termux-green)
![License](https://img.shields.io/badge/License-MIT-yellow)
![Tor](https://img.shields.io/badge/Powered%20by-Tor-purple?logo=tor-browser)

*Rotate your IP automatically through the Tor network — cross-platform, lightweight, zero config headaches.*

</div>

---

## 📖 Table of Contents

- [Overview](#-overview)
- [Features](#-features)
- [Requirements](#-requirements)
- [Installation — Linux](#-installation--linux)
- [Installation — Termux (Android)](#-installation--termux-android)
- [torrc Configuration](#️-torrc-configuration)
- [Usage](#-usage)
- [Setup Flow Walkthrough](#-setup-flow-walkthrough)
- [Logging Modes](#-logging-modes)
- [Privacy Features](#-privacy-features)
- [Project Structure](#-project-structure)
- [Fair Use & Ethics](#️-fair-use--ethics)
- [Troubleshooting](#-troubleshooting)
- [FAQ](#-faq)
- [License](#-license)
- [Disclaimer](#️-disclaimer)

---

## 🌐 Overview

**Troxy** (Tor + Proxy) is a lightweight, interactive Python CLI tool that automatically rotates your public IP address through the [Tor network](https://www.torproject.org/) at a configurable interval.

It is designed to work out-of-the-box on both **Linux** systems (Debian, Ubuntu, Kali, Arch, Fedora) and **Termux** on Android — with zero complex setup required. Troxy walks you through every configuration step, validates your Tor installation, and offers one-command torrc auto-configuration.

> **Troxy is built for researchers, journalists, security professionals, and privacy-conscious individuals.**

---

## ✨ Features

| Feature | Details |
|---|---|
| 🌈 Rainbow ASCII Banner | Eye-catching coloured banner with a random Anonymous quote on every launch |
| 🔁 Automatic IP Rotation | Configurable interval (supports fractional minutes, e.g. `2.5`) |
| 🌍 Country Exit Selection | Choose from **78 countries** as your Tor exit node (best-effort) |
| 🚫 Country Exclusion | Exclude specific countries from being used as exit nodes |
| 🔒 DNS Leak Protection | Optional DNSPort 9053 + SOCKS5h proxy for full DNS-over-Tor |
| 🛡️ IPv6 Leak Blocking | Tor-level and optional sysctl-level IPv6 disabling |
| 📋 3 Logging Modes | Verbose, Minimal, Silent (heartbeat spinner) |
| 🔧 torrc Auto-Config | Detects, validates, and patches your torrc automatically |
| 🧹 Graceful Cleanup | Restores torrc and system settings on Ctrl+C or SIGTERM |
| 📱 Termux Compatible | Works on Android without root for most features |
| ⚡ Session Summary | Shows total rotations and uptime on exit |

---

## 📋 Requirements

### System Requirements
- Python **3.8+**
- Tor (installed and runnable)
- Linux or Termux (Android)

### Python Packages
```
requests>=2.28.0
stem>=1.8.0
pysocks>=1.7.1
colorama>=0.4.6
```

---

## 🐧 Installation — Linux

### Step 1: Install Tor
```bash
# Debian / Ubuntu / Kali
sudo apt update && sudo apt install tor -y

# Arch Linux
sudo pacman -S tor

# Fedora / RHEL / CentOS
sudo dnf install tor

# openSUSE
sudo zypper install tor
```

### Step 2: Enable and start Tor
```bash
sudo systemctl enable tor
sudo systemctl start tor
sudo systemctl status tor   # should show: active (running)
```

### Step 3: Clone Troxy
```bash
git clone https://github.com/YOUR_USERNAME/troxy.git
cd troxy
```

### Step 4: Install Python dependencies
```bash
pip install -r requirements.txt
```

### Step 5: Configure torrc

**Automatic (recommended):**
```bash
chmod +x setup_torrc.sh
sudo ./setup_torrc.sh
```

**Manual:** Add to `/etc/tor/torrc`:
```
ControlPort 9051
CookieAuthentication 1
```
Then: `sudo systemctl reload tor`

### Step 6: Run Troxy
```bash
python3 troxy.py

# For IPv6 system-level blocking (optional):
sudo python3 troxy.py
```

---

## 📱 Installation — Termux (Android)

> ⚠️ **You MUST install `tor` and `python` via `pkg` before anything else. This is the most common mistake.**

### Step 1: Update and install system packages
```bash
pkg update && pkg upgrade -y
pkg install tor python -y
```

### Step 2: Install Python packages
```bash
pip install requests stem pysocks colorama
```
If you get errors:
```bash
pip install requests stem pysocks colorama --break-system-packages
```

### Step 3: Start Tor
```bash
tor &
```
Wait 15–30 seconds for Tor to bootstrap to 100%.

You can verify Tor is working:
```bash
curl --socks5 127.0.0.1:9050 https://api.ipify.org
```

### Step 4: Configure torrc for Termux

The Termux torrc lives at:
```
/data/data/com.termux/files/usr/etc/tor/torrc
```

Run the helper:
```bash
chmod +x setup_torrc.sh
./setup_torrc.sh    # no sudo needed in Termux
```

Or manually edit the file and add:
```
ControlPort 9051
CookieAuthentication 1
```
Then restart Tor: `pkill tor && tor &`

### Step 5: Run Troxy
```bash
python troxy.py
```

---

## 🛠️ torrc Configuration

Troxy requires exactly two lines in your Tor configuration file:

```ini
ControlPort 9051          # Allow Troxy to send NEWNYM signals
CookieAuthentication 1    # Secure authentication method
```

During setup, Troxy will:
1. **Automatically detect** your torrc path across Linux and Termux
2. **Validate** whether these settings are present
3. **Offer to auto-add** them if missing (with your permission)
4. **Create a timestamped backup** before any modification
5. **Restore the original** torrc on exit

> All Troxy-specific torrc additions (ExitNodes, ExcludeNodes, DNSPort, etc.) are written inside a clearly-marked session block and are **automatically removed on exit**.

---

## 🚀 Usage

```bash
python3 troxy.py
```

Troxy is fully interactive. It will guide you through 8 setup steps before starting rotation.

### Command-line — no flags needed

The tool is designed as a guided interactive experience. Simply launch it and follow the prompts.

### Stopping Troxy
Press **Ctrl+C** at any time — Troxy will:
- Stop the rotation loop
- Restore torrc to its pre-session state
- Re-enable IPv6 if it was disabled
- Reload the Tor service
- Print a session summary

---

## 📝 Setup Flow Walkthrough

When you launch Troxy, you'll see an 8-step setup:

| Step | What it does |
|---|---|
| **1 — Tor Service** | Checks if Tor is running; offers to start it automatically |
| **2 — torrc Config** | Finds, validates, and optionally patches your torrc |
| **3 — Interval** | Set IP rotation frequency in minutes (supports decimals) |
| **4 — Exit Country** | Choose from 78 countries or leave random |
| **5 — Exclude Countries** | Comma-separated ISO codes to never use as exits |
| **6 — DNS Leak Protection** | Optionally add DNSPort 9053 for OS-level DNS-over-Tor |
| **7 — IPv6 Blocking** | Disable IPv6 in Tor and optionally at system level |
| **8 — Logging Mode** | Choose Verbose, Minimal, or Silent |

After reviewing a summary, you confirm and rotation begins.

---

## 📊 Logging Modes

### 1. Verbose (default)
```
  ╔══════════════════════════════════════════════╗
  ║  Rotation #3  —  2025-06-14  22:31:07       ║
  ╟──────────────────────────────────────────────╢
  ║  Previous IP : 185.220.101.42               ║
  ║  New IP      : 45.33.32.156                 ║
  ║  Status      : ✔ CHANGED                    ║
  ║  Uptime      : 15m 32s                      ║
  ╚══════════════════════════════════════════════╝
```

### 2. Minimal
```
  [22:31:07] ✔ 45.33.32.156
  [22:36:07] ✔ 198.96.155.3
```

### 3. Silent
```
  ⠸  Running · rotations: 5 · uptime: 25m 10s
```
(Only breaks to show an alert if the connection drops.)

---

## 🔒 Privacy Features

### DNS Leak Prevention
Troxy uses `socks5h://` as its proxy scheme for all internal IP verification requests. The `h` suffix forces the remote Tor exit node to resolve DNS — your local resolver is never queried.

Optionally, Troxy can enable `DNSPort 9053` in torrc and provide instructions for routing your entire system's DNS through Tor.

### IPv6 Leak Blocking
IPv6 traffic can bypass SOCKS5 proxies and reveal your real address. Troxy offers:
- **Tor-level** (`ClientUseIPv6 0`) — works without root on all platforms
- **System-level** (`sysctl net.ipv6.conf.all.disable_ipv6=1`) — Linux + root only

Both are restored on exit.

### torrc Session Isolation
All Troxy-added settings live inside a delimited block:
```ini
# ╔═ Troxy Session ════════════════════════════╗
ExitNodes {DE}
StrictNodes 1
# ╚═ Troxy Session End ════════════════════════╝
```
The original torrc content above this block is never touched.

### Exit Node Selection
Troxy can configure `ExitNodes` and `StrictNodes` so Tor prefers exits in your chosen country.

> ⚠️ **Best-effort only.** The Tor network cannot guarantee specific exit node availability. If no exits exist for a country, Tor may fall back to others.

---

## 📁 Project Structure

```
troxy/
├── troxy.py           # Main application (single file)
├── quotes.txt         # Anonymous quotes (one per blank-line-separated block)
├── requirements.txt   # Python dependencies
├── setup_torrc.sh     # Bash helper to auto-configure torrc
├── QUICKSTART.md      # Short quick-start reference
└── README.md          # This file
```

---

## ⚖️ Fair Use & Ethics

Troxy is provided for:

- ✅ Privacy protection and anonymity
- ✅ Bypassing censorship in restricted regions
- ✅ Security research and penetration testing (authorised only)
- ✅ Journalism and whistleblowing
- ✅ General privacy-conscious browsing and automation

**Troxy must NOT be used for:**

- ❌ Accessing systems without authorisation
- ❌ Circumventing rate limiting to abuse services
- ❌ Any illegal activity under your local jurisdiction
- ❌ Harassment, stalking, or targeted attacks
- ❌ Overloading the Tor network with excessively short intervals

> The Tor network is a shared public resource maintained by volunteers. Please be a good citizen: use reasonable rotation intervals (5+ minutes), and do not abuse it with high-frequency requests.

The authors accept no responsibility for misuse of this tool.

---

## 🔧 Troubleshooting

### "Control port unreachable"
```bash
# Verify torrc has:
grep -E "ControlPort|CookieAuthentication" /etc/tor/torrc
# Should show:
# ControlPort 9051
# CookieAuthentication 1

# Restart Tor:
sudo systemctl restart tor
```

### "Permission denied" on torrc
```bash
sudo python3 troxy.py
# or
sudo ./setup_torrc.sh
```

### "IP not changing after rotation"
Tor's NEWNYM signal has a built-in 10-second cooldown to prevent circuit churn. Troxy already waits after each signal. If the IP appears unchanged, Tor may have reused a circuit — this is normal behaviour. The IP will change on subsequent rotations.

### Tor not routing traffic
```bash
# Manual test:
curl --socks5 127.0.0.1:9050 https://api.ipify.org

# If that fails, check Tor is listening on 9050:
ss -tlnp | grep 9050
# or
netstat -tlnp | grep 9050
```

### Termux: `tor` command not found
```bash
pkg install tor -y
```

### Termux: `pip install` errors
```bash
pip install requests stem pysocks colorama --break-system-packages
```

### Termux: torrc location
```bash
ls /data/data/com.termux/files/usr/etc/tor/
# The file is: torrc
```

---

## ❓ FAQ

**Q: Does this make me 100% anonymous?**  
A: No tool can guarantee 100% anonymity. Tor significantly improves privacy, but browser fingerprinting, account logins, and operational security mistakes can still de-anonymize you. Use Tor Browser for full browsing anonymity.

**Q: Does Troxy affect my browser traffic?**  
A: No. Troxy manages Tor's circuits and verifies IP changes. To route browser traffic through Tor, configure your browser to use `SOCKS5 127.0.0.1:9050` as a proxy, or use Tor Browser directly.

**Q: What interval should I use?**  
A: 5–10 minutes is a good balance. Shorter intervals stress the Tor network and may trigger rate limiting on some services. The minimum effective interval is ~30 seconds (Tor's NEWNYM cooldown).

**Q: Why does the IP sometimes not change?**  
A: Tor may reuse a circuit if a new one isn't ready, or if `StrictNodes` limits available exits. This is expected behaviour — it will change on the next cycle.

**Q: Can I run this without root?**  
A: Yes, for most features. Root is only needed for: system-level IPv6 disabling (sysctl) and writing to `/etc/tor/torrc`. Troxy falls back gracefully when not root.

**Q: How do I add my own quotes?**  
A: Edit `quotes.txt`. Separate each quote with a blank line. Troxy picks one at random on startup.

**Q: Does this work on macOS?**  
A: It should work with minor adjustments. Install Tor via Homebrew (`brew install tor`), start with `brew services start tor`, and the torrc will be at `/usr/local/etc/tor/torrc`. The sysctl IPv6 keys differ on macOS.

---

## 📄 License

MIT License — see [LICENSE](LICENSE) for full text.

```
Copyright (c) 2025 Troxy Project

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT.
```

---

## ⚠️ Disclaimer

This tool is intended for **educational, research, and lawful privacy purposes only**.

By using Troxy, you agree that:
- You are solely responsible for how you use this software
- You will comply with all applicable local, national, and international laws
- The authors and contributors bear no liability for any misuse or damage

The Tor network is maintained by volunteers worldwide. Please respect it and its users.

---

<div align="center">

*"Privacy is not about hiding wrongdoing. It is about the freedom to think without being watched."*  
— Anonymous

**Stay curious. Stay private. Stay free.** 🧅

</div>
