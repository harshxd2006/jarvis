"""
JARVIS PC Controller - Full system control
"""
import os
import sys
import subprocess
import pyautogui
import pyperclip
import time
import json
import ctypes
import webbrowser
from pathlib import Path

# Windows-specific imports
if sys.platform == 'win32':
    import winshell
    from ctypes import cast, POINTER
    from comtypes import CLSCTX_ALL
    from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
    try:
        import screen_brightness_control as sbc
    except ImportError:
        sbc = None


class PCController:
    def __init__(self):
        self.pyautogui_setup()

    def pyautogui_setup(self):
        pyautogui.FAILSAFE = True
        pyautogui.PAUSE = 0.3

    # ==========================================
    # POWER MANAGEMENT
    # ==========================================
    def shutdown(self, delay=0):
        """Shutdown the PC"""
        if sys.platform == 'win32':
            os.system(f'shutdown /s /t {delay}')
        else:
            os.system(f'shutdown -h +{delay // 60}')
        return "Initiating system shutdown..."

    def restart(self, delay=0):
        """Restart the PC"""
        if sys.platform == 'win32':
            os.system(f'shutdown /r /t {delay}')
        else:
            os.system(f'shutdown -r +{delay // 60}')
        return "Initiating system restart..."

    def cancel_shutdown(self):
        """Cancel scheduled shutdown"""
        if sys.platform == 'win32':
            os.system('shutdown /a')
        else:
            os.system('shutdown -c')
        return "Shutdown cancelled."

    def sleep(self):
        """Put PC to sleep"""
        if sys.platform == 'win32':
            os.system('rundll32.exe powrprof.dll,SetSuspendState 0,1,0')
        return "System entering sleep mode..."

    def lock(self):
        """Lock the PC"""
        if sys.platform == 'win32':
            ctypes.windll.user32.LockWorkStation()
        else:
            os.system('gnome-screensaver-command -l')
        return "System locked."

    def logoff(self):
        """Log off current user"""
        if sys.platform == 'win32':
            os.system('shutdown /l')
        return "Logging off..."

    # ==========================================
    # VOLUME CONTROL
    # ==========================================
    def get_volume(self) -> int:
        """Get current system volume"""
        if sys.platform == 'win32':
            devices = AudioUtilities.GetSpeakers()
            interface = devices.Activate(
                IAudioEndpointVolume._iid_, CLSCTX_ALL, None
            )
            volume = cast(interface, POINTER(IAudioEndpointVolume))
            current = volume.GetMasterVolumeLevelScalar()
            return int(current * 100)
        return 50

    def set_volume(self, level: int):
        """Set system volume (0-100)"""
        level = max(0, min(100, level))
        if sys.platform == 'win32':
            devices = AudioUtilities.GetSpeakers()
            interface = devices.Activate(
                IAudioEndpointVolume._iid_, CLSCTX_ALL, None
            )
            volume = cast(interface, POINTER(IAudioEndpointVolume))
            volume.SetMasterVolumeLevelScalar(level / 100, None)
        return f"Volume set to {level}%"

    def mute(self):
        """Toggle mute"""
        if sys.platform == 'win32':
            devices = AudioUtilities.GetSpeakers()
            interface = devices.Activate(
                IAudioEndpointVolume._iid_, CLSCTX_ALL, None
            )
            volume = cast(interface, POINTER(IAudioEndpointVolume))
            current_mute = volume.GetMute()
            volume.SetMute(not current_mute, None)
        return "Audio muted." if not current_mute else "Audio unmuted."

    def volume_up(self, step=10):
        current = self.get_volume()
        return self.set_volume(current + step)

    def volume_down(self, step=10):
        current = self.get_volume()
        return self.set_volume(current - step)

    # ==========================================
    # BRIGHTNESS CONTROL
    # ==========================================
    def get_brightness(self) -> int:
        """Get current screen brightness"""
        try:
            if sbc:
                return sbc.get_brightness()[0]
        except Exception:
            pass
        return 50

    def set_brightness(self, level: int):
        """Set screen brightness (0-100)"""
        level = max(0, min(100, level))
        try:
            if sbc:
                sbc.set_brightness(level)
        except Exception:
            pass
        return f"Brightness set to {level}%"

    # ==========================================
    # APPLICATION MANAGEMENT
    # ==========================================
    def open_application(self, app_name: str):
        """Open an application by name"""
        app_map = {
            # Browsers
            "chrome": "chrome",
            "google chrome": "chrome",
            "firefox": "firefox",
            "edge": "msedge",
            "brave": "brave",
            
            # Microsoft Office
            "word": "winword",
            "excel": "excel",
            "powerpoint": "powerpnt",
            "outlook": "outlook",
            "onenote": "onenote",
            "teams": "teams",
            
            # System Tools
            "notepad": "notepad",
            "calculator": "calc",
            "paint": "mspaint",
            "task manager": "taskmgr",
            "command prompt": "cmd",
            "cmd": "cmd",
            "terminal": "wt",
            "powershell": "powershell",
            "control panel": "control",
            "settings": "ms-settings:",
            "file explorer": "explorer",
            "explorer": "explorer",
            "device manager": "devmgmt.msc",
            "disk management": "diskmgmt.msc",
            "registry editor": "regedit",
            "snipping tool": "snippingtool",
            
            # Development
            "vscode": "code",
            "visual studio code": "code",
            "visual studio": "devenv",
            "android studio": "studio64",
            "pycharm": "pycharm64",
            "intellij": "idea64",
            "sublime": "sublime_text",
            "git bash": "git-bash",
            "postman": "postman",
            
            # Media
            "spotify": "spotify",
            "vlc": "vlc",
            "obs": "obs64",
            
            # Communication
            "discord": "discord",
            "telegram": "telegram",
            "whatsapp": "whatsapp",
            "slack": "slack",
            "zoom": "zoom",
            "skype": "skype",
            
            # Design
            "photoshop": "photoshop",
            "figma": "figma",
            "blender": "blender",
            
            # Gaming
            "steam": "steam",
            "epic games": "epicgameslauncher",
        }

        app_cmd = app_map.get(app_name.lower(), app_name)

        try:
            if app_cmd.startswith("ms-settings"):
                os.system(f'start {app_cmd}')
            elif app_cmd.endswith(".msc"):
                os.system(f'start {app_cmd}')
            else:
                subprocess.Popen(
                    app_cmd, shell=True,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL
                )
            return f"Opening {app_name}..."
        except Exception as e:
            # Try searching in Start Menu
            try:
                os.system(f'start "" "{app_name}"')
                return f"Opening {app_name}..."
            except Exception:
                return f"Could not open {app_name}: {str(e)}"

    def close_application(self, app_name: str):
        """Close an application by name"""
        close_map = {
            "chrome": "chrome.exe",
            "firefox": "firefox.exe",
            "edge": "msedge.exe",
            "notepad": "notepad.exe",
            "word": "WINWORD.EXE",
            "excel": "EXCEL.EXE",
            "vscode": "Code.exe",
            "spotify": "Spotify.exe",
            "discord": "Discord.exe",
            "vlc": "vlc.exe",
            "teams": "Teams.exe",
            "telegram": "Telegram.exe",
        }

        process_name = close_map.get(app_name.lower(), f"{app_name}.exe")
        
        try:
            if sys.platform == 'win32':
                os.system(f'taskkill /f /im {process_name}')
            else:
                os.system(f'pkill -f {app_name}')
            return f"Closed {app_name}."
        except Exception as e:
            return f"Could not close {app_name}: {str(e)}"

    # ==========================================
    # WEB OPERATIONS
    # ==========================================
    def open_website(self, url: str):
        """Open a website"""
        if not url.startswith(('http://', 'https://')):
            url = 'https://' + url
        webbrowser.open(url)
        return f"Opening {url}..."

    def search_google(self, query: str):
        """Search Google"""
        url = f"https://www.google.com/search?q={query.replace(' ', '+')}"
        webbrowser.open(url)
        return f"Searching Google for: {query}"

    def search_youtube(self, query: str):
        """Search YouTube"""
        url = f"https://www.youtube.com/results?search_query={query.replace(' ', '+')}"
        webbrowser.open(url)
        return f"Searching YouTube for: {query}"

    def play_youtube(self, query: str):
        """Play first YouTube result"""
        try:
            import pywhatkit
            pywhatkit.playonyt(query)
            return f"Playing '{query}' on YouTube..."
        except Exception:
            return self.search_youtube(query)

    # ==========================================
    # FILE OPERATIONS
    # ==========================================
    def open_folder(self, path: str):
        """Open a folder in file explorer"""
        path = os.path.expanduser(path)
        if os.path.exists(path):
            if sys.platform == 'win32':
                os.startfile(path)
            else:
                subprocess.Popen(['xdg-open', path])
            return f"Opening folder: {path}"
        return f"Folder not found: {path}"

    def open_file(self, filepath: str):
        """Open a file with default application"""
        filepath = os.path.expanduser(filepath)
        if os.path.exists(filepath):
            if sys.platform == 'win32':
                os.startfile(filepath)
            else:
                subprocess.Popen(['xdg-open', filepath])
            return f"Opening file: {filepath}"
        return f"File not found: {filepath}"

    def create_folder(self, path: str):
        """Create a new folder"""
        path = os.path.expanduser(path)
        os.makedirs(path, exist_ok=True)
        return f"Folder created: {path}"

    def create_file(self, filepath: str, content: str = ""):
        """Create a new file with optional content"""
        filepath = os.path.expanduser(filepath)
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        with open(filepath, 'w') as f:
            f.write(content)
        return f"File created: {filepath}"

    def delete_file(self, filepath: str):
        """Delete a file"""
        filepath = os.path.expanduser(filepath)
        if os.path.exists(filepath):
            os.remove(filepath)
            return f"File deleted: {filepath}"
        return f"File not found: {filepath}"

    def list_files(self, path: str = ".") -> list:
        """List files in a directory"""
        path = os.path.expanduser(path)
        if os.path.exists(path):
            items = []
            for item in os.listdir(path):
                full_path = os.path.join(path, item)
                items.append({
                    "name": item,
                    "type": "folder" if os.path.isdir(full_path) else "file",
                    "size": os.path.getsize(full_path) if os.path.isfile(full_path) else 0
                })
            return items
        return []

    def search_files(self, filename: str, search_path: str = None) -> list:
        """Search for files by name"""
        if search_path is None:
            search_path = os.path.expanduser("~")

        results = []
        for root, dirs, files in os.walk(search_path):
            for file in files:
                if filename.lower() in file.lower():
                    results.append(os.path.join(root, file))
                    if len(results) >= 20:
                        return results
        return results

    def empty_recycle_bin(self):
        """Empty the recycle bin"""
        try:
            if sys.platform == 'win32':
                winshell.recycle_bin().empty(
                    confirm=False, show_progress=False, sound=False
                )
            return "Recycle bin emptied."
        except Exception as e:
            return f"Error: {str(e)}"

    # ==========================================
    # SCREENSHOT & SCREEN
    # ==========================================
    def take_screenshot(self, filename: str = None):
        """Take a screenshot"""
        if filename is None:
            from datetime import datetime
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = os.path.expanduser(
                f"~/Desktop/jarvis_screenshot_{timestamp}.png"
            )
        screenshot = pyautogui.screenshot()
        screenshot.save(filename)
        return f"Screenshot saved: {filename}"

    def get_screen_resolution(self):
        """Get screen resolution"""
        size = pyautogui.size()
        return {"width": size[0], "height": size[1]}

    # ==========================================
    # KEYBOARD & MOUSE AUTOMATION
    # ==========================================
    def type_text(self, text: str):
        """Type text using keyboard"""
        pyautogui.typewrite(text, interval=0.02)
        return f"Typed: {text}"

    def hotkey(self, *keys):
        """Press hotkey combination"""
        pyautogui.hotkey(*keys)
        return f"Pressed: {' + '.join(keys)}"

    def press_key(self, key: str):
        """Press a single key"""
        pyautogui.press(key)
        return f"Pressed: {key}"

    def copy_to_clipboard(self, text: str):
        """Copy text to clipboard"""
        pyperclip.copy(text)
        return "Copied to clipboard."

    def get_clipboard(self) -> str:
        """Get clipboard content"""
        return pyperclip.paste()

    # ==========================================
    # WIFI & NETWORK
    # ==========================================
    def get_wifi_networks(self) -> list:
        """List available WiFi networks"""
        try:
            if sys.platform == 'win32':
                result = subprocess.run(
                    ['netsh', 'wlan', 'show', 'network'],
                    capture_output=True, text=True
                )
                networks = []
                for line in result.stdout.split('\n'):
                    if 'SSID' in line and 'BSSID' not in line:
                        ssid = line.split(':')[1].strip()
                        if ssid:
                            networks.append(ssid)
                return networks
        except Exception:
            pass
        return []

    def get_ip_address(self) -> dict:
        """Get IP addresses"""
        import socket
        hostname = socket.gethostname()
        local_ip = socket.gethostbyname(hostname)

        try:
            import requests
            public_ip = requests.get(
                'https://api.ipify.org', timeout=5
            ).text
        except Exception:
            public_ip = "N/A"

        return {
            "hostname": hostname,
            "local_ip": local_ip,
            "public_ip": public_ip
        }

    def speed_test(self) -> dict:
        """Run internet speed test"""
        try:
            import speedtest
            st = speedtest.Speedtest()
            st.get_best_server()
            download = round(st.download() / 1_000_000, 2)
            upload = round(st.upload() / 1_000_000, 2)
            ping = round(st.results.ping, 2)
            return {
                "download": f"{download} Mbps",
                "upload": f"{upload} Mbps",
                "ping": f"{ping} ms"
            }
        except Exception as e:
            return {"error": str(e)}

    # ==========================================
    # SYSTEM COMMANDS
    # ==========================================
    def run_command(self, command: str) -> str:
        """Run a shell command"""
        try:
            result = subprocess.run(
                command, shell=True,
                capture_output=True, text=True, timeout=30
            )
            return result.stdout if result.stdout else result.stderr
        except subprocess.TimeoutExpired:
            return "Command timed out."
        except Exception as e:
            return f"Error: {str(e)}"

    def get_installed_apps(self) -> list:
        """Get list of installed applications"""
        apps = []
        if sys.platform == 'win32':
            try:
                result = subprocess.run(
                    ['wmic', 'product', 'get', 'name'],
                    capture_output=True, text=True
                )
                for line in result.stdout.split('\n'):
                    name = line.strip()
                    if name and name != 'Name':
                        apps.append(name)
            except Exception:
                pass
        return apps

    def set_wallpaper(self, image_path: str):
        """Set desktop wallpaper"""
        image_path = os.path.abspath(image_path)
        if sys.platform == 'win32':
            ctypes.windll.user32.SystemParametersInfoW(
                20, 0, image_path, 3
            )
        return f"Wallpaper set to: {image_path}"

    def toggle_dark_mode(self):
        """Toggle Windows dark mode"""
        if sys.platform == 'win32':
            import winreg
            key_path = r"SOFTWARE\Microsoft\Windows\CurrentVersion\Themes\Personalize"
            try:
                key = winreg.OpenKey(
                    winreg.HKEY_CURRENT_USER, key_path, 0,
                    winreg.KEY_READ | winreg.KEY_WRITE
                )
                current, _ = winreg.QueryValueEx(key, "AppsUseLightTheme")
                new_value = 0 if current == 1 else 1
                winreg.SetValueEx(
                    key, "AppsUseLightTheme", 0,
                    winreg.REG_DWORD, new_value
                )
                winreg.SetValueEx(
                    key, "SystemUsesLightTheme", 0,
                    winreg.REG_DWORD, new_value
                )
                winreg.CloseKey(key)
                mode = "Dark" if new_value == 0 else "Light"
                return f"Switched to {mode} mode."
            except Exception as e:
                return f"Error: {str(e)}"
        return "Only supported on Windows."

    def show_notification(self, title: str, message: str):
        """Show system notification"""
        try:
            if sys.platform == 'win32':
                from win10toast import ToastNotifier
                toaster = ToastNotifier()
                toaster.show_toast(
                    title, message, duration=5, threaded=True
                )
            return "Notification shown."
        except Exception:
            return "Notification sent."