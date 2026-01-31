"""值日小组设置标签页"""
import os
from typing import Optional
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QFormLayout, 
    QPushButton, QLabel, QCheckBox, QSlider, QSpinBox,
    QDateEdit, QFrame, QMessageBox, QInputDialog
)
from PyQt6.QtCore import Qt, QDate
from PyQt6.QtGui import QFont

from modules.duty.group_calculator import GroupCalculator
from modules.duty.holiday_manager import HolidayManager

MIN_WINDOW_WIDTH = 150
MAX_WINDOW_WIDTH = 300
MIN_WINDOW_HEIGHT = 80
MAX_WINDOW_HEIGHT = 150
MIN_GROUP_NUMBER = 1
MAX_GROUP_NUMBER = 7
MIN_GROUP_COUNT = 1
MAX_GROUP_COUNT = 9


class DutySettingsTab(QWidget):
    """值日小组设置标签页
    
    提供值日组调整、基准日期设置、假期数据管理和窗口显示设置等功能。
    """
    
    def __init__(self, groupCalculator: GroupCalculator, holidayManager: HolidayManager, parent=None):
        """初始化值日小组设置标签页
        
        Args:
            groupCalculator: 值日组计算器实例
            holidayManager: 假期管理器实例
            parent: 父窗口
        """
        super().__init__(parent)
        self.groupCalculator = groupCalculator
        self.holidayManager = holidayManager
        self.currentGroupLabel: Optional[QLabel] = None
        self.baseDateEdit: Optional[QDateEdit] = None
        self.baseGroupSpinBox: Optional[QSpinBox] = None
        self.groupCountSpinBox: Optional[QSpinBox] = None
        self.holidayFilePathLabel: Optional[QLabel] = None
        self.lastUpdateTimeLabel: Optional[QLabel] = None
        self.showDutyCheckbox: Optional[QCheckBox] = None
        self.windowWidthSlider: Optional[QSlider] = None
        self.windowHeightSlider: Optional[QSlider] = None
        self.init_ui()
    
    def init_ui(self) -> None:
        """初始化用户界面"""
        mainLayout = QVBoxLayout()
        mainLayout.setSpacing(20)
        mainLayout.setContentsMargins(20, 20, 20, 20)
        
        mainLayout.addWidget(self._create_current_group_section())
        mainLayout.addWidget(self._create_base_settings_section())
        mainLayout.addWidget(self._create_holiday_section())
        mainLayout.addWidget(self._create_window_settings_section())
        mainLayout.addStretch()
        
        self.setLayout(mainLayout)
        self._refresh_current_group_display()
    
    def _create_current_group_section(self) -> QFrame:
        """创建当前值日组显示区域
        
        Returns:
            当前值日组显示区域组件
        """
        frame = QFrame()
        frame.setFrameShape(QFrame.Shape.StyledPanel)
        frame.setStyleSheet("QFrame { border: 1px solid #ccc; border-radius: 5px; padding: 10px; }")
        
        layout = QVBoxLayout()
        
        titleLabel = QLabel("当前值日组")
        titleLabel.setStyleSheet("font-weight: bold; font-size: 14px;")
        layout.addWidget(titleLabel)
        
        font = QFont('微软雅黑', 24, QFont.Weight.Bold)
        self.currentGroupLabel = QLabel("第1组")
        self.currentGroupLabel.setFont(font)
        self.currentGroupLabel.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.currentGroupLabel.setStyleSheet("color: #0078d4;")
        layout.addWidget(self.currentGroupLabel)
        
        adjustButton = QPushButton("调整值日组")
        adjustButton.clicked.connect(self._adjust_group)
        layout.addWidget(adjustButton)
        
        frame.setLayout(layout)
        return frame
    
    def _create_base_settings_section(self) -> QFrame:
        """创建基准设置区域
        
        Returns:
            基准设置区域组件
        """
        frame = QFrame()
        frame.setFrameShape(QFrame.Shape.StyledPanel)
        frame.setStyleSheet("QFrame { border: 1px solid #ccc; border-radius: 5px; padding: 10px; }")
        
        layout = QVBoxLayout()
        
        titleLabel = QLabel("基准设置")
        titleLabel.setStyleSheet("font-weight: bold; font-size: 14px;")
        layout.addWidget(titleLabel)
        
        formLayout = QFormLayout()
        
        baseDateLabel = QLabel("基准日期:")
        self.baseDateEdit = QDateEdit()
        self.baseDateEdit.setCalendarPopup(True)
        self.baseDateEdit.setDate(QDate.currentDate())
        self.baseDateEdit.dateChanged.connect(self._on_base_date_changed)
        formLayout.addRow(baseDateLabel, self.baseDateEdit)
        
        baseGroupLabel = QLabel("基准组号:")
        self.baseGroupSpinBox = QSpinBox()
        self.baseGroupSpinBox.setMinimum(MIN_GROUP_NUMBER)
        self.baseGroupSpinBox.setMaximum(MAX_GROUP_NUMBER)
        self.baseGroupSpinBox.setValue(1)
        self.baseGroupSpinBox.valueChanged.connect(self._on_base_group_changed)
        formLayout.addRow(baseGroupLabel, self.baseGroupSpinBox)
        
        groupCountLabel = QLabel("值日组数量:")
        self.groupCountSpinBox = QSpinBox()
        self.groupCountSpinBox.setMinimum(MIN_GROUP_COUNT)
        self.groupCountSpinBox.setMaximum(MAX_GROUP_COUNT)
        self.groupCountSpinBox.setValue(MAX_GROUP_NUMBER)
        self.groupCountSpinBox.valueChanged.connect(self._on_group_count_changed)
        formLayout.addRow(groupCountLabel, self.groupCountSpinBox)
        
        layout.addLayout(formLayout)
        frame.setLayout(layout)
        return frame
    
    def _create_holiday_section(self) -> QFrame:
        """创建假期数据管理区域
        
        Returns:
            假期数据管理区域组件
        """
        frame = QFrame()
        frame.setFrameShape(QFrame.Shape.StyledPanel)
        frame.setStyleSheet("QFrame { border: 1px solid #ccc; border-radius: 5px; padding: 10px; }")
        
        layout = QVBoxLayout()
        
        titleLabel = QLabel("假期数据管理")
        titleLabel.setStyleSheet("font-weight: bold; font-size: 14px;")
        layout.addWidget(titleLabel)
        
        formLayout = QFormLayout()
        
        filePathLabel = QLabel("假期数据文件:")
        self.holidayFilePathLabel = QLabel(self.holidayManager.holidayFile)
        self.holidayFilePathLabel.setStyleSheet("color: #666;")
        formLayout.addRow(filePathLabel, self.holidayFilePathLabel)
        
        lastUpdateLabel = QLabel("上次更新时间:")
        self.lastUpdateTimeLabel = QLabel(self._get_last_update_time())
        self.lastUpdateTimeLabel.setStyleSheet("color: #666;")
        formLayout.addRow(lastUpdateLabel, self.lastUpdateTimeLabel)
        
        layout.addLayout(formLayout)
        
        downloadButton = QPushButton("下载最新假期数据")
        downloadButton.clicked.connect(self._download_holiday_data)
        layout.addWidget(downloadButton)
        
        frame.setLayout(layout)
        return frame
    
    def _create_window_settings_section(self) -> QFrame:
        """创建窗口显示设置区域
        
        Returns:
            窗口显示设置区域组件
        """
        frame = QFrame()
        frame.setFrameShape(QFrame.Shape.StyledPanel)
        frame.setStyleSheet("QFrame { border: 1px solid #ccc; border-radius: 5px; padding: 10px; }")
        
        layout = QVBoxLayout()
        
        titleLabel = QLabel("窗口显示设置")
        titleLabel.setStyleSheet("font-weight: bold; font-size: 14px;")
        layout.addWidget(titleLabel)
        
        formLayout = QFormLayout()
        
        self.showDutyCheckbox = QCheckBox("显示值日窗口")
        self.showDutyCheckbox.setChecked(True)
        formLayout.addRow("", self.showDutyCheckbox)
        
        widthLabel = QLabel("窗口宽度:")
        self.windowWidthSlider = QSlider(Qt.Orientation.Horizontal)
        self.windowWidthSlider.setMinimum(MIN_WINDOW_WIDTH)
        self.windowWidthSlider.setMaximum(MAX_WINDOW_WIDTH)
        self.windowWidthSlider.setValue(200)
        self.windowWidthSlider.setTickPosition(QSlider.TickPosition.TicksBelow)
        self.windowWidthSlider.setTickInterval(10)
        widthValueLabel = QLabel("200")
        self.windowWidthSlider.valueChanged.connect(
            lambda value: widthValueLabel.setText(str(value))
        )
        
        widthLayout = QHBoxLayout()
        widthLayout.addWidget(self.windowWidthSlider)
        widthLayout.addWidget(widthValueLabel)
        formLayout.addRow(widthLabel, widthLayout)
        
        heightLabel = QLabel("窗口高度:")
        self.windowHeightSlider = QSlider(Qt.Orientation.Horizontal)
        self.windowHeightSlider.setMinimum(MIN_WINDOW_HEIGHT)
        self.windowHeightSlider.setMaximum(MAX_WINDOW_HEIGHT)
        self.windowHeightSlider.setValue(100)
        self.windowHeightSlider.setTickPosition(QSlider.TickPosition.TicksBelow)
        self.windowHeightSlider.setTickInterval(10)
        heightValueLabel = QLabel("100")
        self.windowHeightSlider.valueChanged.connect(
            lambda value: heightValueLabel.setText(str(value))
        )
        
        heightLayout = QHBoxLayout()
        heightLayout.addWidget(self.windowHeightSlider)
        heightLayout.addWidget(heightValueLabel)
        formLayout.addRow(heightLabel, heightLayout)
        
        layout.addLayout(formLayout)
        frame.setLayout(layout)
        return frame
    
    def _refresh_current_group_display(self) -> None:
        """刷新当前值日组显示"""
        currentGroup = self.groupCalculator.calculate_current_group()
        self.currentGroupLabel.setText(f"第{currentGroup}组")
    
    def _adjust_group(self) -> None:
        """调整值日组"""
        currentGroup = self.groupCalculator.calculate_current_group()
        newGroup, ok = QInputDialog.getInt(
            self,
            '调整值日组',
            '请输入当前值日小组编号 (1-7):',
            value=currentGroup,
            min=MIN_GROUP_NUMBER,
            max=MAX_GROUP_NUMBER
        )
        
        if ok and newGroup:
            success = self.groupCalculator.set_current_group(newGroup)
            if success:
                self._refresh_current_group_display()
                QMessageBox.information(
                    self,
                    '调整成功',
                    f'已将值日小组调整为第{newGroup}组',
                    QMessageBox.StandardButton.Ok
                )
            else:
                QMessageBox.warning(
                    self,
                    '调整失败',
                    '调整值日组失败，请重试',
                    QMessageBox.StandardButton.Ok
                )
    
    def _on_base_date_changed(self, date: QDate) -> None:
        """基准日期改变事件处理
        
        Args:
            date: 新的基准日期
        """
        baseDate = date.toPyDate()
        baseGroup = self.baseGroupSpinBox.value()
        success = self.groupCalculator.write_config(baseDate, baseGroup)
        if success:
            self._refresh_current_group_display()
    
    def _on_base_group_changed(self, value: int) -> None:
        """基准组号改变事件处理
        
        Args:
            value: 新的基准组号
        """
        baseDate = self.baseDateEdit.date().toPyDate()
        success = self.groupCalculator.write_config(baseDate, value)
        if success:
            self._refresh_current_group_display()
    
    def _on_group_count_changed(self, value: int) -> None:
        """值日组数量改变事件处理
        
        Args:
            value: 新的值日组数量
        """
        pass
    
    def _download_holiday_data(self) -> None:
        """下载假期数据"""
        reply = QMessageBox.question(
            self,
            "确认下载",
            "确定要下载最新的假期数据吗？",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            try:
                success = self.holidayManager.download_holiday_calendar()
                if success:
                    self.lastUpdateTimeLabel.setText(self._get_last_update_time())
                    QMessageBox.information(
                        self,
                        "下载成功",
                        "假期数据下载成功！",
                        QMessageBox.StandardButton.Ok
                    )
                else:
                    QMessageBox.warning(
                        self,
                        "下载失败",
                        "假期数据下载失败，请检查网络连接",
                        QMessageBox.StandardButton.Ok
                    )
            except Exception as e:
                QMessageBox.critical(
                    self,
                    "下载错误",
                    f"下载假期数据时发生错误：{str(e)}",
                    QMessageBox.StandardButton.Ok
                )
    
    def _get_last_update_time(self) -> str:
        """获取假期数据文件最后更新时间
        
        Returns:
            最后更新时间字符串
        """
        try:
            if os.path.exists(self.holidayManager.holidayFile):
                import datetime
                timestamp = os.path.getmtime(self.holidayManager.holidayFile)
                updateTime = datetime.datetime.fromtimestamp(timestamp)
                return updateTime.strftime('%Y-%m-%d %H:%M:%S')
            else:
                return "未下载"
        except Exception:
            return "未知"
    
    def save_settings(self) -> dict:
        """保存设置到配置
        
        Returns:
            设置字典
        """
        settings = {
            "showDutyWindow": self.showDutyCheckbox.isChecked(),
            "dutyWindowWidth": self.windowWidthSlider.value(),
            "dutyWindowHeight": self.windowHeightSlider.value(),
            "groupCount": self.groupCountSpinBox.value()
        }
        return settings
    
    def load_settings(self, settings: dict) -> None:
        """从配置加载设置
        
        Args:
            settings: 设置字典
        """
        if "showDutyWindow" in settings:
            self.showDutyCheckbox.setChecked(settings["showDutyWindow"])
        
        if "dutyWindowWidth" in settings:
            width = settings["dutyWindowWidth"]
            if MIN_WINDOW_WIDTH <= width <= MAX_WINDOW_WIDTH:
                self.windowWidthSlider.setValue(width)
        
        if "dutyWindowHeight" in settings:
            height = settings["dutyWindowHeight"]
            if MIN_WINDOW_HEIGHT <= height <= MAX_WINDOW_HEIGHT:
                self.windowHeightSlider.setValue(height)
        
        if "groupCount" in settings:
            groupCount = settings["groupCount"]
            if MIN_GROUP_COUNT <= groupCount <= MAX_GROUP_COUNT:
                self.groupCountSpinBox.setValue(groupCount)
        
        baseDate = self.groupCalculator.get_base_date()
        if baseDate:
            self.baseDateEdit.setDate(QDate(baseDate))
        
        baseGroup = self.groupCalculator.get_base_group()
        if baseGroup:
            self.baseGroupSpinBox.setValue(baseGroup)
