import sys
import os
import json
from PyQt6.QtWidgets import QApplication, QMessageBox

from config.app_config import AppConfigManager
from config.constants import (
    APP_NAME,
    APP_VERSION,
    APP_DISPLAY_NAME,
    EXCEL_FILE_PATH,
    CONFIG_FILE_PATH,
    HOLIDAY_FILE_PATH,
    HOLIDAY_URL,
    DUTY_CONFIG_FILE
)
from modules.schedule.course_manager import CourseManager
from modules.schedule.theme_manager import ThemeManager
from modules.schedule.schedule_window import ScheduleWindow
from modules.duty.group_calculator import GroupCalculator
from modules.duty.holiday_manager import HolidayManager
from modules.duty.duty_window import DutyWindow
from ui.settings_window import SettingsWindow
from tray.tray_manager import TrayManager


DEFAULT_APP_CONFIG = {
    "autostart": False,
    "show_schedule_window": True,
    "show_duty_window": True,
    "window_opacity": 0.95,
    "refresh_interval": 3600000,
    "schedule_window": {
        "width": 170,
        "height": 600,
        "margin": 5
    },
    "duty_window": {
        "width": 200,
        "height": 100
    }
}

DEFAULT_DUTY_CONFIG = """[GroupInfo]
group_count=7

[GroupMembers]
group1=
group2=
group3=
group4=
group5=
group6=
group7=
"""


def getApplicationPath():
    """获取应用程序的实际目录路径
    
    该函数用于获取应用程序运行的目录路径，支持开发环境和PyInstaller打包环境。
    在开发环境中，返回脚本所在目录；在打包环境中，返回可执行文件所在目录。
    
    Returns:
        str: 应用程序的实际目录路径
    """
    if getattr(sys, 'frozen', False):
        applicationPath = os.path.dirname(sys.executable)
    else:
        applicationPath = os.path.dirname(os.path.abspath(__file__))
    
    os.chdir(applicationPath)
    return applicationPath


def checkDataFiles():
    """检查所有必要的数据文件是否存在
    
    检查应用程序运行所需的数据文件，如果文件不存在则创建默认版本。
    包括配置文件、假期数据文件和值日配置文件。
    
    Returns:
        bool: 所有文件检查是否成功，True表示成功，False表示失败
    """
    try:
        dataDir = "data"
        if not os.path.exists(dataDir):
            os.makedirs(dataDir)
        
        if not os.path.exists(CONFIG_FILE_PATH):
            with open(CONFIG_FILE_PATH, 'w', encoding='utf-8') as f:
                json.dump(DEFAULT_APP_CONFIG, f, indent=2, ensure_ascii=False)
        
        if not os.path.exists(DUTY_CONFIG_FILE):
            with open(DUTY_CONFIG_FILE, 'w', encoding='utf-8') as f:
                f.write(DEFAULT_DUTY_CONFIG)
        
        if not os.path.exists(HOLIDAY_FILE_PATH):
            holidayManager = HolidayManager(HOLIDAY_FILE_PATH, HOLIDAY_URL)
            holidayManager.download_holiday_calendar()
        
        return True
    except Exception as e:
        print(f"检查数据文件失败: {e}")
        return False


def main():
    """程序主函数
    
    负责应用程序的初始化和启动流程：
    1. 切换到程序所在目录
    2. 检查并创建必要的数据文件
    3. 创建Qt应用程序实例
    4. 初始化各个管理器和窗口
    5. 根据配置显示窗口
    6. 启动事件循环
    
    Returns:
        int: 应用程序退出码，0表示正常退出，1表示异常退出
    """
    try:
        applicationPath = getApplicationPath()
        print(f"应用程序路径: {applicationPath}")
        
        if not checkDataFiles():
            QMessageBox.critical(None, "错误", "初始化数据文件失败！")
            return 1
        
        app = QApplication(sys.argv)
        app.setQuitOnLastWindowClosed(False)
        app.setApplicationName(APP_NAME)
        app.setApplicationVersion(APP_VERSION)
        app.setApplicationDisplayName(APP_DISPLAY_NAME)
        
        appConfig = AppConfigManager()
        courseManager = CourseManager()
        themeManager = ThemeManager()
        groupCalculator = GroupCalculator(DUTY_CONFIG_FILE)
        holidayManager = HolidayManager(HOLIDAY_FILE_PATH, HOLIDAY_URL)
        
        scheduleWindow = ScheduleWindow(appConfig)
        dutyWindow = DutyWindow(appConfig)
        settingsWindow = SettingsWindow(
            appConfig,
            courseManager,
            themeManager,
            groupCalculator,
            holidayManager
        )
        
        trayManager = TrayManager(
            appConfig,
            scheduleWindow,
            dutyWindow,
            settingsWindow
        )
        
        trayManager.quitRequested.connect(app.quit)
        
        if appConfig.getShowScheduleWindow():
            scheduleWindow.show()
        
        if appConfig.getShowDutyWindow():
            dutyWindow.show()
        
        trayManager.show()
        
        exitCode = app.exec()
        return exitCode
        
    except Exception as e:
        error_message = f"程序启动失败:\n{str(e)}"
        print(error_message)
        
        try:
            if 'app' in locals():
                QMessageBox.critical(None, "启动错误", error_message)
            else:
                print(error_message)
        except Exception:
            print(error_message)
        
        return 1


if __name__ == '__main__':
    exitCode = main()
    sys.exit(exitCode)
