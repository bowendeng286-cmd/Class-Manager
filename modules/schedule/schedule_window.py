"""课程表窗口类，用于在屏幕右侧显示当天的课程表"""
from typing import Optional
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QScrollArea, QFrame, QMenu
from PyQt6.QtCore import Qt, QPoint
from PyQt6.QtGui import QAction
from config.app_config import AppConfigManager
from modules.schedule.course_manager import CourseManager
from modules.schedule.course_tile import CourseTile
from modules.schedule.theme_manager import ThemeManager
from config.constants import (
    WINDOW_WIDTH, DEFAULT_WINDOW_HEIGHT, WINDOW_MIN_WIDTH, WINDOW_MIN_HEIGHT,
    WINDOW_MARGIN, COURSE_SPACING, COURSE_WIDGET_MIN_HEIGHT, COURSE_WIDGET_MAX_HEIGHT
)


class ScheduleWindow(QWidget):
    def __init__(self, appConfig: AppConfigManager):
        super().__init__()
        self.appConfig = appConfig
        self.courseManager = CourseManager()
        self.themeManager = ThemeManager()
        self.courseLayout: Optional[QVBoxLayout] = None
        self.contextMenu: Optional[QMenu] = None
        self.refreshAction: Optional[QAction] = None
        self.hideAction: Optional[QAction] = None
        self.settingsAction: Optional[QAction] = None
        self.init_ui()

    def init_ui(self):
        self.setWindowTitle('课程表')
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.Tool)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)

        mainLayout = QVBoxLayout()
        mainLayout.setContentsMargins(WINDOW_MARGIN, WINDOW_MARGIN, WINDOW_MARGIN, WINDOW_MARGIN)
        mainLayout.setSpacing(5)

        scrollArea = QScrollArea()
        scrollArea.setWidgetResizable(True)
        scrollArea.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scrollArea.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        scrollArea.setStyleSheet("QScrollArea { background-color: transparent; }")
        scrollArea.setFrameShape(QFrame.Shape.NoFrame)

        contentWidget = QWidget()
        contentWidget.setStyleSheet("background-color: transparent;")
        self.courseLayout = QVBoxLayout(contentWidget)
        self.courseLayout.setSpacing(COURSE_SPACING)

        self.add_courses()
        contentWidget.adjustSize()
        scrollArea.setWidget(contentWidget)
        mainLayout.addWidget(scrollArea)

        self.setLayout(mainLayout)
        self.resize(WINDOW_WIDTH, DEFAULT_WINDOW_HEIGHT)
        self.setMinimumSize(WINDOW_MIN_WIDTH, WINDOW_MIN_HEIGHT)
        self.position_on_right()
        self.init_context_menu()

    def position_on_right(self):
        screenGeometry = self.screen().geometry()
        windowWidth = self.width()
        screenWidth = screenGeometry.width()
        availableGeometry = self.screen().availableGeometry()
        availableHeight = availableGeometry.height()
        x = screenWidth - windowWidth
        y = 0
        self.setGeometry(x, y, windowWidth, availableHeight)

    def update_course_heights(self):
        if self.courseLayout is None:
            return

        scrollAreaHeight = self.height()
        coursesCount = self.courseLayout.count()

        if coursesCount == 0:
            return

        totalMargin = 10
        totalSpacing = (coursesCount - 1) * COURSE_SPACING
        availableHeight = scrollAreaHeight - totalMargin - totalSpacing - 20
        calculatedHeight = max(COURSE_WIDGET_MIN_HEIGHT, min(availableHeight // coursesCount, COURSE_WIDGET_MAX_HEIGHT))

        for i in range(self.courseLayout.count()):
            item = self.courseLayout.itemAt(i)
            if item and item.widget():
                widget = item.widget()
                if hasattr(widget, 'setHeight'):
                    widget.setHeight(calculatedHeight)
                else:
                    widget.setMinimumHeight(calculatedHeight)
                    widget.setMaximumHeight(calculatedHeight)

    def init_context_menu(self):
        self.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.customContextMenuRequested.connect(self.show_context_menu)

        self.contextMenu = QMenu(self)
        self.refreshAction = self.contextMenu.addAction("刷新课程表")
        self.hideAction = self.contextMenu.addAction("隐藏窗口")
        self.settingsAction = self.contextMenu.addAction("打开设置")

        self.refreshAction.triggered.connect(self.refresh_courses)
        self.hideAction.triggered.connect(self.hide_window)
        self.settingsAction.triggered.connect(self.open_settings)

    def show_context_menu(self, point: QPoint):
        self.contextMenu.exec(self.mapToGlobal(point))

    def add_courses(self):
        if self.courseLayout is None:
            return

        courses = self.courseManager.getTodayCourses()

        for i, courseName in enumerate(courses):
            courseTile = CourseTile(courseName, i)
            self.courseLayout.addWidget(courseTile)

        self.update_course_heights()

    def refresh_courses(self):
        if self.courseLayout is None:
            return

        while self.courseLayout.count():
            item = self.courseLayout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        self.add_courses()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.update_course_heights()

    def show_window(self):
        self.show()
        self.position_on_right()

    def hide_window(self):
        self.hide()

    def toggle_window(self):
        if self.isVisible():
            self.hide_window()
        else:
            self.show_window()

    def open_settings(self):
        pass
