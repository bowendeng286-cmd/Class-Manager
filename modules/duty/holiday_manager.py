import json
import urllib.request
import datetime
from typing import Dict, List, Optional

DEFAULT_HOLIDAY_URL = 'https://unpkg.com/holiday-calendar@1.3.0/data/CN/2026.json'


class HolidayManager:
    """假期管理器类，用于判断工作日和节假日"""

    def __init__(self, holidayFile: str, holidayUrl: str = DEFAULT_HOLIDAY_URL):
        """
        初始化假期管理器

        Args:
            holidayFile: 假期数据文件路径
            holidayUrl: 假期数据下载URL
        """
        self.holidayFile = holidayFile
        self.holidayUrl = holidayUrl
        self.holidayData: Optional[Dict] = None

    def download_holiday_calendar(self) -> bool:
        """
        从网络下载假期数据到本地缓存

        Returns:
            bool: 下载成功返回True，失败返回False
        """
        try:
            print(f"正在下载日期数据到 {self.holidayFile}")
            urllib.request.urlretrieve(self.holidayUrl, self.holidayFile)
            return True
        except Exception as e:
            print(f"下载日期数据失败: {e}")
            return False

    def load_holiday_data(self) -> Dict:
        """
        加载本地假期数据

        Returns:
            dict: 假期数据字典，加载失败返回空字典
        """
        try:
            with open(self.holidayFile, 'r', encoding='utf-8') as f:
                self.holidayData = json.load(f)
                return self.holidayData
        except Exception as e:
            print(f"加载假期数据失败: {e}")
            return {'dates': []}

    def is_workday(self, checkDate: datetime.date) -> bool:
        """
        判断指定日期是否为工作日

        工作日：周一至周五，且不是法定节假日，或者虽是周末但是调休工作日

        Args:
            checkDate: 要检查的日期

        Returns:
            bool: 是工作日返回True，否则返回False
        """
        holidayData = self.load_holiday_data()
        dateStr = checkDate.strftime('%Y-%m-%d')

        for item in holidayData.get('dates', []):
            if item['date'] == dateStr:
                if item['type'] == 'transfer_workday':
                    return True
                elif item['type'] == 'public_holiday':
                    return False

        weekday = checkDate.weekday()
        return weekday < 5

    def get_next_workday(self, startDate: datetime.date) -> datetime.date:
        """
        获取下一个工作日

        Args:
            startDate: 起始日期

        Returns:
            datetime.date: 下一个工作日
        """
        nextDate = startDate + datetime.timedelta(days=1)
        while not self.is_workday(nextDate):
            nextDate += datetime.timedelta(days=1)
        return nextDate

    def get_workdays_between(self, startDate: datetime.date, endDate: datetime.date) -> List[datetime.date]:
        """
        获取两个日期之间的工作日列表（包含起始和结束日期）

        Args:
            startDate: 起始日期
            endDate: 结束日期

        Returns:
            List[datetime.date]: 工作日列表
        """
        workdays: List[datetime.date] = []
        currentDate = startDate

        while currentDate <= endDate:
            if self.is_workday(currentDate):
                workdays.append(currentDate)
            currentDate += datetime.timedelta(days=1)

        return workdays
