import os
import sys
from typing import Optional
from PyQt6.QtWidgets import QSystemTrayIcon, QMenu, QMessageBox, QStyle, QApplication
from PyQt6.QtCore import QObject, pyqtSignal
from PyQt6.QtGui import QIcon, QAction, QPixmap, QPainter, QColor

from config.app_config import AppConfigManager
from config.autostart_manager import AutostartManager
from modules.schedule.schedule_window import ScheduleWindow
from modules.duty.duty_window import DutyWindow
from ui.settings_window import SettingsWindow

TRAY_TOOLTIP = "班级管理系统"
ICON_PATH = "resources/icon.ico"


class TrayManager(QObject):
    """系统托盘管理器类
    
    负责管理应用程序的系统托盘图标、菜单和交互功能。
    """

    quitRequested = pyqtSignal()

    def __init__(
        self,
        appConfig: AppConfigManager,
        scheduleWindow: ScheduleWindow,
        dutyWindow: DutyWindow,
        settingsWindow: SettingsWindow
    ):
        """初始化系统托盘管理器
        
        Args:
            appConfig: 应用程序配置管理器实例
            scheduleWindow: 课程表窗口实例
            dutyWindow: 值日小组窗口实例
            settingsWindow: 设置窗口实例
        """
        super().__init__()
        self.appConfig = appConfig
        self.scheduleWindow = scheduleWindow
        self.dutyWindow = dutyWindow
        self.settingsWindow = settingsWindow
        self.autostartManager = AutostartManager()
        self.trayIcon: Optional[QSystemTrayIcon] = None
        self.trayMenu: Optional[QMenu] = None
        self.showScheduleAction: Optional[QAction] = None
        self.showDutyAction: Optional[QAction] = None
        self.openSettingsAction: Optional[QAction] = None
        self.refreshDataAction: Optional[QAction] = None
        self.autostartAction: Optional[QAction] = None
        self.quitAction: Optional[QAction] = None
        self._scheduleWindowVisibleBeforeSettings = False
        self._dutyWindowVisibleBeforeSettings = False
        self.initTrayIcon()

    def initTrayIcon(self) -> None:
        """初始化系统托盘图标"""
        self.trayIcon = QSystemTrayIcon()
        self._setupTrayIcon()
        self._createTrayMenu()
        self._connectSignals()
        
        if self.trayIcon.icon() and not self.trayIcon.icon().isNull():
            self.trayIcon.show()
            print(f"托盘图标已显示")
        else:
            print(f"警告：托盘图标未设置，无法显示")
        
        self.updateMenuState()

    def _setupTrayIcon(self) -> None:
        """设置托盘图标"""
        icon = self._loadIcon()
        if icon is not None and not icon.isNull():
            self.trayIcon.setIcon(icon)
            print(f"托盘图标已设置")
        else:
            print(f"托盘图标设置失败，图标为空")
        self.trayIcon.setToolTip(TRAY_TOOLTIP)

    def _loadIcon(self) -> Optional[QIcon]:
        """加载应用程序图标
        
        Returns:
            加载的图标对象，如果图标不存在则返回None
        """
        try:
            iconPath = os.path.abspath(ICON_PATH)
            print(f"尝试加载图标: {iconPath}")
            print(f"图标文件存在: {os.path.exists(iconPath)}")
            
            if os.path.exists(iconPath):
                pixmap = QPixmap(iconPath)
                if not pixmap.isNull():
                    icon = QIcon(pixmap)
                    if not icon.isNull():
                        print(f"图标加载成功")
                        return icon
                    else:
                        print(f"图标加载失败，图标为空")
                else:
                    print(f"图标加载失败，pixmap为空")
            
            print(f"创建默认图标作为备选")
            return self._createDefaultIcon()
        except Exception as e:
            print(f"加载图标失败: {e}")
            try:
                return self._createDefaultIcon()
            except:
                return None

    def _createDefaultIcon(self) -> QIcon:
        """创建默认图标
        
        Returns:
            创建的默认图标对象
        """
        try:
            pixmap = QPixmap(64, 64)
            pixmap.fill(QColor("#4A90E2"))
            
            painter = QPainter(pixmap)
            painter.setPen(QColor("#FFFFFF"))
            font = painter.font()
            font.setPointSize(32)
            font.setBold(True)
            painter.setFont(font)
            painter.drawText(pixmap.rect(), "C")
            painter.end()
            
            return QIcon(pixmap)
        except Exception as e:
            print(f"创建默认图标失败: {e}")
            return QIcon()

    def _createTrayMenu(self) -> None:
        """创建托盘菜单"""
        self.trayMenu = QMenu()
        
        self.showScheduleAction = self.trayMenu.addAction("显示课程表")
        self.showScheduleAction.setCheckable(True)
        
        self.showDutyAction = self.trayMenu.addAction("显示值日小组")
        self.showDutyAction.setCheckable(True)
        
        self.trayMenu.addSeparator()
        
        self.openSettingsAction = self.trayMenu.addAction("打开设置")
        
        self.refreshDataAction = self.trayMenu.addAction("刷新数据")
        
        self.trayMenu.addSeparator()
        
        self.autostartAction = self.trayMenu.addAction("开机自启动")
        self.autostartAction.setCheckable(True)
        
        self.trayMenu.addSeparator()
        
        self.quitAction = self.trayMenu.addAction("退出程序")
        
        self.trayIcon.setContextMenu(self.trayMenu)

    def _connectSignals(self) -> None:
        """连接信号和槽"""
        self.showScheduleAction.triggered.connect(self._onShowScheduleToggled)
        self.showDutyAction.triggered.connect(self._onShowDutyToggled)
        self.openSettingsAction.triggered.connect(self._onOpenSettings)
        self.refreshDataAction.triggered.connect(self._onRefreshData)
        self.autostartAction.triggered.connect(self._onAutostartToggled)
        self.quitAction.triggered.connect(self._onQuit)
        self.trayIcon.activated.connect(self._onTrayIconActivated)

    def _onShowScheduleToggled(self, checked: bool) -> None:
        """显示/隐藏课程表窗口
        
        Args:
            checked: 是否显示
        """
        try:
            if checked:
                self.scheduleWindow.show_window()
            else:
                self.scheduleWindow.hide_window()
            self.appConfig.setShowScheduleWindow(checked)
            self.updateMenuState()
        except Exception as e:
            print(f"切换课程表窗口显示状态失败: {e}")

    def _onShowDutyToggled(self, checked: bool) -> None:
        """显示/隐藏值日小组窗口
        
        Args:
            checked: 是否显示
        """
        try:
            if checked:
                self.dutyWindow.show_window()
            else:
                self.dutyWindow.hide_window()
            self.appConfig.setShowDutyWindow(checked)
            self.updateMenuState()
        except Exception as e:
            print(f"切换值日小组窗口显示状态失败: {e}")

    def _onOpenSettings(self) -> None:
        """打开设置窗口"""
        try:
            self._scheduleWindowVisibleBeforeSettings = self.scheduleWindow.isVisible()
            self._dutyWindowVisibleBeforeSettings = self.dutyWindow.isVisible()
            self.settingsWindow.aboutToClose.connect(self._onSettingsClosed)
            self.settingsWindow.show()
            self.settingsWindow.raise_()
            self.settingsWindow.activateWindow()
        except Exception as e:
            print(f"打开设置窗口失败: {e}")

    def _onSettingsClosed(self) -> None:
        """设置窗口关闭事件处理"""
        try:
            self.settingsWindow.aboutToClose.disconnect(self._onSettingsClosed)
            if self._scheduleWindowVisibleBeforeSettings:
                self.scheduleWindow.show_window()
            if self._dutyWindowVisibleBeforeSettings:
                self.dutyWindow.show_window()
        except Exception as e:
            print(f"恢复窗口状态失败: {e}")

    def _onRefreshData(self) -> None:
        """刷新所有数据"""
        try:
            self.scheduleWindow.refresh_courses()
            self.dutyWindow.refresh_group()
            self.showTrayMessage("刷新成功", "数据已刷新")
        except Exception as e:
            print(f"刷新数据失败: {e}")
            self.showTrayMessage("刷新失败", f"刷新数据时出错: {str(e)}")

    def _onAutostartToggled(self, checked: bool) -> None:
        """切换开机自启动状态
        
        Args:
            checked: 是否启用开机自启动
        """
        try:
            if checked:
                success = self.autostartManager.enable_autostart()
            else:
                success = self.autostartManager.disable_autostart()
            
            if success:
                self.appConfig.setAutostart(checked)
                status = "已启用" if checked else "已禁用"
                self.showTrayMessage("设置成功", f"开机自启动{status}")
            else:
                self.autostartAction.setChecked(not checked)
                status = "启用" if checked else "禁用"
                self.showTrayMessage("设置失败", f"开机自启动{status}失败")
        except Exception as e:
            print(f"切换开机自启动状态失败: {e}")
            self.autostartAction.setChecked(not checked)

    def _onQuit(self) -> None:
        """退出程序"""
        try:
            self.quitRequested.emit()
        except Exception as e:
            print(f"退出程序时出错: {e}")

    def _onTrayIconActivated(self, reason: QSystemTrayIcon.ActivationReason) -> None:
        """托盘图标激活事件处理
        
        Args:
            reason: 激活原因
        """
        try:
            if reason == QSystemTrayIcon.ActivationReason.DoubleClick:
                self._toggleAllWindows()
        except Exception as e:
            print(f"处理托盘图标激活事件失败: {e}")

    def _toggleAllWindows(self) -> None:
        """显示/隐藏所有窗口"""
        try:
            anyVisible = self.scheduleWindow.isVisible() or self.dutyWindow.isVisible()
            
            if anyVisible:
                self.scheduleWindow.hide_window()
                self.dutyWindow.hide_window()
            else:
                self.scheduleWindow.show_window()
                self.dutyWindow.show_window()
        except Exception as e:
            print(f"切换窗口显示状态失败: {e}")

    def checkAutostart(self) -> bool:
        """检查开机自启动状态
        
        Returns:
            如果开机自启动已启用返回True，否则返回False
        """
        return self.autostartManager.is_autostart_enabled()

    def enableAutostart(self) -> bool:
        """启用开机自启动
        
        Returns:
            启用成功返回True，失败返回False
        """
        return self.autostartManager.enable_autostart()

    def disableAutostart(self) -> bool:
        """禁用开机自启动
        
        Returns:
            禁用成功返回True，失败返回False
        """
        return self.autostartManager.disable_autostart()

    def _getExecutablePath(self) -> Optional[str]:
        """获取可执行文件路径
        
        Returns:
            可执行文件的完整路径
        """
        return self.autostartManager._get_executable_path()

    def updateMenuState(self) -> None:
        """更新菜单项状态"""
        try:
            if self.showScheduleAction is not None:
                self.showScheduleAction.setChecked(self.appConfig.getShowScheduleWindow())
            
            if self.showDutyAction is not None:
                self.showDutyAction.setChecked(self.appConfig.getShowDutyWindow())
            
            if self.autostartAction is not None:
                autostartEnabled = self.checkAutostart()
                self.autostartAction.setChecked(autostartEnabled)
        except Exception as e:
            print(f"更新菜单状态失败: {e}")

    def showTrayMessage(self, title: str, message: str) -> None:
        """显示托盘通知
        
        Args:
            title: 通知标题
            message: 通知内容
        """
        try:
            if self.trayIcon is not None and self.trayIcon.supportsMessages():
                self.trayIcon.showMessage(title, message, QSystemTrayIcon.MessageIcon.Information, 3000)
        except Exception as e:
            print(f"显示托盘通知失败: {e}")

    def updateTooltip(self, tooltip: str) -> None:
        """更新托盘图标提示文本
        
        Args:
            tooltip: 新的提示文本
        """
        try:
            if self.trayIcon is not None:
                self.trayIcon.setToolTip(tooltip)
        except Exception as e:
            print(f"更新托盘图标提示失败: {e}")

    def hide(self) -> None:
        """隐藏托盘图标"""
        try:
            if self.trayIcon is not None:
                self.trayIcon.hide()
        except Exception as e:
            print(f"隐藏托盘图标失败: {e}")

    def show(self) -> None:
        """显示托盘图标"""
        try:
            if self.trayIcon is not None:
                self.trayIcon.show()
        except Exception as e:
            print(f"显示托盘图标失败: {e}")
