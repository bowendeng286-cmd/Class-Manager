import json
import os
from typing import Dict, Any, Optional

DEFAULT_CONFIG_PATH = "data/app_config.json"
DEFAULT_WINDOW_OPACITY = 0.95
DEFAULT_REFRESH_INTERVAL = 3600000
DEFAULT_SCHEDULE_WIDTH = 170
DEFAULT_SCHEDULE_HEIGHT = 600
DEFAULT_SCHEDULE_MARGIN = 5
DEFAULT_DUTY_WIDTH = 200
DEFAULT_DUTY_HEIGHT = 100


class AppConfigManager:
    def __init__(self):
        self.configPath = DEFAULT_CONFIG_PATH
        self.configData = self._getDefaultConfig()
        self.loadConfig()

    def _getDefaultConfig(self) -> Dict[str, Any]:
        return {
            "autostart": False,
            "show_schedule_window": True,
            "show_duty_window": True,
            "window_opacity": DEFAULT_WINDOW_OPACITY,
            "refresh_interval": DEFAULT_REFRESH_INTERVAL,
            "schedule_window": {
                "width": DEFAULT_SCHEDULE_WIDTH,
                "height": DEFAULT_SCHEDULE_HEIGHT,
                "margin": DEFAULT_SCHEDULE_MARGIN
            },
            "duty_window": {
                "width": DEFAULT_DUTY_WIDTH,
                "height": DEFAULT_DUTY_HEIGHT
            }
        }

    def loadConfig(self) -> bool:
        try:
            if os.path.exists(self.configPath):
                with open(self.configPath, 'r', encoding='utf-8') as f:
                    loadedConfig = json.load(f)
                    self.configData.update(loadedConfig)
                return True
            else:
                self.saveConfig()
                return True
        except Exception as e:
            print(f"加载配置文件失败: {e}")
            return False

    def saveConfig(self) -> bool:
        try:
            os.makedirs(os.path.dirname(self.configPath), exist_ok=True)
            with open(self.configPath, 'w', encoding='utf-8') as f:
                json.dump(self.configData, f, indent=2, ensure_ascii=False)
            return True
        except Exception as e:
            print(f"保存配置文件失败: {e}")
            return False

    def get(self, key: str, default: Any = None) -> Any:
        try:
            return self.configData.get(key, default)
        except Exception:
            return default

    def set(self, key: str, value: Any) -> bool:
        try:
            self.configData[key] = value
            return self.saveConfig()
        except Exception as e:
            print(f"设置配置值失败: {e}")
            return False

    def getAutostart(self) -> bool:
        try:
            return self.configData.get("autostart", False)
        except Exception:
            return False

    def setAutostart(self, enabled: bool) -> bool:
        return self.set("autostart", enabled)

    def getWindowConfig(self, windowType: str, default: Optional[Dict[str, Any]] = None) -> Optional[Dict[str, Any]]:
        try:
            return self.configData.get(f"{windowType}_window", default)
        except Exception:
            return default

    def setWindowConfig(self, windowType: str, config: Dict[str, Any]) -> bool:
        try:
            self.configData[f"{windowType}_window"] = config
            return self.saveConfig()
        except Exception as e:
            print(f"设置窗口配置失败: {e}")
            return False

    def getShowScheduleWindow(self) -> bool:
        try:
            return self.configData.get("show_schedule_window", True)
        except Exception:
            return True

    def setShowScheduleWindow(self, show: bool) -> bool:
        return self.set("show_schedule_window", show)

    def getShowDutyWindow(self) -> bool:
        try:
            return self.configData.get("show_duty_window", True)
        except Exception:
            return True

    def setShowDutyWindow(self, show: bool) -> bool:
        return self.set("show_duty_window", show)

    def getWindowOpacity(self) -> float:
        try:
            return self.configData.get("window_opacity", DEFAULT_WINDOW_OPACITY)
        except Exception:
            return DEFAULT_WINDOW_OPACITY

    def setWindowOpacity(self, opacity: float) -> bool:
        return self.set("window_opacity", opacity)

    def getRefreshInterval(self) -> int:
        try:
            return self.configData.get("refresh_interval", DEFAULT_REFRESH_INTERVAL)
        except Exception:
            return DEFAULT_REFRESH_INTERVAL

    def setRefreshInterval(self, interval: int) -> bool:
        return self.set("refresh_interval", interval)
