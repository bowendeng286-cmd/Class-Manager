"""统一设置窗口类，提供应用程序的集中配置管理"""
from typing import Optional
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
    QTabWidget, QPushButton, QLabel, QCheckBox, 
    QSlider, QComboBox, QFrame, QMessageBox, QDialog
)
from PyQt6.QtCore import Qt, pyqtSignal

from config.app_config import AppConfigManager
from config.autostart_manager import AutostartManager
from modules.schedule.course_manager import CourseManager
from modules.schedule.theme_manager import ThemeManager
from modules.duty.group_calculator import GroupCalculator
from modules.duty.holiday_manager import HolidayManager
from ui.schedule_tab import ScheduleSettingsTab
from ui.duty_tab import DutySettingsTab

WINDOW_WIDTH = 800
WINDOW_HEIGHT = 600
MIN_WINDOW_OPACITY = 50
MAX_WINDOW_OPACITY = 100
MIN_REFRESH_INTERVAL = 60000
MAX_REFRESH_INTERVAL = 3600000


class SettingsWindow(QMainWindow):
    """统一设置窗口类
    
    提供课程表设置、值日小组设置和通用设置等功能的集中管理界面。
    """
    
    aboutToClose = pyqtSignal()
    
    def __init__(
        self, 
        appConfig: AppConfigManager, 
        courseManager: CourseManager, 
        themeManager: ThemeManager, 
        groupCalculator: GroupCalculator, 
        holidayManager: HolidayManager, 
        parent=None
    ):
        """初始化设置窗口
        
        Args:
            appConfig: 应用程序配置管理器实例
            courseManager: 课程管理器实例
            themeManager: 主题管理器实例
            groupCalculator: 值日组计算器实例
            holidayManager: 假期管理器实例
            parent: 父窗口
        """
        super().__init__(parent)
        self.appConfig = appConfig
        self.courseManager = courseManager
        self.themeManager = themeManager
        self.groupCalculator = groupCalculator
        self.holidayManager = holidayManager
        self.autostartManager = AutostartManager()
        self.tabWidget: Optional[QTabWidget] = None
        self.scheduleTab: Optional[ScheduleSettingsTab] = None
        self.dutyTab: Optional[DutySettingsTab] = None
        self.generalTab: Optional[QWidget] = None
        self.autostartCheckbox: Optional[QCheckBox] = None
        self.windowOpacitySlider: Optional[QSlider] = None
        self.refreshIntervalSlider: Optional[QSlider] = None
        self.themeComboBox: Optional[QComboBox] = None
        self.hasUnsavedChanges = False
        self.init_ui()
    
    def init_ui(self) -> None:
        """初始化用户界面"""
        self.setWindowTitle("班级管理系统 - 设置")
        self.resize(WINDOW_WIDTH, WINDOW_HEIGHT)
        
        centralWidget = QWidget()
        self.setCentralWidget(centralWidget)
        
        mainLayout = QVBoxLayout()
        mainLayout.setContentsMargins(10, 10, 10, 10)
        mainLayout.setSpacing(10)
        
        self.tabWidget = QTabWidget()
        self.tabWidget.currentChanged.connect(self._on_tab_changed)
        
        self.scheduleTab = ScheduleSettingsTab(self.courseManager, self.themeManager)
        self.tabWidget.addTab(self.scheduleTab, "课程表设置")
        
        self.dutyTab = DutySettingsTab(self.groupCalculator, self.holidayManager)
        self.tabWidget.addTab(self.dutyTab, "值日小组设置")
        
        self.generalTab = self._create_general_tab()
        self.tabWidget.addTab(self.generalTab, "通用设置")
        
        mainLayout.addWidget(self.tabWidget)
        
        buttonLayout = self._create_button_layout()
        mainLayout.addLayout(buttonLayout)
        
        centralWidget.setLayout(mainLayout)
        
        self._load_all_settings()
    
    def _create_general_tab(self) -> QWidget:
        """创建通用设置标签页
        
        Returns:
            通用设置标签页组件
        """
        widget = QWidget()
        layout = QVBoxLayout()
        layout.setSpacing(20)
        layout.setContentsMargins(20, 20, 20, 20)
        
        autostartFrame = self._create_autostart_section()
        layout.addWidget(autostartFrame)
        
        opacityFrame = self._create_opacity_section()
        layout.addWidget(opacityFrame)
        
        refreshFrame = self._create_refresh_section()
        layout.addWidget(refreshFrame)
        
        themeFrame = self._create_theme_section()
        layout.addWidget(themeFrame)
        
        layout.addStretch()
        widget.setLayout(layout)
        return widget
    
    def _create_autostart_section(self) -> QFrame:
        """创建开机启动设置区域
        
        Returns:
            开机启动设置区域组件
        """
        frame = QFrame()
        frame.setFrameShape(QFrame.Shape.StyledPanel)
        frame.setStyleSheet("QFrame { border: 1px solid #ccc; border-radius: 5px; padding: 10px; }")
        
        layout = QVBoxLayout()
        
        titleLabel = QLabel("开机启动")
        titleLabel.setStyleSheet("font-weight: bold; font-size: 14px;")
        layout.addWidget(titleLabel)
        
        self.autostartCheckbox = QCheckBox("开机自动启动应用程序")
        self.autostartCheckbox.stateChanged.connect(self._on_setting_changed)
        layout.addWidget(self.autostartCheckbox)
        
        frame.setLayout(layout)
        return frame
    
    def _create_opacity_section(self) -> QFrame:
        """创建窗口透明度设置区域
        
        Returns:
            窗口透明度设置区域组件
        """
        frame = QFrame()
        frame.setFrameShape(QFrame.Shape.StyledPanel)
        frame.setStyleSheet("QFrame { border: 1px solid #ccc; border-radius: 5px; padding: 10px; }")
        
        layout = QVBoxLayout()
        
        titleLabel = QLabel("窗口透明度")
        titleLabel.setStyleSheet("font-weight: bold; font-size: 14px;")
        layout.addWidget(titleLabel)
        
        sliderLayout = QHBoxLayout()
        
        self.windowOpacitySlider = QSlider(Qt.Orientation.Horizontal)
        self.windowOpacitySlider.setMinimum(MIN_WINDOW_OPACITY)
        self.windowOpacitySlider.setMaximum(MAX_WINDOW_OPACITY)
        self.windowOpacitySlider.setValue(int(self.appConfig.getWindowOpacity() * 100))
        self.windowOpacitySlider.setTickPosition(QSlider.TickPosition.TicksBelow)
        self.windowOpacitySlider.setTickInterval(10)
        self.windowOpacitySlider.valueChanged.connect(self._on_setting_changed)
        
        opacityValueLabel = QLabel(f"{int(self.appConfig.getWindowOpacity() * 100)}%")
        self.windowOpacitySlider.valueChanged.connect(
            lambda value: opacityValueLabel.setText(f"{value}%")
        )
        
        sliderLayout.addWidget(self.windowOpacitySlider)
        sliderLayout.addWidget(opacityValueLabel)
        layout.addLayout(sliderLayout)
        
        frame.setLayout(layout)
        return frame
    
    def _create_refresh_section(self) -> QFrame:
        """创建刷新间隔设置区域
        
        Returns:
            刷新间隔设置区域组件
        """
        frame = QFrame()
        frame.setFrameShape(QFrame.Shape.StyledPanel)
        frame.setStyleSheet("QFrame { border: 1px solid #ccc; border-radius: 5px; padding: 10px; }")
        
        layout = QVBoxLayout()
        
        titleLabel = QLabel("刷新间隔")
        titleLabel.setStyleSheet("font-weight: bold; font-size: 14px;")
        layout.addWidget(titleLabel)
        
        sliderLayout = QHBoxLayout()
        
        self.refreshIntervalSlider = QSlider(Qt.Orientation.Horizontal)
        self.refreshIntervalSlider.setMinimum(MIN_REFRESH_INTERVAL)
        self.refreshIntervalSlider.setMaximum(MAX_REFRESH_INTERVAL)
        self.refreshIntervalSlider.setValue(self.appConfig.getRefreshInterval())
        self.refreshIntervalSlider.setTickPosition(QSlider.TickPosition.TicksBelow)
        self.refreshIntervalSlider.setTickInterval(60000)
        self.refreshIntervalSlider.valueChanged.connect(self._on_setting_changed)
        
        refreshValueLabel = QLabel(f"{self.appConfig.getRefreshInterval() // 1000}秒")
        self.refreshIntervalSlider.valueChanged.connect(
            lambda value: refreshValueLabel.setText(f"{value // 1000}秒")
        )
        
        sliderLayout.addWidget(self.refreshIntervalSlider)
        sliderLayout.addWidget(refreshValueLabel)
        layout.addLayout(sliderLayout)
        
        frame.setLayout(layout)
        return frame
    
    def _create_theme_section(self) -> QFrame:
        """创建主题选择设置区域
        
        Returns:
            主题选择设置区域组件
        """
        frame = QFrame()
        frame.setFrameShape(QFrame.Shape.StyledPanel)
        frame.setStyleSheet("QFrame { border: 1px solid #ccc; border-radius: 5px; padding: 10px; }")
        
        layout = QVBoxLayout()
        
        titleLabel = QLabel("主题选择")
        titleLabel.setStyleSheet("font-weight: bold; font-size: 14px;")
        layout.addWidget(titleLabel)
        
        themeLayout = QHBoxLayout()
        
        themeLabel = QLabel("选择主题:")
        self.themeComboBox = QComboBox()
        self.themeComboBox.addItem("浅色主题", "light")
        self.themeComboBox.addItem("深色主题", "dark")
        self.themeComboBox.currentIndexChanged.connect(self._on_setting_changed)
        
        themeLayout.addWidget(themeLabel)
        themeLayout.addWidget(self.themeComboBox)
        themeLayout.addStretch()
        layout.addLayout(themeLayout)
        
        frame.setLayout(layout)
        return frame
    
    def _create_button_layout(self) -> QHBoxLayout:
        """创建底部按钮区域
        
        Returns:
            按钮布局
        """
        buttonLayout = QHBoxLayout()
        buttonLayout.addStretch()
        
        applyButton = QPushButton("应用")
        applyButton.clicked.connect(self._apply_settings)
        buttonLayout.addWidget(applyButton)
        
        okButton = QPushButton("确定")
        okButton.clicked.connect(self._ok_clicked)
        buttonLayout.addWidget(okButton)
        
        cancelButton = QPushButton("取消")
        cancelButton.clicked.connect(self._cancel_clicked)
        buttonLayout.addWidget(cancelButton)
        
        return buttonLayout
    
    def _on_tab_changed(self, index: int) -> None:
        """标签页切换事件处理
        
        Args:
            index: 切换后的标签页索引
        """
        pass
    
    def _on_setting_changed(self) -> None:
        """设置变更事件处理"""
        self.hasUnsavedChanges = True
    
    def _apply_settings(self) -> None:
        """应用设置"""
        scheduleSettings = self.scheduleTab.save_settings()
        dutySettings = self.dutyTab.save_settings()
        
        self.appConfig.setShowScheduleWindow(scheduleSettings.get("showScheduleWindow", True))
        self.appConfig.setWindowOpacity(scheduleSettings.get("scheduleWindowOpacity", 95) / 100)
        self.appConfig.setRefreshInterval(self.refreshIntervalSlider.value())
        
        autostartEnabled = self.autostartCheckbox.isChecked()
        self.appConfig.setAutostart(autostartEnabled)
        if autostartEnabled:
            self.autostartManager.enable_autostart()
        else:
            self.autostartManager.disable_autostart()
        
        self.appConfig.setShowDutyWindow(dutySettings.get("showDutyWindow", True))
        
        scheduleWindowConfig = {
            "width": scheduleSettings.get("scheduleWindowWidth", 170),
            "height": 600,
            "margin": 5
        }
        self.appConfig.setWindowConfig("schedule", scheduleWindowConfig)
        
        dutyWindowConfig = {
            "width": dutySettings.get("dutyWindowWidth", 200),
            "height": dutySettings.get("dutyWindowHeight", 100)
        }
        self.appConfig.setWindowConfig("duty", dutyWindowConfig)

        self.hasUnsavedChanges = False
        QMessageBox.information(
            self,
            "设置已应用",
            "设置已成功应用！",
            QMessageBox.StandardButton.Ok
        )
    
    def _ok_clicked(self) -> None:
        """确定按钮点击事件处理"""
        self._apply_settings()
        self.close()
    
    def _cancel_clicked(self) -> None:
        """取消按钮点击事件处理"""
        if self.hasUnsavedChanges:
            reply = QMessageBox.question(
                self,
                "未保存的更改",
                "您有未保存的更改，确定要放弃吗？",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No
            )
            if reply == QMessageBox.StandardButton.No:
                return
        self.close()
    
    def closeEvent(self, event) -> None:
        """窗口关闭事件处理
        
        Args:
            event: 关闭事件对象
        """
        if self.hasUnsavedChanges:
            reply = QMessageBox.question(
                self,
                "未保存的更改",
                "您有未保存的更改，确定要关闭吗？",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No
            )
            if reply == QMessageBox.StandardButton.No:
                event.ignore()
                return
        self.aboutToClose.emit()
        event.accept()
    
    def show_tab(self, tabIndex: int) -> None:
        """显示指定标签页
        
        Args:
            tabIndex: 要显示的标签页索引
        """
        if 0 <= tabIndex < self.tabWidget.count():
            self.tabWidget.setCurrentIndex(tabIndex)
    
    def _load_all_settings(self) -> None:
        """加载所有设置到界面"""
        self.autostartCheckbox.setChecked(self.appConfig.getAutostart())
        
        opacity = int(self.appConfig.getWindowOpacity() * 100)
        self.windowOpacitySlider.setValue(opacity)
        
        refreshInterval = self.appConfig.getRefreshInterval()
        self.refreshIntervalSlider.setValue(refreshInterval)
        
        scheduleSettings = {
            "scheduleFilePath": self.courseManager.excelFilePath,
            "showScheduleWindow": self.appConfig.getShowScheduleWindow(),
            "scheduleWindowWidth": self.appConfig.getWindowConfig("schedule", {}).get("width", 170),
            "scheduleWindowOpacity": opacity,
            "courseColors": self.themeManager.get_all_course_colors()
        }
        self.scheduleTab.load_settings(scheduleSettings)
        
        dutySettings = {
            "showDutyWindow": self.appConfig.getShowDutyWindow(),
            "dutyWindowWidth": self.appConfig.getWindowConfig("duty", {}).get("width", 200),
            "dutyWindowHeight": self.appConfig.getWindowConfig("duty", {}).get("height", 100)
        }
        self.dutyTab.load_settings(dutySettings)
