#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SPAYDER MAN | Windows Command Center
A colorful, terminal-first Windows utility. Standard-library only.
Python 3.10+ | Windows 10/11
"""
from __future__ import annotations

import os
import sys
import re
import json
import time
import socket
import hashlib
import shutil
import getpass
import platform
import subprocess
import urllib.request
import urllib.error
import ssl
from pathlib import Path
from datetime import datetime

IS_WIN = os.name == "nt"
APP_NAME = "SPAYDER MAN"
CONFIG_DIR = Path.home() / ".spayder_man"
HISTORY_FILE = CONFIG_DIR / "history.json"

# Spider-Man inspired palette: red, blue, white (not a hacking-green theme).
RED = "\033[38;5;196m"
BLUE = "\033[38;5;39m"
WHITE = "\033[97m"
GRAY = "\033[90m"
YELLOW = "\033[38;5;220m"
RESET = "\033[0m"
BOLD = "\033[1m"

def color(text, c=WHITE):
    return f"{c}{text}{RESET}"

def clear():
    os.system("cls" if IS_WIN else "clear")

def pause():
    input(f"\n{GRAY}Press Enter to continue...{RESET}")

def banner():
    clear()
    print(color("╔══════════════════════════════════════════════════════════════════════╗", RED))
    print(color("║", RED) + color("   ____  ____   _    __   __ ____  ____  ____     __  __  ___  _   _  ", WHITE) + color("║", RED))
    print(color("║", RED) + color("  / ___||  _ \\ / \\   \\ \\ / /|  _ \\|  _ \\/ ___|   |  \\/  |/ _ \\| \\ | | ", WHITE) + color("║", RED))
    print(color("║", RED) + color("  \\___ \\| |_) / _ \\   \\ V / | |_) | |_) \\___ \\   | |\\/| | | | |  \\| | ", WHITE) + color("║", RED))
    print(color("║", RED) + color("   ___) |  __/ ___ \\   | |  |  __/|  _ < ___) |  | |  | | |_| | |\\  | ", WHITE) + color("║", RED))
    print(color("║", RED) + color("  |____/|_| /_/   \\_\\  |_|  |_|   |_| \\_\\____/   |_|  |_|\\___/|_| \\_| ", WHITE) + color("║", RED))
    print(color("║", RED) + color("                         SPAYDER MAN", RED + BOLD) + color("                         ║", RED))
    print(color("╚══════════════════════════════════════════════════════════════════════╝", RED))
    print(color("          WINDOWS COMMAND CENTER  •  DAILY TOOLS  •  SECURITY LAB", BLUE))
    print(color("          " + datetime.now().strftime("%A, %d %B %Y  |  %H:%M:%S"), GRAY))
    print()

def log_action(action):
    CONFIG_DIR.mkdir(exist_ok=True)
    try:
        data = json.loads(HISTORY_FILE.read_text(encoding="utf-8")) if HISTORY_FILE.exists() else []
        data.append({"time": datetime.now().isoformat(timespec="seconds"), "action": action})
        HISTORY_FILE.write_text(json.dumps(data[-300:], ensure_ascii=False, indent=2), encoding="utf-8")
    except Exception:
        pass

def run_command(args, timeout=15):
    try:
        return subprocess.run(args, capture_output=True, text=True, timeout=timeout,
                              errors="replace", shell=False)
    except Exception as exc:
        print(color(f"Command failed: {exc}", RED))
        return None

def is_admin():
    if not IS_WIN:
        return False
    try:
        import ctypes
        return bool(ctypes.windll.shell32.IsUserAnAdmin())
    except Exception:
        return False

def confirm(prompt):
    answer = input(color(prompt + " [y/N]: ", YELLOW)).strip().lower()
    return answer in ("y", "yes")

def menu(title, options):
    print(color(f"\n◆ {title}", RED + BOLD))
    for key, label in options:
        print(f"  {color(f'[{key}]', BLUE)} {label}")
    print(f"  {color('[0]', GRAY)} Back / Exit")

def search_files():
    term = input("Name or part of name to find: ").strip()
    if not term:
        return
    start = input(f"Search folder (Enter = {Path.home()}): ").strip()
    root = Path(start).expanduser() if start else Path.home()
    if not root.exists() or not root.is_dir():
        print(color("Folder not found.", RED)); return
    print(color("\nSearching... (Ctrl+C to stop)", BLUE))
    hits = 0
    try:
        for base, dirs, files in os.walk(root, onerror=lambda e: None):
            dirs[:] = [d for d in dirs if d not in ("Windows", "$Recycle.Bin", "System Volume Information")]
            for name in files + dirs:
                if term.casefold() in name.casefold():
                    print(Path(base) / name)
                    hits += 1
                    if hits >= 250:
                        print(color("Result limit reached (250). Narrow your search.", YELLOW))
                        raise StopIteration
    except (KeyboardInterrupt, StopIteration):
        pass
    print(color(f"\nFound: {hits}", BLUE))
    log_action(f"Search files: {term} in {root}")

def delete_item():
    raw = input("Full path of file/folder to delete: ").strip().strip('"')
    target = Path(raw).expanduser()
    if not target.exists():
        print(color("Path does not exist.", RED)); return
    print(color(f"Selected: {target}", YELLOW))
    print("This permanently deletes the selected item (it does not use Recycle Bin).")
    if not confirm("Are you absolutely sure?"):
        print("Cancelled."); return
    try:
        if target.is_dir():
            shutil.rmtree(target)
        else:
            target.unlink()
        print(color("Deleted.", BLUE)); log_action(f"Deleted: {target}")
    except Exception as exc:
        print(color(f"Could not delete: {exc}", RED))

def create_item():
    raw = input("Full path for new file/folder: ").strip().strip('"')
    target = Path(raw).expanduser()
    if target.exists():
        print(color("That path already exists.", YELLOW)); return
    kind = input("Create [f]ile or [d]irectory? ").strip().lower()
    try:
        target.parent.mkdir(parents=True, exist_ok=True)
        if kind == "d":
            target.mkdir()
        elif kind == "f":
            content = input("Initial text (leave blank for empty): ")
            target.write_text(content, encoding="utf-8")
        else:
            print("Choose f or d."); return
        print(color(f"Created: {target}", BLUE)); log_action(f"Created {kind}: {target}")
    except Exception as exc:
        print(color(f"Could not create: {exc}", RED))

def rename_item():
    src = Path(input("Current full path: ").strip().strip('"')).expanduser()
    if not src.exists():
        print(color("Path not found.", RED)); return
    name = input("New name (not full path): ").strip()
    if not name or name in (".", "..") or any(c in name for c in r'<>:"/\\|?*'):
        print(color("Invalid name.", RED)); return
    dst = src.with_name(name)
    if dst.exists():
        print(color("A file/folder with that name already exists.", RED)); return
    try:
        src.rename(dst)
        print(color(f"Renamed to: {dst}", BLUE)); log_action(f"Renamed {src} to {dst}")
    except Exception as exc:
        print(color(f"Rename failed: {exc}", RED))

def system_info():
    print(color("\nSYSTEM INFORMATION", RED + BOLD))
    print(f"Computer: {platform.node()}")
    print(f"Windows:  {platform.platform()}")
    print(f"User:     {getpass.getuser()}")
    print(f"Python:   {platform.python_version()}")
    print(f"Admin:    {'Yes' if is_admin() else 'No (standard user)'}")
    try:
        import ctypes
        class MEMORYSTATUSEX(ctypes.Structure):
            _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong),
                        ("ullTotalPhys", ctypes.c_ulonglong), ("ullAvailPhys", ctypes.c_ulonglong),
                        ("ullTotalPageFile", ctypes.c_ulonglong), ("ullAvailPageFile", ctypes.c_ulonglong),
                        ("ullTotalVirtual", ctypes.c_ulonglong), ("ullAvailVirtual", ctypes.c_ulonglong),
                        ("ullAvailExtendedVirtual", ctypes.c_ulonglong)]
        m = MEMORYSTATUSEX(); m.dwLength = ctypes.sizeof(MEMORYSTATUSEX)
        if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)):
            print(f"RAM:      {m.ullTotalPhys/1024**3:.1f} GB total | {m.ullAvailPhys/1024**3:.1f} GB free")
    except Exception:
        pass
    for drive in ("C:\\", "D:\\", "E:\\"):
        if Path(drive).exists():
            u = shutil.disk_usage(drive)
            print(f"{drive}  {u.free/1024**3:.1f} GB free / {u.total/1024**3:.1f} GB")
    log_action("Viewed system info")

def set_wallpaper():
    if not IS_WIN:
        print("Windows only."); return
    raw = input("Image path (JPG/BMP recommended): ").strip().strip('"')
    image = Path(raw).expanduser()
    if not image.is_file():
        print(color("Image not found.", RED)); return
    if not confirm(f"Set this as your desktop wallpaper: {image}?"):
        return
    try:
        import ctypes
        SPI_SETDESKWALLPAPER = 20
        SPIF_UPDATEINIFILE = 1
        SPIF_SENDCHANGE = 2
        ok = ctypes.windll.user32.SystemParametersInfoW(SPI_SETDESKWALLPAPER, 0, str(image), SPIF_UPDATEINIFILE | SPIF_SENDCHANGE)
        if ok:
            print(color("Wallpaper updated.", BLUE)); log_action(f"Changed wallpaper: {image}")
        else:
            print(color("Windows could not apply this image.", RED))
    except Exception as exc:
        print(color(str(exc), RED))

def rename_pc():
    current = platform.node()
    print(f"Current computer name: {current}")
    new = input("New computer name (1-15 letters/numbers/hyphens): ").strip()
    if not re.fullmatch(r"[A-Za-z0-9-]{1,15}", new) or new.startswith("-") or new.endswith("-"):
        print(color("Invalid computer name.", RED)); return
    if not confirm(f"Rename this PC from {current} to {new}? Admin rights required; restart later."):
        return
    if not is_admin():
        print(color("Run the program as Administrator to rename the PC.", YELLOW)); return
    ps = f"Rename-Computer -NewName '{new}' -Force"
    result = run_command(["powershell", "-NoProfile", "-NonInteractive", "-Command", ps], 20)
    if result and result.returncode == 0:
        print(color("Name changed. Restart Windows to apply it.", BLUE)); log_action(f"Renamed PC to {new}")
    elif result:
        print(color(result.stderr.strip() or result.stdout.strip() or "Rename failed.", RED))

def open_windows_tool():
    choices = {
        "1": ("Task Manager", ["taskmgr"]),
        "2": ("Settings", ["cmd", "/c", "start", "ms-settings:"]),
        "3": ("Device Manager", ["devmgmt.msc"]),
        "4": ("Control Panel", ["control"]),
        "5": ("Disk Management", ["diskmgmt.msc"]),
        "6": ("Services", ["services.msc"]),
        "7": ("Windows Security", ["cmd", "/c", "start", "windowsdefender:"]),
        "8": ("File Explorer / This PC", ["explorer", "shell:MyComputerFolder"]),
    }
    menu("OPEN WINDOWS TOOL", [(k, v[0]) for k, v in choices.items()])
    key = input("Select: ").strip()
    if key in choices:
        label, command = choices[key]
        try:
            # Use the Windows shell to launch system tools. This avoids
            # CreateProcess WinError 740 for tools registered as elevated.
            if key == "2":
                os.startfile("ms-settings:")
            elif key == "7":
                os.startfile("windowsdefender:")
            elif key == "8":
                os.startfile("shell:MyComputerFolder")
            else:
                os.startfile(command[0])
            log_action(f"Opened Windows tool: {label}")
        except OSError as exc:
            # Do not let a single Windows tool failure crash the whole app.
            print(color(f"Could not open {label}: {exc}", RED))
            if getattr(exc, "winerror", None) == 740:
                print(color("This tool requires elevated permissions. Close this window, "
                            "then run SPAYDER MAN as Administrator and try again.", YELLOW))
        except Exception as exc:
            print(color(f"Could not open {label}: {exc}", RED))

def startup_folders():
    if not IS_WIN: return
    print(color("\nSTARTUP FOLDERS (view/manage manually)", RED + BOLD))
    for label, path in [
        ("Current user", Path(os.getenv("APPDATA", "")) / r"Microsoft\Windows\Start Menu\Programs\Startup"),
        ("All users", Path(os.getenv("PROGRAMDATA", r"C:\ProgramData")) / r"Microsoft\Windows\Start Menu\Programs\Startup")
    ]:
        print(f"{label}: {path}")
        if path.exists():
            for item in path.iterdir():
                print("  -", item.name)
    if confirm("Open current user's Startup folder?"):
        subprocess.Popen(["explorer", str(Path(os.getenv("APPDATA", "")) / r"Microsoft\Windows\Start Menu\Programs\Startup")])
    log_action("Viewed startup folders")

def network_info():
    print(color("\nNETWORK INFORMATION", RED + BOLD))
    try:
        host = socket.gethostname()
        print("Host:", host)
        for item in socket.getaddrinfo(host, None, socket.AF_INET):
            print("IPv4:", item[4][0])
    except Exception as exc:
        print("Address lookup:", exc)
    result = run_command(["ipconfig"], 10)
    if result:
        print(result.stdout[:9000])
    log_action("Viewed network information")

def scan_private_network():
    print(color("\nPRIVATE NETWORK DISCOVERY", RED + BOLD))
    print("Scans only a private IPv4 subnet you specify. Use only on your own/authorized LAN.")
    subnet = input("Subnet in CIDR (example 192.168.1.0/24): ").strip()
    try:
        import ipaddress
        net = ipaddress.ip_network(subnet, strict=False)
        if not net.is_private or net.version != 4 or net.num_addresses > 256:
            print(color("Only private IPv4 networks with at most 256 addresses are allowed.", RED)); return
    except Exception:
        print(color("Invalid subnet.", RED)); return
    print(color("Checking common host response (TCP 445/80)...", BLUE))
    import concurrent.futures
    def probe(ip):
        for port in (445, 80):
            try:
                with socket.create_connection((str(ip), port), timeout=0.35):
                    return f"{ip} responds on TCP/{port}"
            except OSError:
                pass
        return None
    found = []
    try:
        with concurrent.futures.ThreadPoolExecutor(max_workers=32) as pool:
            for answer in pool.map(probe, net.hosts()):
                if answer:
                    found.append(answer); print(answer)
    except KeyboardInterrupt:
        print("Stopped.")
    print(color(f"Responsive hosts: {len(found)}", BLUE))
    log_action(f"Private LAN scan: {subnet}, {len(found)} responsive")

def security_status():
    print(color("\nWINDOWS SECURITY STATUS (read-only checks)", RED + BOLD))
    commands = [
        ("Microsoft Defender", ["powershell", "-NoProfile", "-Command",
         "Get-MpComputerStatus | Select-Object AntivirusEnabled,RealTimeProtectionEnabled,AntispywareEnabled | Format-List"]),
        ("Firewall profiles", ["powershell", "-NoProfile", "-Command",
         "Get-NetFirewallProfile | Select-Object Name,Enabled | Format-Table -AutoSize"]),
    ]
    for title, cmd in commands:
        print(color(f"\n{title}", BLUE))
        result = run_command(cmd, 20)
        if result:
            print(result.stdout.strip() or result.stderr.strip() or "No output.")
    log_action("Checked Windows security status")

def file_hash():
    raw = input("File path to analyze (file will NOT be executed): ").strip().strip('"')
    p = Path(raw).expanduser()
    if not p.is_file():
        print(color("File not found.", RED)); return
    if p.stat().st_size > 500 * 1024 * 1024:
        if not confirm("File is larger than 500 MB. Hash it anyway?"): return
    h = hashlib.sha256()
    try:
        with p.open("rb") as f:
            for block in iter(lambda: f.read(1024 * 1024), b""):
                h.update(block)
        print(color("\nSTATIC FILE REPORT", RED + BOLD))
        print("Name:", p.name)
        print("Size:", f"{p.stat().st_size:,} bytes")
        print("Modified:", datetime.fromtimestamp(p.stat().st_mtime))
        print("Extension:", p.suffix or "(none)")
        print("SHA-256:", h.hexdigest())
        if p.suffix.lower() in (".exe", ".dll", ".sys"):
            print("Type: Windows executable (metadata/hash only; not run)")
        log_action(f"SHA256 analyzed: {p}")
    except Exception as exc:
        print(color(f"Analysis failed: {exc}", RED))

def web_check():
    host = input("Website hostname (example.com; no URL/path): ").strip().lower()
    host = host.removeprefix("https://").removeprefix("http://").split("/")[0]
    if not re.fullmatch(r"[a-z0-9.-]{1,253}", host) or "." not in host:
        print(color("Invalid hostname.", RED)); return
    print(color(f"\nBASIC WEB SECURITY CHECK: {host}", RED + BOLD))
    try:
        ctx = ssl.create_default_context()
        with socket.create_connection((host, 443), timeout=5) as sock:
            with ctx.wrap_socket(sock, server_hostname=host) as ssock:
                cert = ssock.getpeercert()
                print("TLS:", ssock.version())
                print("Certificate subject:", cert.get("subject"))
                print("Certificate expires:", cert.get("notAfter"))
        req = urllib.request.Request("https://" + host, headers={"User-Agent": "SpayderMan-Security-Check/1.0"})
        with urllib.request.urlopen(req, timeout=8) as response:
            headers = {k.lower(): v for k, v in response.headers.items()}
            print("HTTP status:", response.status)
            checks = ["strict-transport-security", "content-security-policy", "x-content-type-options",
                      "x-frame-options", "referrer-policy", "permissions-policy"]
            for key in checks:
                print(f"{key}: {'PRESENT' if key in headers else 'MISSING'}")
            print("Set-Cookie:", "present" if "set-cookie" in headers else "not observed")
        log_action(f"Basic HTTPS/header check: {host}")
    except Exception as exc:
        print(color(f"Could not complete check: {exc}", YELLOW))

def dark_lab():
    menu("DARK LAB — SAFE DEMONSTRATIONS", [
        ("1", "Create a harmless fake 'system alert' text file"),
        ("2", "Create a desktop shortcut-like URL to This PC"),
        ("3", "Simulate a restart screen (no restart occurs)"),
        ("4", "Create a disposable test folder with sample files"),
    ])
    key = input("Select: ").strip()
    desktop = Path.home() / "Desktop"
    try:
        if key == "1":
            desktop.mkdir(exist_ok=True)
            p = desktop / "SPAYDER_DEMO_ALERT.txt"
            p.write_text("SPAYDER MAN DEMO\nThis is only a harmless text demonstration.\nNo system changes were made.\n", encoding="utf-8")
            print(color(f"Created: {p}", BLUE)); log_action("Created demo alert text")
        elif key == "2":
            desktop.mkdir(exist_ok=True)
            p = desktop / "This_PC_Demo.url"
            p.write_text("[InternetShortcut]\nURL=file:///C:/\n", encoding="utf-8")
            print(color(f"Created demo shortcut: {p}", BLUE))
            print("This opens the C: drive; it does not replace or delete the real This PC.")
            log_action("Created This PC demo URL")
        elif key == "3":
            if not confirm("Show a fake restart animation? Windows will NOT restart."): return
            for i in range(0, 101, 10):
                print(f"\r{RED}[ DEMO RESTART ] {i:3d}%  {'█' * (i//5)}", end="", flush=True)
                time.sleep(0.18)
            print(color("\nDemo complete. Your PC was not restarted.", BLUE))
            log_action("Ran simulated restart screen")
        elif key == "4":
            p = desktop / "SPAYDER_TEST_LAB"
            p.mkdir(parents=True, exist_ok=True)
            for n in range(1, 4):
                (p / f"sample_{n}.txt").write_text(f"Safe test file {n}\n", encoding="utf-8")
            print(color(f"Created disposable lab: {p}", BLUE))
            log_action("Created disposable test lab")
    except Exception as exc:
        print(color(f"Lab action failed: {exc}", RED))

def show_history():
    if not HISTORY_FILE.exists():
        print("No history yet."); return
    try:
        entries = json.loads(HISTORY_FILE.read_text(encoding="utf-8"))
        for item in entries[-30:]:
            print(f"{item.get('time','')}  {item.get('action','')}")
    except Exception as exc:
        print(color(str(exc), RED))

def command_mode():
    print(color("\nCOMMAND MODE — examples: find chrome | info | network | security | help", BLUE))
    while True:
        raw = input(color("spayder> ", RED + BOLD)).strip()
        if not raw: continue
        parts = raw.split(maxsplit=1)
        cmd = parts[0].lower()
        arg = parts[1] if len(parts) > 1 else ""
        if cmd in ("back", "exit", "quit"): break
        elif cmd == "help":
            print("find <name> | info | network | security | hash | web | history | back")
        elif cmd == "find":
            # Pass the search term through the same safe search UI.
            if arg:
                old = input
                try:
                    globals()["input"] = lambda prompt="": arg if "Name or part" in prompt else ("" if "Search folder" in prompt else old(prompt))
                    search_files()
                finally:
                    globals()["input"] = old
            else: search_files()
        elif cmd == "info": system_info()
        elif cmd == "network": network_info()
        elif cmd == "security": security_status()
        elif cmd == "hash": file_hash()
        elif cmd == "web": web_check()
        elif cmd == "history": show_history()
        else: print(color("Unknown command. Type help.", YELLOW))

def daily_menu():
    while True:
        menu("DAILY USE", [
            ("1", "Find files / folders"),
            ("2", "Delete a selected file / folder"),
            ("3", "Create a file / folder"),
            ("4", "Rename a file / folder"),
            ("5", "System information & disk space"),
            ("6", "Change desktop wallpaper"),
            ("7", "Rename this PC (Administrator)"),
            ("8", "Open Windows tools"),
            ("9", "View / open Startup folders"),
            ("10", "Command mode"),
        ])
        k = input("Select: ").strip()
        actions = {"1":search_files, "2":delete_item, "3":create_item, "4":rename_item,
                   "5":system_info, "6":set_wallpaper, "7":rename_pc,
                   "8":open_windows_tool, "9":startup_folders, "10":command_mode}
        if k == "0": break
        if k in actions:
            try:
                actions[k]()
            except Exception as exc:
                print(color(f"Operation failed safely: {exc}", RED))
            pause()

def white_menu():
    while True:
        menu("WHITE HAT SECURITY LAB", [
            ("1", "Network information"),
            ("2", "Discover responsive hosts on private LAN"),
            ("3", "Windows Defender / Firewall status"),
            ("4", "Static file hash & metadata analysis"),
            ("5", "Basic HTTPS / security-header check"),
        ])
        k = input("Select: ").strip()
        actions = {"1":network_info, "2":scan_private_network, "3":security_status,
                   "4":file_hash, "5":web_check}
        if k == "0": break
        if k in actions:
            try:
                actions[k]()
            except Exception as exc:
                print(color(f"Operation failed safely: {exc}", RED))
            pause()

def main():
    if not IS_WIN:
        print("SPAYDER MAN is designed for Windows 10/11.")
        input("Press Enter to exit."); return
    while True:
        banner()
        menu("MAIN MENU", [
            ("1", "DAILY USE  — files, Windows settings, system tools"),
            ("2", "WHITE HAT  — defensive checks & authorized lab"),
            ("3", "DARK LAB   — safe simulations & harmless demos"),
            ("4", "OPERATION HISTORY"),
            ("5", "COMMAND MODE"),
        ])
        k = input(color("\nChoose a section: ", RED + BOLD)).strip()
        if k == "0": break
        elif k == "1": daily_menu()
        elif k == "2": white_menu()
        elif k == "3": dark_lab(); pause()
        elif k == "4": show_history(); pause()
        elif k == "5": command_mode()
    clear()
    print(color("SPAYDER MAN signing off. Stay curious. 🕷", RED + BOLD))

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(color("\nCancelled by user.", YELLOW))
