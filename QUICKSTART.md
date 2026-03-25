# ⚡ Troxy — Quick Start Guide

> Tor + Proxy IP Rotation  |  v1.0.0  |  Linux & Termux (Android)

---

## 🐧 Linux Quick Start

### 1. Install Tor
```bash
# Debian / Ubuntu / Kali
sudo apt update && sudo apt install tor -y

# Arch Linux
sudo pacman -S tor

# Fedora / RHEL
sudo dnf install tor
```

### 2. Start the Tor service
```bash
sudo systemctl enable tor
sudo systemctl start tor
```

### 3. Clone / download Troxy
```bash
git clone https://github.com/YOUR_USERNAME/troxy.git
cd troxy
```

### 4. Install Python dependencies
```bash
pip install -r requirements.txt
# or explicitly:
pip install requests stem pysocks colorama
```

### 5. Set up torrc (choose one method)

**Option A — Automatic (recommended)**
```bash
chmod +x setup_torrc.sh
sudo ./setup_torrc.sh
```

**Option B — Manual**  
Add these two lines to `/etc/tor/torrc`:
```
ControlPort 9051
CookieAuthentication 1
```
Then reload: `sudo systemctl reload tor`

### 6. Run Troxy
```bash
python3 troxy.py
# If you need to disable system IPv6 (optional, for full leak blocking):
sudo python3 troxy.py
```

---

## 📱 Termux (Android) Quick Start

### 1. Install required packages
```bash
pkg update && pkg upgrade -y
pkg install tor python -y
```

> ⚠️ **This step is mandatory for Termux.** Without `tor` and `python`, nothing will work.

### 2. Install Python dependencies
```bash
pip install requests stem pysocks colorama
# If pip gives errors, try:
pip install requests stem pysocks colorama --break-system-packages
```

### 3. Start Tor in the background
```bash
tor &
```
Wait 10–15 seconds for Tor to bootstrap. You can monitor it with:
```bash
cat ~/.tor/log   # or check torrc path below
```

### 4. Set up torrc for Termux

The Termux torrc is usually located at:
```
/data/data/com.termux/files/usr/etc/tor/torrc
```

Run the helper script:
```bash
chmod +x setup_torrc.sh
./setup_torrc.sh        # no sudo needed in Termux
```

Or manually add to your torrc:
```
ControlPort 9051
CookieAuthentication 1
```
Then restart Tor: `pkill tor && tor &`

### 5. Run Troxy
```bash
python troxy.py
```

---

## 🔍 Verifying Tor is Working

Before running Troxy, you can manually check the proxy:
```bash
curl --socks5 127.0.0.1:9050 https://api.ipify.org
```
You should see an IP address that is **not** your real IP.

---

## 🛑 Common Issues

| Problem | Fix |
|---|---|
| `Control port unreachable` | Add `ControlPort 9051` + `CookieAuthentication 1` to torrc, restart Tor |
| `Permission denied on torrc` | Run `sudo python3 troxy.py` or `sudo ./setup_torrc.sh` |
| `Missing dependency` | Run `pip install -r requirements.txt` |
| `IP not changing` | Tor NEWNYM has a cooldown; increase your interval |
| `Tor not running` | Linux: `sudo systemctl start tor` \| Termux: `tor &` |
| `DNS not routing through Tor` | Enable DNSPort option during Troxy setup, update `/etc/resolv.conf` |

---

## 🧹 Cleanup

Troxy automatically restores your torrc and re-enables IPv6 when you press **Ctrl+C**.  
If it crashes unexpectedly, run `setup_torrc.sh` again to verify torrc is clean.
