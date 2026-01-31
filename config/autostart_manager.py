import os
import sys
import winreg
from typing import Optional

APP_NAME = "ClassManager"
REGISTRY_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"


class AutostartManager:
    def __init__(self):
        pass

    def is_autostart_enabled(self) -> bool:
        try:
            key = winreg.OpenKey(
                winreg.HKEY_CURRENT_USER,
                REGISTRY_KEY,
                0,
                winreg.KEY_READ
            )
            try:
                winreg.QueryValueEx(key, APP_NAME)
                winreg.CloseKey(key)
                return True
            except FileNotFoundError:
                winreg.CloseKey(key)
                return False
        except Exception as e:
            print(f"检查开机自启动状态失败: {e}")
            return False

    def enable_autostart(self) -> bool:
        try:
            exePath = self._get_executable_path()
            if not exePath:
                return False

            key = winreg.OpenKey(
                winreg.HKEY_CURRENT_USER,
                REGISTRY_KEY,
                0,
                winreg.KEY_WRITE
            )
            winreg.SetValueEx(key, APP_NAME, 0, winreg.REG_SZ, exePath)
            winreg.CloseKey(key)
            return True
        except Exception as e:
            print(f"启用开机自启动失败: {e}")
            return False

    def disable_autostart(self) -> bool:
        try:
            key = winreg.OpenKey(
                winreg.HKEY_CURRENT_USER,
                REGISTRY_KEY,
                0,
                winreg.KEY_WRITE
            )
            try:
                winreg.DeleteValue(key, APP_NAME)
                winreg.CloseKey(key)
                return True
            except FileNotFoundError:
                winreg.CloseKey(key)
                return True
        except Exception as e:
            print(f"禁用开机自启动失败: {e}")
            return False

    def _get_executable_path(self) -> Optional[str]:
        try:
            if getattr(sys, 'frozen', False):
                exePath = sys.executable
            else:
                exePath = os.path.abspath(sys.argv[0])

            if os.path.exists(exePath):
                return f'"{exePath}"'
            return None
        except Exception as e:
            print(f"获取可执行文件路径失败: {e}")
            return None
