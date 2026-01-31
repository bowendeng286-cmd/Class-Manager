"""主题管理类，负责管理应用程序的颜色主题"""
import json
from typing import Dict, Any
from config.constants import COURSE_COLORS, DEFAULT_COLORS


class ThemeManager:
    """主题管理器，负责管理课程颜色主题"""

    def __init__(self) -> None:
        """初始化主题管理器"""
        self.courseColors = COURSE_COLORS.copy()
        self.defaultColors = DEFAULT_COLORS.copy()

    def get_course_color(self, courseName: str, courseIndex: int = 0) -> str:
        """根据课程名称获取对应颜色

        Args:
            courseName: 课程名称
            courseIndex: 课程索引，用于循环使用默认颜色

        Returns:
            对应的颜色字符串
        """
        for subject, color in self.courseColors.items():
            if subject in courseName:
                return color

        if courseName in self.courseColors:
            return self.courseColors[courseName]

        return self.defaultColors[courseIndex % len(self.defaultColors)]

    def add_course_color(self, courseName: str, color: str) -> None:
        """添加或更新课程颜色

        Args:
            courseName: 课程名称
            color: 颜色字符串
        """
        self.courseColors[courseName] = color

    def remove_course_color(self, courseName: str) -> bool:
        """移除课程颜色定义

        Args:
            courseName: 课程名称

        Returns:
            是否成功移除
        """
        if courseName in self.courseColors:
            del self.courseColors[courseName]
            return True
        return False

    def get_all_course_colors(self) -> Dict[str, str]:
        """获取所有课程颜色定义

        Returns:
            课程颜色字典的副本
        """
        return self.courseColors.copy()

    def set_default_colors(self, colors: list) -> None:
        """设置默认颜色列表

        Args:
            colors: 颜色列表
        """
        self.defaultColors = colors.copy()

    def get_default_colors(self) -> list:
        """获取默认颜色列表

        Returns:
            默认颜色列表的副本
        """
        return self.defaultColors.copy()

    def export_theme(self) -> str:
        """导出当前主题配置为JSON

        Returns:
            JSON格式的主题配置字符串
        """
        themeData = {
            "courseColors": self.courseColors,
            "defaultColors": self.defaultColors
        }
        return json.dumps(themeData, ensure_ascii=False, indent=2)

    def import_theme(self, themeData: Any) -> bool:
        """从JSON导入主题配置

        Args:
            themeData: JSON格式的主题配置字符串或字典

        Returns:
            是否成功导入
        """
        try:
            if isinstance(themeData, str):
                data = json.loads(themeData)
            else:
                data = themeData

            if "courseColors" in data and "defaultColors" in data:
                self.courseColors = data["courseColors"].copy()
                self.defaultColors = data["defaultColors"].copy()
                return True
            return False
        except (json.JSONDecodeError, AttributeError, TypeError):
            return False

    def reset_to_default(self) -> None:
        """重置为默认主题"""
        self.courseColors = COURSE_COLORS.copy()
        self.defaultColors = DEFAULT_COLORS.copy()
