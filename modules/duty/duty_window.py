import os
from PyQt6.QtWidgets import QWidget, QLabel, QVBoxLayout, QInputDialog, QMessageBox, QMenu
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont

from config.app_config import AppConfigManager
from .group_calculator import GroupCalculator
from .holiday_manager import HolidayManager

DUTY_CONFIG_FILE = "data/duty_config.ini"
HOLIDAY_FILE = "data/holiday_2026.json"
HOLIDAY_URL = 'https://unpkg.com/holiday-calendar@1.3.0/data/CN/2026.json'
GROUP_COUNT = 7


class DutyWindow(QWidget):
    def __init__(self, appConfig: AppConfigManager):
        super().__init__()
        self.appConfig = appConfig
        self.groupCalculator = GroupCalculator(DUTY_CONFIG_FILE)
        self.holidayManager = HolidayManager(HOLIDAY_FILE, HOLIDAY_URL)
        
        if not os.path.exists(HOLIDAY_FILE):
            self.holidayManager.download_holiday_calendar()
        
        self.init_ui()
    
    def init_ui(self):
        self.setWindowTitle('值日小组')
        self.setFixedSize(200, 100)
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.Tool | Qt.WindowType.Window)
        
        font = QFont('微软雅黑', 18, QFont.Weight.Bold)
        self.setStyleSheet('background-color: #f0f8ff; color: #333333;')
        
        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        self.todayLabel = QLabel('今天值日')
        self.todayLabel.setFont(font)
        layout.addWidget(self.todayLabel)
        
        currentGroup = self.groupCalculator.calculate_current_group()
        self.groupLabel = QLabel(f'第{currentGroup}组')
        self.groupLabel.setFont(font)
        self.groupLabel.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.groupLabel)
        
        self.setLayout(layout)
        
        self.center_window()
        
        self.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.customContextMenuRequested.connect(self.show_context_menu)
    
    def center_window(self):
        screen = self.screen().geometry()
        window = self.geometry()
        x = (screen.width() - window.width()) // 2
        y = 0
        self.move(x, y)
    
    def show_context_menu(self, position):
        menu = QMenu(self)
        
        adjustAction = menu.addAction('调整值日小组')
        hideAction = menu.addAction('隐藏窗口')
        settingsAction = menu.addAction('打开设置窗口')
        
        action = menu.exec(self.mapToGlobal(position))
        
        if action == adjustAction:
            self.adjust_group()
        elif action == hideAction:
            self.hide_window()
        elif action == settingsAction:
            self.open_settings_window()
    
    def adjust_group(self):
        currentGroup = self.groupCalculator.calculate_current_group()
        newGroup, ok = QInputDialog.getInt(
            self,
            '调整组号',
            '请输入当前值日小组编号 (1-7):',
            value=currentGroup,
            min=1,
            max=GROUP_COUNT
        )
        
        if ok and newGroup:
            self.groupCalculator.set_current_group(newGroup)
            self.groupLabel.setText(f'第{newGroup}组')
            
            QMessageBox.information(
                self,
                '调整成功',
                f'已将值日小组调整为第{newGroup}组',
                QMessageBox.StandardButton.Ok
            )
    
    def closeEvent(self, event):
        event.ignore()
        self.hide_window()
    
    def refresh_group(self):
        currentGroup = self.groupCalculator.calculate_current_group()
        self.groupLabel.setText(f'第{currentGroup}组')
    
    def show_window(self):
        self.show()
    
    def hide_window(self):
        self.hide()
    
    def toggle_window(self):
        if self.isVisible():
            self.hide_window()
        else:
            self.show_window()
    
    def open_settings_window(self):
        from ui.settings_window import SettingsWindow
        settingsWindow = SettingsWindow(self.appConfig)
        settingsWindow.show()
