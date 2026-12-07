<div align="center">

  <a href="#-quick-overview"><img src="assets/banner.png" alt="IPTray Banner" width="100%"/></a>

  <br/>
  <br/>

  <p align="center">
    <a href="https://github.com/SobhanBagherian/IPTray"><img src="assets/badges/repo.png" height="20" alt="SobhanBagherian/IPTray"/></a>
    <a href="https://github.com/SobhanBagherian/IPTray/stargazers"><img src="https://badgen.net/github/stars/SobhanBagherian/IPTray?icon=github&color=00bcd4" height="20" alt="Stars"/></a>
    <a href="https://github.com/SobhanBagherian/IPTray/network/members"><img src="https://badgen.net/github/forks/SobhanBagherian/IPTray?icon=github&color=00bcd4" height="20" alt="Forks"/></a>
    <a href="https://www.python.org/"><img src="assets/badges/python.png" height="20" alt="Python 3.x"/></a>
    <a href="https://www.gtk.org/"><img src="assets/badges/gtk.png" height="20" alt="GTK 3.0"/></a>
    <a href="#gear-installation-from-scratch"><img src="assets/badges/linux.png" height="20" alt="Platform Linux"/></a>
    <a href="LICENSE"><img src="assets/badges/license.png" height="20" alt="License MIT"/></a>
  </p>

  <p align="center">
    <a href="https://github.com/SobhanBagherian"><img src="assets/badges/github.png" height="20" alt="GitHub"/></a>
    <a href="mailto:sobhanbagherian01@gmail.com"><img src="assets/badges/email.png" height="20" alt="Email"/></a>
  </p>

</div>

## 📖 Quick Overview

A clean, minimalist, and lightweight **Linux System Tray** application built with Python & GTK3 (`AyatanaAppIndicator3`). Monitor your **Real**, **Proxied**, and **Local** IP addresses directly from your top bar, run **DNS/ASN lookups** and **Ping tests**, and get instant desktop notifications whenever your proxy IP changes or drops.

<div>&nbsp;</div>

<h2>🛠 Functionality Status and Reliability</h2>

<table>
  <thead>
    <tr>
      <th>Feature</th>
      <th>Status</th>
      <th>Reliability</th>
      <th>Notes</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><strong>Real &amp; Local IP Monitor</strong></td>
      <td>Stable</td>
      <td>High</td>
      <td>Displays primary LAN IP and public direct IP with City, Country, ISP, and ASN details.</td>
    </tr>
    <tr>
      <td><strong>Proxy IP Monitor</strong></td>
      <td>Stable</td>
      <td>High</td>
      <td>Optional toggleable proxy check (HTTP/HTTPS) with live tray error icon and IP-change / disconnect alerts.</td>
    </tr>
    <tr>
      <td><strong>Network Lookup</strong></td>
      <td>Stable</td>
      <td>High</td>
      <td>Resolves domains (DNS + aliases) and fetches geolocation, ISP, organization, ASN, and coordinates.</td>
    </tr>
    <tr>
      <td><strong>Ping Test Utility</strong></td>
      <td>Stable</td>
      <td>High</td>
      <td>Native GTK3 wrapper streaming <code>ping -c 4</code> output live without opening a terminal.</td>
    </tr>
    <tr>
      <td><strong>Desktop Notifications</strong></td>
      <td>Stable</td>
      <td>High</td>
      <td>Real-time <code>libnotify</code> alerts on proxy IP change, proxy disconnect, clipboard copy, and settings updates.</td>
    </tr>
    <tr>
      <td><strong>Portable Config</strong></td>
      <td>Stable</td>
      <td>High</td>
      <td>Persists display mode, proxy settings, and refresh interval in <code>iptray.json</code> beside the script.</td>
    </tr>
  </tbody>
</table>

> [!NOTE]
> - **GNOME Desktop Users**: GNOME hides legacy system tray icons by default. Make sure the **AppIndicator and KStatusNotifierItem Support** extension is enabled if the tray icon does not appear in your top bar.
> - **Proxy Format**: Enter proxy addresses with scheme, e.g. `http://127.0.0.1:10808` (default).
> - **Geolocation API**: IP metadata is queried via `ip-api.com` (`HTTP`). High-frequency manual refreshes may be rate-limited by the public API.

<div>&nbsp;</div>

<!-- About the Project -->
## :star2: About the Project
**IPTray** (`v1.1.0`) is designed for developers, network engineers, and privacy-conscious Linux users who constantly switch VPNs or local proxies and want immediate visibility without cluttering their workflow. It blends natively into GNOME, XFCE, Hyprland/Waybar, and KDE panels using system icons and GTK3 HeaderBars.

<!-- Features -->
### 🎯 Features

