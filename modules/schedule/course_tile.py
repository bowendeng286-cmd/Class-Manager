"""课程磁贴类，用于显示单个课程信息"""
import logging
from typing import Optional
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
from config.constants import (
    COURSE_COLORS, DEFAULT_COLORS, COURSE_FONT_FAMILY,
    COURSE_FONT_SIZE, COURSE_FONT_WEIGHT, COURSE_WIDGET_STYLE
)


logger = logging.getLogger(__name__)


class CourseTile(QWidget):
    """课程磁贴组件，用于在课程表中显示单个课程信息
    
    该组件继承自QWidget，提供一个带有背景色的矩形区域，
    用于显示课程名称。课程名称会根据课程类型自动匹配颜色，
    如果没有预定义颜色，则使用默认颜色循环。
    
    Attributes:
        courseName: 课程名称字符串
        courseIndex: 课程索引，用于确定默认颜色
        nameLabel: 显示课程名称的QLabel组件
    """
    
    def __init__(self, courseName: str, courseIndex: int = 0) -> None:
        """初始化课程磁贴组件
        
        Args:
            courseName: 课程名称，如果为None则显示"未知课程"
            courseIndex: 课程索引，默认为0，用于确定默认颜色
        """
        super().__init__()
        self.courseName = str(courseName) if courseName is not None else "未知课程"
        self.courseIndex = courseIndex
        self.nameLabel: Optional[QLabel] = None
        self._setup_ui()
        self._set_style()
    
    def _setup_ui(self) -> None:
        """设置UI组件
        
        创建并配置课程磁贴的布局和子组件，包括：
        - 设置垂直布局，包含边距和间距
        - 创建课程名称标签，设置字体样式和对齐方式
        - 启用文本自动换行功能
        
        Raises:
            Exception: 当UI设置过程中发生错误时
        """
        try:
            layout = QVBoxLayout(self)
            layout.setContentsMargins(8, 8, 8, 8)
            layout.setSpacing(2)

            self.nameLabel = QLabel(self.courseName)
            font = QFont(COURSE_FONT_FAMILY, COURSE_FONT_SIZE, COURSE_FONT_WEIGHT)
            font.setBold(True)
            self.nameLabel.setFont(font)
            self.nameLabel.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.nameLabel.setStyleSheet("color: white;")
            self.nameLabel.setWordWrap(True)

            layout.addWidget(self.nameLabel)
        except Exception as e:
            logger.error(f"设置课程磁贴UI时出错: {e}", exc_info=True)
            raise
    
    def _set_style(self) -> None:
        """设置组件样式
        
        根据课程名称获取对应的背景颜色，并应用预定义的组件样式。
        如果获取颜色失败，将使用默认灰色。
        
        Raises:
            Exception: 当样式设置过程中发生错误时
        """
        try:
            bgColor = self._get_course_color()
            self.setStyleSheet(
                f"background-color: {bgColor}; "
                f"{COURSE_WIDGET_STYLE}"
            )
        except Exception as e:
            logger.error(f"设置课程磁贴样式时出错: {e}", exc_info=True)
            raise
    
    def _get_course_color(self) -> str:
        """根据课程名称获取对应的背景颜色
        
        颜色匹配规则：
        1. 检查课程名称是否包含预定义的基本课程名（如"语文"、"数学"等）
        2. 如果不匹配，检查课程名称是否在预定义颜色字典中
        3. 如果仍未匹配，使用默认颜色列表循环分配颜色
        
        Returns:
            str: 十六进制颜色字符串（如"#FF5733"）
            
        Raises:
            Exception: 当获取颜色过程中发生错误时
        """
        try:
            for subject, color in COURSE_COLORS.items():
                if subject in self.courseName:
                    return color

            if self.courseName in COURSE_COLORS:
                return COURSE_COLORS[self.courseName]

            return DEFAULT_COLORS[self.courseIndex % len(DEFAULT_COLORS)]
        except Exception as e:
            logger.error(f"获取课程颜色时出错: {e}", exc_info=True)
            return "#808080"
    
    def setHeight(self, height: int) -> None:
        """设置磁贴的高度
        
        同时设置最小高度和最大高度，确保组件保持固定高度。
        
        Args:
            height: 磁贴的高度值（像素）
            
        Raises:
            Exception: 当设置高度过程中发生错误时
        """
        try:
            self.setMinimumHeight(height)
            self.setMaximumHeight(height)
        except Exception as e:
            logger.error(f"设置课程磁贴高度时出错: {e}", exc_info=True)
            raise
