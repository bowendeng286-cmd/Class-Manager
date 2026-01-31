import configparser
import datetime
from typing import Optional

from config.constants import HOLIDAY_FILE_PATH, HOLIDAY_URL

GROUP_COUNT = 7


class GroupCalculator:
    """值日组计算器类，用于管理和计算当前值日组"""

    def __init__(self, config_file: str):
        """
        初始化值日组计算器

        Args:
            config_file: 配置文件路径
        """
        self.config_file = config_file
        self.config: Optional[configparser.ConfigParser] = None

    def read_config(self) -> configparser.ConfigParser:
        """
        读取值日配置文件（INI格式）

        Returns:
            ConfigParser对象，包含配置数据

        Raises:
            Exception: 读取配置文件失败时抛出异常
        """
        try:
            config = configparser.ConfigParser()
            if self.config_file and config.read(self.config_file):
                self.config = config
            else:
                config['Settings'] = {
                    'base_date': datetime.date.today().strftime('%Y-%m-%d'),
                    'base_group': '1'
                }
                self.write_config(datetime.date.today(), 1)
                self.config = config
            return self.config
        except Exception as e:
            raise Exception(f"读取配置文件失败: {e}")

    def write_config(self, base_date: datetime.date, base_group: int) -> bool:
        """
        写入值日配置文件

        Args:
            base_date: 基准日期
            base_group: 基准组号

        Returns:
            bool: 写入成功返回True，失败返回False
        """
        try:
            config = configparser.ConfigParser()
            config['Settings'] = {
                'base_date': base_date.strftime('%Y-%m-%d'),
                'base_group': str(base_group)
            }
            with open(self.config_file, 'w', encoding='utf-8') as f:
                config.write(f)
            self.config = config
            return True
        except Exception as e:
            print(f"写入配置文件失败: {e}")
            return False

    def calculate_current_group(self) -> int:
        """
        计算当前值日组号

        逻辑：
        - 读取配置中的基准日期和基准组号
        - 计算从基准日期到今天的有效工作日天数
        - 根据工作日天数计算当前组号
        - 如果今天不是工作日，不增加组号
        - 如果日期变化且今天是工作日，更新配置文件

        Returns:
            int: 当前值日组号
        """
        try:
            config = self.read_config()
            base_date_str = config['Settings']['base_date']
            base_group = int(config['Settings']['base_group'])
            base_date = datetime.datetime.strptime(base_date_str, '%Y-%m-%d').date()
            today = datetime.date.today()

            if today > base_date:
                from .holiday_manager import HolidayManager
                holiday_manager = HolidayManager(HOLIDAY_FILE_PATH, HOLIDAY_URL)
                
                if holiday_manager.is_workday(today):
                    new_group = ((base_group % GROUP_COUNT) + 1)
                    self.write_config(today, new_group)
                    return new_group
                else:
                    self.write_config(today, base_group)
                    return base_group

            return base_group
        except Exception as e:
            print(f"计算当前组号失败: {e}")
            return 1

    def set_current_group(self, group_number: int) -> bool:
        """
        手动设置当前组号

        Args:
            group_number: 要设置的组号

        Returns:
            bool: 设置成功返回True，失败返回False
        """
        try:
            if group_number < 1 or group_number > GROUP_COUNT:
                print(f"组号必须在1-{GROUP_COUNT}之间")
                return False
            return self.write_config(datetime.date.today(), group_number)
        except Exception as e:
            print(f"设置组号失败: {e}")
            return False

    def get_base_date(self) -> Optional[datetime.date]:
        """
        获取基准日期

        Returns:
            datetime.date: 基准日期，读取失败返回None
        """
        try:
            config = self.read_config()
            base_date_str = config['Settings']['base_date']
            return datetime.datetime.strptime(base_date_str, '%Y-%m-%d').date()
        except Exception as e:
            print(f"获取基准日期失败: {e}")
            return None

    def get_base_group(self) -> Optional[int]:
        """
        获取基准组号

        Returns:
            int: 基准组号，读取失败返回None
        """
        try:
            config = self.read_config()
            return int(config['Settings']['base_group'])
        except Exception as e:
            print(f"获取基准组号失败: {e}")
            return None
