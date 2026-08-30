#!/usr/bin/env python3
# =============================================================================
# Project:     IPTray
# Description: Minimalist Linux system tray tool for network & IP management
# Author:      Sobhan Bagherian
# Repository:  https://github.com/SobhanBagherian/IPTray
# License:     MIT
# =============================================================================

import json
import os
import time
import threading
import urllib.request
import urllib.error
import urllib.parse
import socket
import subprocess
import gi

gi.require_version("Gtk", "3.0")
gi.require_version("AyatanaAppIndicator3", "0.1")
gi.require_version("Notify", "0.7")

from gi.repository import Gtk, Gdk, GLib, Notify
from gi.repository import AyatanaAppIndicator3 as appindicator

# ============================================================
# Configuration
# ============================================================

APP_NAME = "IPTray"
APP_VERSION = "1.1.0"
APP_AUTHOR = "Sobhan Bagherian"
GITHUB_URL = "https://github.com/SobhanBagherian/IPTray"

API_URL = "http://ip-api.com/json/{ip}?fields=status,message,country,countryCode,city,zip,lat,lon,isp,org,as,query"
DEFAULT_PROXY = "http://127.0.0.1:10808"

# Save config file in the same directory as the script
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
CONFIG_FILE = os.path.join(CURRENT_DIR, "iptray.json")

REQUEST_TIMEOUT = 5

# ============================================================
# Core Application
# ============================================================

