# 🌐 IPTray

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](https://opensource.org/licenses/MIT)
[![Python 3.x](https://img.shields.io/badge/python-3.x-blue.svg)](https://www.python.org/)
[![GTK3](https://img.shields.io/badge/GTK-3.0-green.svg)](https://www.gtk.org/)

> A clean, minimalist, and lightweight system tray application for Linux. Designed to help developers and advanced users monitor their real and proxied IP addresses, perform network diagnostics, and manage proxy states directly from the desktop panel.

<!-- 📸 Uncomment the line below to add a screenshot of your app -->
<!-- ![IPTray Screenshot](path/to/your/image.png) -->

---

## ✨ Features

- **Dual IP Monitoring:** Instantly view your Real IP and Proxy IP (if enabled).
- **Local IP Detection:** Displays your machine's primary local network IP address.
- **Smart Proxy Toggle:** Enable or disable proxy monitoring with a simple UI switch. If disabled, proxy menus are hidden for a cleaner interface.
- **Adjustable Auto-Refresh:** Set custom intervals (1 to 60 minutes) for automatic background IP checking, or update manually using the "Refresh Now" button.
- **Advanced Network Lookup:** Built-in tool to resolve Domains (DNS/NS) and lookup IP geolocation/ASN data.
- **Ping Test Utility:** Native GUI wrapper for testing network latency without opening a terminal.
- **Desktop Notifications:** Get real-time alerts when your proxy disconnects or your IP address changes.
- **Copy to Clipboard:** One-click copy for any IP address.
- **Native GTK Integration:** Uses system default icons and HeaderBars for a seamless native look (perfect for GNOME, Hyprland, XFCE, etc.).
- **Portable Configuration:** Keeps settings locally in the exact same directory as the script.

---

## 🛠 Prerequisites

IPTray is built with Python 3 and GTK 3. You need to install the required `gi` bindings for your system.

**For Ubuntu / Debian-based distributions:**
```bash
sudo apt update
sudo apt install python3-gi gir1.2-gtk-3.0 gir1.2-ayatanaappindicator3-0.1 gir1.2-notify-0.7
```

**For Arch Linux / Manjaro:**
```bash
sudo pacman -S python-gobject gtk3 libappindicator-gtk3 libnotify
```

---

## 🚀 Installation & Usage

1. Clone the repository to your local machine:
```bash
git clone [https://github.com/SobhanBagherian/IPTray.git](https://github.com/SobhanBagherian/IPTray.git)
cd IPTray
```

2. Run the application:
```bash
python3 iptray.py
```

---

## 🔄 Autostart (Run on Boot)

To make IPTray run automatically every time you log in, you can create a `.desktop` entry in your autostart directory.

1. Create a new file named `iptray.desktop` in `~/.config/autostart/`:
```bash
nano ~/.config/autostart/iptray.desktop
```

2. Paste the following configuration. **(Make sure to replace `/path/to/IPTray` with the actual path where you cloned the repository)**:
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

---

## ⚙️ Configuration

Your settings, including the proxy URL, visibility toggles, and auto-refresh intervals, are automatically saved as `iptray.json` directly within the application folder, making it fully portable.

---

## 👤 Author

Developed and maintained by **[Sobhan Bagherian](https://github.com/SobhanBagherian)**.

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
