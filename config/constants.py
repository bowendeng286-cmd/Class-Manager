"""应用程序常量定义"""

from typing import Dict

# 应用程序信息
APP_NAME = "ClassManager"
APP_VERSION = "1.0.0"
APP_DISPLAY_NAME = "班级管理系统"

# 窗口设置
WINDOW_WIDTH = 170
WINDOW_MIN_WIDTH = 150
WINDOW_MIN_HEIGHT = 400
DEFAULT_WINDOW_HEIGHT = 600
WINDOW_MARGIN = 5
COURSE_SPACING = 8
COURSE_WIDGET_MARGIN = 8

# 窗口位置对齐方式
SCHEDULE_WINDOW_ALIGN = "right"
DUTY_WINDOW_ALIGN = "top_center"

# 课程磁贴设置
COURSE_WIDGET_MIN_HEIGHT = 40
COURSE_WIDGET_MAX_HEIGHT = 100
COURSE_WIDGET_MIN_WIDTH = 150

# 字体设置
COURSE_FONT_FAMILY = "微软雅黑"
COURSE_FONT_SIZE = 17
COURSE_FONT_WEIGHT = 75  # QFont.Weight.Bold

# 颜色主题
COURSE_COLORS: Dict[str, str] = {
    "语文": "#E74C3C",  # 红色
    "数学": "#3498DB",  # 蓝色
    "英语": "#2ECC71",  # 绿色
    "物理": "#9B59B6",  # 紫色
    "化学": "#F39C12",  # 橙色
    "历史": "#1ABC9C",  # 青色
    "政治": "#D35400",  # 深橙色
    "地理": "#34495E",  # 深蓝灰色
    "生物": "#16A085",  # 深绿色
    "体育": "#E67E22",  # 胡萝卜色
    "升旗": "#95A5A6",  # 灰色
    "班会": "#2C3E50",  # 深蓝灰
}

DEFAULT_COLORS = [
    "#4A90E2",
    "#7ED321",
    "#F5A623",
    "#BD10E0",
    "#9013FE",
    "#50E3C2",
    "#B8E986",
    "#4A90E2"
]

# 样式设置
COURSE_WIDGET_STYLE = (
    "border-radius: 6px; "
    "padding: 6px;"
)

# 中文星期映射
WEEKDAY_MAPPING = ['周一', '周二', '周三', '周四', '周五', '周六', '周日']
CHINESE_WEEKDAY_MAPPING = ['星期一', '星期二', '星期三', '星期四', '星期五', '星期六', '星期日']

# 文件路径配置
EXCEL_FILE_PATH = "data/课表.xlsx"
CONFIG_FILE_PATH = "data/app_config.json"
HOLIDAY_FILE_PATH = "data/holiday_2026.json"
HOLIDAY_URL = 'https://unpkg.com/holiday-calendar@1.3.0/data/CN/2026.json'
DUTY_CONFIG_FILE = "data/duty_config.ini"

# 值日小组配置
GROUP_COUNT = 7

# 过滤关键词
FILTER_KEYWORDS = {'上午', '下午', '1', '2', '3', '4', '5', '6', '7', '8', '9', '10'}

# 注册表设置
REGISTRY_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"