class IPTray:
    def __init__(self):
        self.display_mode = "icon"
        self.use_proxy = False
        self.proxy = DEFAULT_PROXY
        self.refresh_interval = 1 # minutes
        
        self.direct_data = {}
        self.proxied_data = {}
        self.last_direct_ip = None
        self.last_proxied_ip = None
        self.local_ip = self.get_local_ip()
        
        self.is_fetching = False
        self.timer_id = None

        self.load_config()
        Notify.init(APP_NAME)

        self.indicator = appindicator.Indicator.new(
            "iptray",
            "network-transmit-receive",
            appindicator.IndicatorCategory.APPLICATION_STATUS
        )
        self.indicator.set_status(appindicator.IndicatorStatus.ACTIVE)

        self.clipboard = Gtk.Clipboard.get(Gdk.SELECTION_CLIPBOARD)

        self.build_menu()
        self.update_ui_label()
        self.apply_proxy_visibility()

        self.refresh_ips()
        self.setup_auto_refresh()

    # ========================================================
    # Network Utilities
    # ========================================================
    @staticmethod
    def get_local_ip():
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.connect(("8.8.8.8", 80))
            ip = s.getsockname()[0]
            s.close()
            return ip
        except Exception:
            return "127.0.0.1"

    # ========================================================
    # Config Management
    # ========================================================
    def load_config(self):
        try:
            if os.path.exists(CONFIG_FILE):
                with open(CONFIG_FILE, "r", encoding="utf-8") as file:
                    data = json.load(file)
                    self.display_mode = data.get("display_mode", "icon")
                    self.use_proxy = data.get("use_proxy", False)
                    self.proxy = data.get("proxy", DEFAULT_PROXY)
                    self.refresh_interval = data.get("refresh_interval", 1)
        except Exception as e:
            print(f"[{APP_NAME}] Config load error: {e}")

    def save_config(self):
        try:
            with open(CONFIG_FILE, "w", encoding="utf-8") as file:
                json.dump({
                    "display_mode": self.display_mode,
                    "use_proxy": self.use_proxy,
                    "proxy": self.proxy,
                    "refresh_interval": self.refresh_interval
                }, file, indent=4)
        except Exception as error:
            print(f"[{APP_NAME}] Config save error: {error}")

    def setup_auto_refresh(self):
        if self.timer_id is not None:
            GLib.source_remove(self.timer_id)
        # Convert minutes to seconds for GLib
        self.timer_id = GLib.timeout_add_seconds(self.refresh_interval * 60, self.auto_refresh_callback)

    def auto_refresh_callback(self):
        self.refresh_ips()
        return True # Keep the timer running

    # ========================================================
    # UI Menu Construction
    # ========================================================
    def build_menu(self):
        self.menu = Gtk.Menu()

        # 0. Refresh Now Button (Top)
        refresh_item = Gtk.ImageMenuItem(label="Refresh Now")
        refresh_item.set_image(Gtk.Image.new_from_icon_name("view-refresh", Gtk.IconSize.MENU))
        refresh_item.connect("activate", lambda _: self.refresh_ips())
        self.menu.append(refresh_item)
        
        self.menu.append(Gtk.SeparatorMenuItem())

        # 1. Real IP
        self.direct_item = Gtk.MenuItem(label="Real IP: Loading...")
        self.direct_menu, self.direct_details, self.direct_copy = self.create_details_submenu()
        self.direct_item.set_submenu(self.direct_menu)
        self.menu.append(self.direct_item)

        # 2. Proxy IP
        self.proxied_item = Gtk.MenuItem(label="Proxy IP: Loading...")
        self.proxied_menu, self.proxied_details, self.proxied_copy = self.create_details_submenu()
        self.proxied_item.set_submenu(self.proxied_menu)
        self.menu.append(self.proxied_item)
        
        # 3. Local IP
        self.local_item = Gtk.MenuItem(label=f"Local IP: {self.local_ip}")
        self.local_item.connect("activate", lambda w: self.copy_to_clipboard(w, self.local_ip))
        self.menu.append(self.local_item)

        self.menu.append(Gtk.SeparatorMenuItem())

        # 4. IP & Domain Lookup
        lookup_item = Gtk.ImageMenuItem(label="Network Lookup")
        lookup_item.set_image(Gtk.Image.new_from_icon_name("system-search", Gtk.IconSize.MENU))
        lookup_item.connect("activate", self.open_lookup_window)
        self.menu.append(lookup_item)
        
        # 5. Ping Tool
        ping_item = Gtk.ImageMenuItem(label="Ping Test")
        ping_item.set_image(Gtk.Image.new_from_icon_name("network-wired", Gtk.IconSize.MENU))
        ping_item.connect("activate", self.open_ping_window)
        self.menu.append(ping_item)

        self.menu.append(Gtk.SeparatorMenuItem())

        # 6. Proxy Settings
        proxy_item = Gtk.ImageMenuItem(label="Settings")
        proxy_item.set_image(Gtk.Image.new_from_icon_name("preferences-system", Gtk.IconSize.MENU))
        proxy_item.connect("activate", self.open_settings_window)
        self.menu.append(proxy_item)

        # 7. Display Mode
        mode_menu = Gtk.Menu()
        mode_item = Gtk.MenuItem(label="Display Mode")
        mode_item.set_submenu(mode_menu)
        self.menu.append(mode_item)

        self.radio_icon = Gtk.RadioMenuItem(label="Icon Only")
        self.radio_direct = Gtk.RadioMenuItem(group=self.radio_icon, label="Show Real IP")
        self.radio_proxied = Gtk.RadioMenuItem(group=self.radio_icon, label="Show Proxy IP")

        mode_menu.append(self.radio_icon)
        mode_menu.append(self.radio_direct)
        mode_menu.append(self.radio_proxied)

        if self.display_mode == "direct": self.radio_direct.set_active(True)
        elif self.display_mode == "proxied": self.radio_proxied.set_active(True)
        else: self.radio_icon.set_active(True)

        self.radio_icon.connect("toggled", self.on_mode_changed, "icon")
        self.radio_direct.connect("toggled", self.on_mode_changed, "direct")
        self.radio_proxied.connect("toggled", self.on_mode_changed, "proxied")

        self.menu.append(Gtk.SeparatorMenuItem())

        # 8. About & Quit
        about_item = Gtk.ImageMenuItem(label="About")
        about_item.set_image(Gtk.Image.new_from_icon_name("help-about", Gtk.IconSize.MENU))
        about_item.connect("activate", self.open_about_window)
        self.menu.append(about_item)

        quit_item = Gtk.ImageMenuItem(label="Quit")
        quit_item.set_image(Gtk.Image.new_from_icon_name("application-exit", Gtk.IconSize.MENU))
        quit_item.connect("activate", lambda _: Gtk.main_quit())
        self.menu.append(quit_item)

        self.menu.show_all()
        self.indicator.set_menu(self.menu)

    def create_details_submenu(self):
        menu = Gtk.Menu()
        items = {}
        keys = ["IP", "City", "Country", "ISP", "ASN"]

        for key in keys:
            item = Gtk.MenuItem(label=f"{key}: Loading...")
            item.set_sensitive(False)
            menu.append(item)
            items[key] = item
            
        menu.append(Gtk.SeparatorMenuItem())
        
        copy_item = Gtk.ImageMenuItem(label="Copy IP Address")
        copy_item.set_image(Gtk.Image.new_from_icon_name("edit-copy", Gtk.IconSize.MENU))
        menu.append(copy_item)

        return menu, items, copy_item

    # ========================================================
    # Logic & Handlers
    # ========================================================
    def send_notification(self, title, message, icon="dialog-information"):
        notification = Notify.Notification.new(title, message, icon)
        notification.show()

    def copy_to_clipboard(self, widget, text):
        if text:
            self.clipboard.set_text(text, -1)
            self.send_notification("Clipboard", f"Copied: {text}", "edit-copy")

    def on_mode_changed(self, radio, mode):
        if radio.get_active():
            self.display_mode = mode
            self.save_config()
            self.update_ui_label()

    def apply_proxy_visibility(self):
        self.proxied_item.set_visible(self.use_proxy)
        self.radio_proxied.set_visible(self.use_proxy)
        
        if not self.use_proxy and self.display_mode == "proxied":
            self.radio_direct.set_active(True)
            self.display_mode = "direct"
            self.save_config()

    def get_short_info(self, data):
        if data.get("status") == "success":
            return f"{data.get('query', 'N/A')} | {data.get('country', 'Unknown')}"
        return data.get("message", "Offline")

    def update_ui_label(self):
        if self.display_mode == "direct":
            self.indicator.set_label(self.get_short_info(self.direct_data), "")
        elif self.display_mode == "proxied" and self.use_proxy:
            self.indicator.set_label(self.get_short_info(self.proxied_data), "")
        else:
            self.indicator.set_label("", "")

    def update_details_submenu(self, items, copy_btn, data, is_proxy=False):
        if data.get("status") == "success":
            ip = data.get('query', 'N/A')
            items["IP"].set_label(f"IP: {ip}")
            items["City"].set_label(f"City: {data.get('city', 'N/A')}")
            items["Country"].set_label(f"Country: {data.get('country', 'N/A')}")
            items["ISP"].set_label(f"ISP: {data.get('isp', 'N/A')}")
            items["ASN"].set_label(f"ASN: {data.get('as', 'N/A')}")
            
            if hasattr(copy_btn, 'handler_id'):
                copy_btn.disconnect(copy_btn.handler_id)
            copy_btn.handler_id = copy_btn.connect("activate", self.copy_to_clipboard, ip)
            copy_btn.set_sensitive(True)

            if is_proxy and self.use_proxy:
                if self.last_proxied_ip and self.last_proxied_ip != ip:
                    self.send_notification("Proxy Changed", f"New IP: {ip}\nLocation: {data.get('country')}", "network-vpn")
                self.last_proxied_ip = ip
        else:
            msg = data.get("message", "Failed")
            for key, item in items.items():
                item.set_label(f"{key}: {msg}")
            copy_btn.set_sensitive(False)
            
            if is_proxy and self.use_proxy and self.last_proxied_ip is not None:
                self.send_notification("Proxy Disconnected", "Connection lost.", "network-error")
                self.last_proxied_ip = None

    # ========================================================
    # Network Requests
    # ========================================================
    def get_ip(self, ip=None, use_proxy=False):
        try:
            url = API_URL.format(ip=urllib.parse.quote(ip) if ip else "")
            handlers = []
            if use_proxy and self.proxy:
                handlers.append(urllib.request.ProxyHandler({"http": self.proxy, "https": self.proxy}))
            else:
                handlers.append(urllib.request.ProxyHandler({}))

            opener = urllib.request.build_opener(*handlers)
            req = urllib.request.Request(url, headers={"User-Agent": f"IPTray/{APP_VERSION}"})
            
            with opener.open(req, timeout=REQUEST_TIMEOUT) as response:
                data = json.loads(response.read().decode("utf-8"))
                
            if data.get("status") != "success":
                return {"status": "fail", "message": data.get("message", "API Error")}
            return data

        except Exception:
            return {"status": "fail", "message": "Network Error"}

    def fetch_worker(self):
        direct = self.get_ip(use_proxy=False)
        proxied = self.get_ip(use_proxy=True) if self.use_proxy else {"status": "disabled", "message": "Proxy is disabled"}
        GLib.idle_add(self.update_ips, direct, proxied)

    def update_ips(self, direct, proxied):
        self.direct_data = direct
        self.proxied_data = proxied

        self.direct_item.set_label(f"Real IP: {self.get_short_info(direct)}")
        if self.use_proxy:
            self.proxied_item.set_label(f"Proxy IP: {self.get_short_info(proxied)}")
        
        self.local_ip = self.get_local_ip()
        self.local_item.set_label(f"Local IP: {self.local_ip}")

        self.update_details_submenu(self.direct_details, self.direct_copy, direct, is_proxy=False)
        if self.use_proxy:
            self.update_details_submenu(self.proxied_details, self.proxied_copy, proxied, is_proxy=True)
            
        self.update_ui_label()

        if not self.use_proxy:
            self.indicator.set_icon_full("network-transmit-receive", "Connected")
        elif proxied.get("status") == "success":
            self.indicator.set_icon_full("network-transmit-receive", "Proxy Connected")
        else:
            self.indicator.set_icon_full("network-error", "Proxy Error")
            
        self.is_fetching = False
        return False

    def refresh_ips(self):
        if self.is_fetching:
            return False
            
        self.is_fetching = True
        self.direct_item.set_label("Real IP: Fetching...")
        if self.use_proxy:
            self.proxied_item.set_label("Proxy IP: Fetching...")
            
        threading.Thread(target=self.fetch_worker, daemon=True).start()
        return True

    # ========================================================
    # UI Windows (Modern GTK)
    # ========================================================
    def create_modern_window(self, title, width, height):
        win = Gtk.Window(title=title)
        win.set_default_size(width, height)
        win.set_position(Gtk.WindowPosition.CENTER)
        win.set_border_width(15)
        
        hb = Gtk.HeaderBar()
        hb.set_show_close_button(True)
        hb.props.title = title
        win.set_titlebar(hb)
        return win, hb
        
    def open_about_window(self, _widget):
        about = Gtk.AboutDialog()
        about.set_program_name(APP_NAME)
        about.set_version(APP_VERSION)
        about.set_authors([APP_AUTHOR])
        about.set_comments("A minimalist system tray tool for network and IP management.")
        about.set_website(GITHUB_URL)
        about.set_website_label("View on GitHub")
        about.set_logo_icon_name("network-wired")
        about.set_license_type(Gtk.License.MIT_X11)
        
        about.connect("response", lambda d, r: d.destroy())
        about.show_all()

    def open_lookup_window(self, _widget):
        win, hb = self.create_modern_window("Network Lookup", 450, 400)
        
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=15)
        win.add(box)

        input_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        entry = Gtk.Entry(placeholder_text="IP or Domain (e.g. 8.8.8.8 or github.com)")
        entry.set_hexpand(True)
        
        lookup_btn = Gtk.Button(label="Search")
        lookup_btn.get_style_context().add_class("suggested-action")
        
        input_box.pack_start(entry, True, True, 0)
        input_box.pack_start(lookup_btn, False, False, 0)
        box.pack_start(input_box, False, False, 0)

        result_text = Gtk.TextView()
        result_text.set_editable(False)
        result_text.set_cursor_visible(False)
        result_text.set_left_margin(10)
        result_text.set_right_margin(10)
        
        import gi
        gi.require_version('Pango', '1.0')
        from gi.repository import Pango
        result_text.modify_font(Pango.FontDescription("Monospace"))
        
        scroll = Gtk.ScrolledWindow()
        scroll.add(result_text)
        scroll.set_vexpand(True)
        box.pack_start(scroll, True, True, 0)

        def perform_lookup():
            target = entry.get_text().strip()
            if not target: return
            
            lookup_btn.set_sensitive(False)
            result_text.get_buffer().set_text("Resolving data...\nPlease wait.")

            def worker():
                domain_header = ""
                ip_to_query = target

                try:
                    socket.inet_aton(target)
                except socket.error:
                    try:
                        hostname, aliases, ips = socket.gethostbyname_ex(target)
                        if ips:
                            ip_to_query = ips[0]
                            domain_header = f"Domain: {hostname}\nResolved IPs: {', '.join(ips)}\n"
                            if aliases:
                                domain_header += f"Aliases: {', '.join(aliases)}\n"
                            domain_header += "-" * 40 + "\n\n"
                    except socket.gaierror:
                        GLib.idle_add(show_error, f"DNS Resolution failed for: {target}")
                        return

                data = self.get_ip(ip=ip_to_query, use_proxy=False)
                GLib.idle_add(show_result, data, domain_header)

            def show_error(error_msg):
                lookup_btn.set_sensitive(True)
                result_text.get_buffer().set_text(error_msg)
                return False

            def show_result(data, domain_header):
                lookup_btn.set_sensitive(True)
                if data.get("status") == "success":
                    info = domain_header + "\n".join([
                        f"IP Address  : {data.get('query')}",
                        f"Location    : {data.get('city')}, {data.get('country')} ({data.get('countryCode')})",
                        f"ISP         : {data.get('isp')}",
                        f"Organization: {data.get('org')}",
                        f"ASN         : {data.get('as')}",
                        f"Coordinates : {data.get('lat')}, {data.get('lon')}"
                    ])
                else:
                    info = f"Error: {data.get('message', 'Failed to fetch data')}"
                result_text.get_buffer().set_text(info)
                return False

            threading.Thread(target=worker, daemon=True).start()

        lookup_btn.connect("clicked", lambda _: perform_lookup())
        entry.connect("activate", lambda _: perform_lookup())
        
        win.show_all()
        entry.grab_focus()

    def open_ping_window(self, _widget):
        win, hb = self.create_modern_window("Ping Test", 450, 300)
        
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=15)
        win.add(box)

        input_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        entry = Gtk.Entry(placeholder_text="Target IP or Domain (e.g. 1.1.1.1)")
        entry.set_hexpand(True)
        
        ping_btn = Gtk.Button(label="Start Ping")
        ping_btn.get_style_context().add_class("suggested-action")
        
        input_box.pack_start(entry, True, True, 0)
        input_box.pack_start(ping_btn, False, False, 0)
        box.pack_start(input_box, False, False, 0)

        result_text = Gtk.TextView()
        result_text.set_editable(False)
        result_text.set_cursor_visible(False)
        result_text.set_left_margin(10)
        
        import gi
        gi.require_version('Pango', '1.0')
        from gi.repository import Pango
        result_text.modify_font(Pango.FontDescription("Monospace"))
        
        scroll = Gtk.ScrolledWindow()
        scroll.add(result_text)
        scroll.set_vexpand(True)
        box.pack_start(scroll, True, True, 0)

        def run_ping():
            target = entry.get_text().strip()
            if not target: return
            
            ping_btn.set_sensitive(False)
            buffer = result_text.get_buffer()
            buffer.set_text(f"Pinging {target}...\n")

            def worker():
                try:
                    process = subprocess.Popen(
                        ["ping", "-c", "4", target],
                        stdout=subprocess.PIPE,
                        stderr=subprocess.STDOUT,
                        text=True
                    )
                    
                    for line in iter(process.stdout.readline, ''):
                        GLib.idle_add(append_text, line)
                        
                    process.stdout.close()
                    process.wait()
                except Exception as e:
                    GLib.idle_add(append_text, f"\nError executing ping: {e}")
                finally:
                    GLib.idle_add(enable_btn)

            def append_text(text):
                end_iter = buffer.get_end_iter()
                buffer.insert(end_iter, text)
                mark = buffer.create_mark(None, buffer.get_end_iter(), False)
                result_text.scroll_to_mark(mark, 0.0, True, 0.0, 1.0)
                return False
                
            def enable_btn():
                ping_btn.set_sensitive(True)
                return False

            threading.Thread(target=worker, daemon=True).start()

        ping_btn.connect("clicked", lambda _: run_ping())
        entry.connect("activate", lambda _: run_ping())
        win.show_all()
        entry.grab_focus()

    def open_settings_window(self, _widget):
        win, hb = self.create_modern_window("Settings", 400, 220)
        
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=15)
        win.add(box)

        # Proxy Toggle
        switch_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        switch_label = Gtk.Label(label="Enable Proxy Features:")
        proxy_switch = Gtk.Switch()
        proxy_switch.set_active(self.use_proxy)
        
        switch_box.pack_start(switch_label, False, False, 0)
        switch_box.pack_end(proxy_switch, False, False, 0)
        box.pack_start(switch_box, False, False, 0)

        # Proxy Address
        box.pack_start(Gtk.Label(label="HTTP/HTTPS Proxy Address:", xalign=0), False, False, 0)
        proxy_entry = Gtk.Entry()
        proxy_entry.set_text(self.proxy)
        proxy_entry.set_sensitive(self.use_proxy)
        box.pack_start(proxy_entry, False, False, 0)

        # Refresh Interval
        interval_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        interval_label = Gtk.Label(label="Auto-refresh interval (minutes):")
        
        adj = Gtk.Adjustment(value=self.refresh_interval, lower=1, upper=60, step_increment=1, page_increment=5, page_size=0)
        interval_spin = Gtk.SpinButton(adjustment=adj, numeric=True)
        
        interval_box.pack_start(interval_label, False, False, 0)
        interval_box.pack_end(interval_spin, False, False, 0)
        box.pack_start(interval_box, False, False, 0)

        def on_switch_toggled(switch, gparam):
            proxy_entry.set_sensitive(switch.get_active())
            
        proxy_switch.connect("notify::active", on_switch_toggled)

        # Save Button
        save_btn = Gtk.Button(label="Save & Apply")
        save_btn.get_style_context().add_class("suggested-action")
        box.pack_start(save_btn, False, False, 0)

        def save():
            self.use_proxy = proxy_switch.get_active()
            self.proxy = proxy_entry.get_text().strip()
            self.refresh_interval = int(interval_spin.get_value())
            
            self.save_config()
            self.apply_proxy_visibility()
            self.setup_auto_refresh()
            
            self.send_notification("Settings Updated", "Configuration saved.", "preferences-system")
            win.destroy()
            self.refresh_ips()

        save_btn.connect("clicked", lambda _: save())
        proxy_entry.connect("activate", lambda _: save())
        win.show_all()

# ============================================================
# Main Execution
# ============================================================
if __name__ == "__main__":
    try:
        os.environ["GTK_CSD"] = "1"
        app = IPTray()
        Gtk.main()
    except KeyboardInterrupt:
        pass
    except Exception as error:
        print(f"[{APP_NAME}] Fatal error: {error}")