- **Dual IP Monitoring** - Instantly inspect your **Real IP** and **Proxy IP** side-by-side with full City, Country, ISP, and ASN submenus.
- **Local IP Detection** - Automatically detects your machine's primary LAN IP address with one-click clipboard copy.
- **Smart Proxy Toggle** - Enable or disable proxy monitoring cleanly from Settings; proxy menus hide automatically when disabled.
- **Panel Display Modes** - Switch tray appearance between **Icon Only**, **Show Real IP**, or **Show Proxy IP**.
- **Adjustable Auto-Refresh** - Background polling interval configurable from `1` to `60` minutes, plus instant **Refresh Now**.
- **Built-in Network Lookup** - Query any IP or domain for DNS records, aliases, ISP, organization, ASN, and coordinates.
- **Native Ping Test** - Built-in GUI latency tester (`ping -c 4`) with live streaming output.
- **Desktop Alerts & One-Click Copy** - Instant `libnotify` notifications on proxy changes, disconnects, and clipboard copies.
- **Portable Configuration** - Stores all preferences in `iptray.json` inside the application directory.

<div>&nbsp;</div>

<!-- Installation -->
## :gear: Installation (From Scratch)

IPTray uses **Python 3** and system **GTK3 / PyGObject** bindings (`gi`).

### 1. Install System Dependencies

- **Ubuntu / Debian:**
  ```bash
  sudo apt update
  sudo apt install -y git python3 python3-gi gir1.2-gtk-3.0 gir1.2-ayatanaappindicator3-0.1 gir1.2-notify-0.7
  ```

- **Arch Linux / Manjaro:**
  ```bash
  sudo pacman -S git python-gobject gtk3 libappindicator-gtk3 libnotify
  ```

### 2. Clone & Run

```bash
git clone https://github.com/SobhanBagherian/IPTray.git
cd IPTray
python3 iptray.py
```

<div>&nbsp;</div>

<!-- Autostart -->
## :arrows_counterclockwise: Autostart on Boot

To launch IPTray automatically when you log into your desktop session:

1. Create `~/.config/autostart/iptray.desktop`:
   ```bash
   mkdir -p ~/.config/autostart
   nano ~/.config/autostart/iptray.desktop
   ```

2. Paste the following (replace `/path/to/IPTray` with your actual clone directory):
   ```ini
   [Desktop Entry]
   Type=Application
   Name=IPTray
   Comment=Show real and proxied IP in the system tray
   Exec=/usr/bin/python3 /path/to/IPTray/iptray.py
   Path=/path/to/IPTray
   Terminal=false
   StartupNotify=false
   X-GNOME-Autostart-enabled=true
   ```

<div>&nbsp;</div>

<!-- Configuration -->
## :page_facing_up: Configuration (`iptray.json`)

Preferences are stored automatically in `iptray.json` in the same folder as `iptray.py`:

<table>
  <thead>
    <tr>
      <th>Key</th>
      <th>Default</th>
      <th>Description</th>
    </tr>
  </thead>
  <tbody>
    <tr><td><code>display_mode</code></td><td><code>"icon"</code></td><td>Tray label mode: <code>"icon"</code>, <code>"direct"</code>, or <code>"proxied"</code></td></tr>
    <tr><td><code>use_proxy</code></td><td><code>false</code></td><td>Enable or disable proxy IP monitoring &amp; menu visibility</td></tr>
    <tr><td><code>proxy</code></td><td><code>"http://127.0.0.1:10808"</code></td><td>HTTP/HTTPS proxy URL used for proxied IP lookups</td></tr>
    <tr><td><code>refresh_interval</code></td><td><code>1</code></td><td>Background auto-refresh interval in minutes (<code>1</code>–<code>60</code>)</td></tr>
  </tbody>
</table>

<div>&nbsp;</div>

<!-- License -->
## :warning: License

Distributed under the MIT License. See [LICENSE](LICENSE) for more information.

<!-- Contact -->
## :handshake: Contact

Sobhan Bagherian - `sobhanbagherian01@gmail.com`

Project Link: [https://github.com/SobhanBagherian/IPTray](https://github.com/SobhanBagherian/IPTray)

<!-- Acknowledgments -->
## :gem: Acknowledgements

**Libraries and APIs used in IPTray:**
- [PyGObject (GTK 3)](https://pygobject.gnome.org/) - Python bindings for GTK3, GLib, and Pango
- [AyatanaAppIndicator3](https://github.com/AyatanaIndicators/libayatana-appindicator) - Modern Linux application indicator tray support
- [libnotify](https://gitlab.gnome.org/GNOME/libnotify) - Native desktop notifications
- [ip-api.com](https://ip-api.com/) - Public IP geolocation, ISP, and ASN lookup API
