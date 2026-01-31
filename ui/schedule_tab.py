"""课程表设置标签页"""
import os
from typing import Optional
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QFormLayout, 
    QLineEdit, QPushButton, QLabel, QCheckBox, 
    QSlider, QColorDialog, QScrollArea, QFrame,
    QMessageBox
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor

from modules.schedule.course_manager import CourseManager
from modules.schedule.theme_manager import ThemeManager


MIN_WINDOW_WIDTH = 150
MAX_WINDOW_WIDTH = 300
MIN_WINDOW_OPACITY = 50
MAX_WINDOW_OPACITY = 100


class ScheduleSettingsTab(QWidget):
    """课程表设置标签页
    
    提供课程表文件路径选择、课程数据刷新、课程颜色设置和窗口显示设置等功能。
    """
    
    def __init__(self, courseManager: CourseManager, themeManager: ThemeManager, parent=None):
        """初始化课程表设置标签页
        
        Args:
            courseManager: 课程管理器实例
            themeManager: 主题管理器实例
            parent: 父窗口
        """
        super().__init__(parent)
        self.courseManager = courseManager
        self.themeManager = themeManager
        self.filePathEdit: Optional[QLineEdit] = None
        self.showScheduleCheckbox: Optional[QCheckBox] = None
        self.windowWidthSlider: Optional[QSlider] = None
        self.windowOpacitySlider: Optional[QSlider] = None
        self.courseColorContainer: Optional[QWidget] = None
        self.init_ui()
    
    def init_ui(self) -> None:
        """初始化用户界面"""
        mainLayout = QVBoxLayout()
        mainLayout.setSpacing(20)
        mainLayout.setContentsMargins(20, 20, 20, 20)
        
        scrollArea = QScrollArea()
        scrollArea.setWidgetResizable(True)
        scrollArea.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scrollArea.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        scrollArea.setFrameShape(QFrame.Shape.NoFrame)
        
        contentWidget = QWidget()
        contentLayout = QVBoxLayout()
        contentLayout.setSpacing(20)
        
        contentLayout.addWidget(self._create_file_path_section())
        contentLayout.addWidget(self._create_course_actions_section())
        contentLayout.addWidget(self._create_course_colors_section())
        contentLayout.addWidget(self._create_window_settings_section())
        contentLayout.addStretch()
        
        contentWidget.setLayout(contentLayout)
        scrollArea.setWidget(contentWidget)
        mainLayout.addWidget(scrollArea)
        
        self.setLayout(mainLayout)
    
    def _create_file_path_section(self) -> QFrame:
        """创建文件路径选择区域
        
        Returns:
            文件路径选择区域组件
        """
        frame = QFrame()
        frame.setFrameShape(QFrame.Shape.StyledPanel)
        frame.setStyleSheet("QFrame { border: 1px solid #ccc; border-radius: 5px; padding: 10px; }")
        
        layout = QVBoxLayout()
        
        titleLabel = QLabel("课程表文件路径")
        titleLabel.setStyleSheet("font-weight: bold; font-size: 14px;")
        layout.addWidget(titleLabel)
        
        pathLayout = QHBoxLayout()
        self.filePathEdit = QLineEdit()
        self.filePathEdit.setText(self.courseManager.excelFilePath)
        self.filePathEdit.setReadOnly(True)
        
        browseButton = QPushButton("浏览...")
        browseButton.clicked.connect(self._browse_excel_file)
        
        pathLayout.addWidget(self.filePathEdit)
        pathLayout.addWidget(browseButton)
        layout.addLayout(pathLayout)
        
        frame.setLayout(layout)
        return frame
    
    def _create_course_actions_section(self) -> QFrame:
        """创建课程操作区域
        
        Returns:
            课程操作区域组件
        """
        frame = QFrame()
        frame.setFrameShape(QFrame.Shape.StyledPanel)
        frame.setStyleSheet("QFrame { border: 1px solid #ccc; border-radius: 5px; padding: 10px; }")
        
        layout = QVBoxLayout()
        
        titleLabel = QLabel("课程操作")
        titleLabel.setStyleSheet("font-weight: bold; font-size: 14px;")
        layout.addWidget(titleLabel)
        
        buttonLayout = QHBoxLayout()
        
        editButton = QPushButton("编辑课程表")
        editButton.clicked.connect(self._edit_schedule_file)
        
        refreshButton = QPushButton("刷新课程数据")
        refreshButton.clicked.connect(self._refresh_course_data)
        
        buttonLayout.addWidget(editButton)
        buttonLayout.addWidget(refreshButton)
        layout.addLayout(buttonLayout)
        
        frame.setLayout(layout)
        return frame
    
    def _create_course_colors_section(self) -> QFrame:
        """创建课程颜色设置区域
        
        Returns:
            课程颜色设置区域组件
        """
        frame = QFrame()
        frame.setFrameShape(QFrame.Shape.StyledPanel)
        frame.setStyleSheet("QFrame { border: 1px solid #ccc; border-radius: 5px; padding: 10px; }")
        
        layout = QVBoxLayout()
        
        titleLabel = QLabel("课程颜色设置")
        titleLabel.setStyleSheet("font-weight: bold; font-size: 14px;")
        layout.addWidget(titleLabel)
        
        self.courseColorContainer = QWidget()
        self.courseColorLayout = QVBoxLayout()
        self.courseColorContainer.setLayout(self.courseColorLayout)
        
        scrollArea = QScrollArea()
        scrollArea.setWidgetResizable(True)
        scrollArea.setMaximumHeight(300)
        scrollArea.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scrollArea.setFrameShape(QFrame.Shape.NoFrame)
        scrollArea.setWidget(self.courseColorContainer)
        
        layout.addWidget(scrollArea)
        
        addColorButton = QPushButton("添加课程颜色")
        addColorButton.clicked.connect(self._add_course_color)
        layout.addWidget(addColorButton)
        
        frame.setLayout(layout)
        self._refresh_course_colors()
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
        
        self.showScheduleCheckbox = QCheckBox("显示课程表窗口")
        self.showScheduleCheckbox.setChecked(True)
        formLayout.addRow("", self.showScheduleCheckbox)
        
        widthLabel = QLabel("窗口宽度:")
        self.windowWidthSlider = QSlider(Qt.Orientation.Horizontal)
        self.windowWidthSlider.setMinimum(MIN_WINDOW_WIDTH)
        self.windowWidthSlider.setMaximum(MAX_WINDOW_WIDTH)
        self.windowWidthSlider.setValue(170)
        self.windowWidthSlider.setTickPosition(QSlider.TickPosition.TicksBelow)
        self.windowWidthSlider.setTickInterval(10)
        widthValueLabel = QLabel("170")
        self.windowWidthSlider.valueChanged.connect(
            lambda value: widthValueLabel.setText(str(value))
        )
        
        widthLayout = QHBoxLayout()
        widthLayout.addWidget(self.windowWidthSlider)
        widthLayout.addWidget(widthValueLabel)
        formLayout.addRow(widthLabel, widthLayout)
        
        opacityLabel = QLabel("窗口透明度:")
        self.windowOpacitySlider = QSlider(Qt.Orientation.Horizontal)
        self.windowOpacitySlider.setMinimum(MIN_WINDOW_OPACITY)
        self.windowOpacitySlider.setMaximum(MAX_WINDOW_OPACITY)
        self.windowOpacitySlider.setValue(100)
        self.windowOpacitySlider.setTickPosition(QSlider.TickPosition.TicksBelow)
        self.windowOpacitySlider.setTickInterval(5)
        opacityValueLabel = QLabel("100%")
        self.windowOpacitySlider.valueChanged.connect(
            lambda value: opacityValueLabel.setText(f"{value}%")
        )
        
        opacityLayout = QHBoxLayout()
        opacityLayout.addWidget(self.windowOpacitySlider)
        opacityLayout.addWidget(opacityValueLabel)
        formLayout.addRow(opacityLabel, opacityLayout)
        
        layout.addLayout(formLayout)
        frame.setLayout(layout)
        return frame
    
    def _browse_excel_file(self) -> None:
        """浏览并选择Excel文件"""
        from PyQt6.QtWidgets import QFileDialog
        
        filePath, _ = QFileDialog.getOpenFileName(
            self,
            "选择课程表文件",
            "",
            "Excel文件 (*.xlsx *.xls)"
        )
        
        if filePath:
            self.filePathEdit.setText(filePath)
            self.courseManager.excelFilePath = filePath
            self.courseManager.clearCache()
    
    def _edit_schedule_file(self) -> None:
        """打开Excel文件进行编辑"""
        filePath = self.filePathEdit.text()
        
        if not filePath or not os.path.exists(filePath):
            QMessageBox.warning(self, "警告", "课程表文件不存在！")
            return
        
        try:
            os.startfile(filePath)
        except Exception as e:
            QMessageBox.critical(self, "错误", f"无法打开文件：{str(e)}")
    
    def _refresh_course_data(self) -> None:
        """刷新课程数据"""
        try:
            self.courseManager.reloadCourses()
            QMessageBox.information(self, "成功", "课程数据已刷新！")
        except Exception as e:
            QMessageBox.critical(self, "错误", f"刷新失败：{str(e)}")
    
    def _refresh_course_colors(self) -> None:
        """刷新课程颜色列表"""
        if self.courseColorLayout is None:
            return
        
        while self.courseColorLayout.count():
            item = self.courseColorLayout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        
        courseColors = self.themeManager.get_all_course_colors()
        
        for courseName, color in courseColors.items():
            colorRow = self._create_color_row(courseName, color)
            self.courseColorLayout.addWidget(colorRow)
    
    def _create_color_row(self, courseName: str, color: str) -> QWidget:
        """创建课程颜色行
        
        Args:
            courseName: 课程名称
            color: 颜色值
            
        Returns:
            颜色行组件
        """
        row = QWidget()
        rowLayout = QHBoxLayout()
        rowLayout.setContentsMargins(0, 0, 0, 0)
        
        nameLabel = QLabel(courseName)
        
        colorButton = QPushButton()
        colorButton.setFixedSize(50, 30)
        colorButton.setStyleSheet(f"background-color: {color}; border: 1px solid #ccc; border-radius: 3px;")
        colorButton.clicked.connect(lambda: self._change_course_color(courseName, colorButton))
        
        deleteButton = QPushButton("删除")
        deleteButton.setMaximumWidth(60)
        deleteButton.clicked.connect(lambda: self._delete_course_color(courseName))
        
        rowLayout.addWidget(nameLabel)
        rowLayout.addStretch()
        rowLayout.addWidget(colorButton)
        rowLayout.addWidget(deleteButton)
        
        row.setLayout(rowLayout)
        return row
    
    def _change_course_color(self, courseName: str, colorButton: QPushButton) -> None:
        """更改课程颜色
        
        Args:
            courseName: 课程名称
            colorButton: 颜色按钮
        """
        currentColor = self.themeManager.get_course_color(courseName)
        color = QColorDialog.getColor(QColor(currentColor), self, "选择颜色")
        
        if color.isValid():
            colorHex = color.name()
            self.themeManager.add_course_color(courseName, colorHex)
            colorButton.setStyleSheet(f"background-color: {colorHex}; border: 1px solid #ccc; border-radius: 3px;")
    
    def _add_course_color(self) -> None:
        """添加新的课程颜色"""
        from PyQt6.QtWidgets import QInputDialog
        
        courseName, ok = QInputDialog.getText(self, "添加课程颜色", "请输入课程名称:")
        
        if ok and courseName.strip():
            color = QColorDialog.getColor(self, "选择颜色")
            
            if color.isValid():
                colorHex = color.name()
                self.themeManager.add_course_color(courseName.strip(), colorHex)
                self._refresh_course_colors()
    
    def _delete_course_color(self, courseName: str) -> None:
        """删除课程颜色
        
        Args:
            courseName: 课程名称
        """
        reply = QMessageBox.question(
            self,
            "确认删除",
            f"确定要删除课程「{courseName}」的颜色设置吗？",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            self.themeManager.remove_course_color(courseName)
            self._refresh_course_colors()
    
    def save_settings(self) -> dict:
        """保存设置到配置
        
        Returns:
            设置字典
        """
        settings = {
            "scheduleFilePath": self.filePathEdit.text(),
            "showScheduleWindow": self.showScheduleCheckbox.isChecked(),
            "scheduleWindowWidth": self.windowWidthSlider.value(),
            "scheduleWindowOpacity": self.windowOpacitySlider.value(),
            "courseColors": self.themeManager.get_all_course_colors()
        }
        return settings
    
    def load_settings(self, settings: dict) -> None:
        """从配置加载设置
        
        Args:
            settings: 设置字典
        """
        if "scheduleFilePath" in settings:
            self.filePathEdit.setText(settings["scheduleFilePath"])
            self.courseManager.excelFilePath = settings["scheduleFilePath"]
        
        if "showScheduleWindow" in settings:
            self.showScheduleCheckbox.setChecked(settings["showScheduleWindow"])
        
        if "scheduleWindowWidth" in settings:
            width = settings["scheduleWindowWidth"]
            if MIN_WINDOW_WIDTH <= width <= MAX_WINDOW_WIDTH:
                self.windowWidthSlider.setValue(width)
        
        if "scheduleWindowOpacity" in settings:
            opacity = settings["scheduleWindowOpacity"]
            if MIN_WINDOW_OPACITY <= opacity <= MAX_WINDOW_OPACITY:
                self.windowOpacitySlider.setValue(opacity)
        
        if "courseColors" in settings:
            for courseName, color in settings["courseColors"].items():
                self.themeManager.add_course_color(courseName, color)
            self._refresh_course_colors()
