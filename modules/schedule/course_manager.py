"""课程管理类，负责从Excel文件加载和处理课程数据"""
from datetime import datetime
from typing import List, Dict, Optional
import pandas as pd
from config.constants import EXCEL_FILE_PATH, WEEKDAY_MAPPING, FILTER_KEYWORDS


class CourseManager:
    """课程管理器类，用于加载、查询和管理课程数据"""
    
    def __init__(self, excelFilePath: Optional[str] = None):
        """
        初始化课程管理器
        
        Args:
            excelFilePath: Excel文件路径，如果未提供则使用默认路径
        """
        self.excelFilePath = excelFilePath if excelFilePath else EXCEL_FILE_PATH
        self.courseDataCache: Optional[pd.DataFrame] = None
    
    def _loadExcelData(self) -> pd.DataFrame:
        """
        从Excel文件加载课程数据
        
        Returns:
            包含课程数据的DataFrame
            
        Raises:
            FileNotFoundError: 当Excel文件不存在时
            pd.errors.EmptyDataError: 当Excel文件为空时
            Exception: 其他读取错误
        """
        if self.courseDataCache is not None:
            return self.courseDataCache
        
        try:
            df = pd.read_excel(self.excelFilePath)
            self.courseDataCache = df
            return df
        except FileNotFoundError as e:
            raise FileNotFoundError(f"课表文件未找到: {self.excelFilePath}。请确保文件存在于正确位置。")
        except pd.errors.EmptyDataError as e:
            raise pd.errors.EmptyDataError(f"课表文件为空: {self.excelFilePath}。请检查文件内容。")
        except Exception as e:
            raise Exception(f"读取课表文件时出错: {str(e)}。请检查文件格式是否正确。")
    
    def _filterCourses(self, courses: List) -> List[str]:
        """
        过滤课程列表，去除空值和过滤关键词
        
        Args:
            courses: 原始课程列表
            
        Returns:
            过滤后的课程列表
        """
        filteredCourses = [
            str(course) for course in courses
            if str(course).strip() != '' and str(course) not in FILTER_KEYWORDS
        ]
        return filteredCourses
    
    def _getWeekdayColumn(self, weekday: int) -> str:
        """
        获取星期对应的列名
        
        Args:
            weekday: 星期几 (0=Monday, 1=Tuesday, ..., 6=Sunday)
            
        Returns:
            星期对应的列名
            
        Raises:
            ValueError: 当weekday不在有效范围内时
        """
        if weekday < 0 or weekday > 6:
            raise ValueError(f"无效的星期参数: {weekday}。请使用0-6之间的整数（0表示周一，6表示周日）。")
        
        return WEEKDAY_MAPPING[weekday]
    
    def getTodayCourses(self) -> List[str]:
        """
        获取今天的课程列表
        
        Returns:
            今天的课程列表，如果出错则返回错误信息列表
        """
        try:
            currentWeekday = datetime.now().weekday()
            return self.getWeekdayCourses(currentWeekday)
        except Exception as e:
            print(f"获取今天课程时出错: {e}")
            return [f"获取课程信息失败: {str(e)}"]
    
    def getWeekdayCourses(self, weekday: int) -> List[str]:
        """
        获取指定星期几的课程列表
        
        Args:
            weekday: 星期几 (0=Monday, 1=Tuesday, ..., 6=Sunday)
            
        Returns:
            指定星期几的课程列表，如果出错则返回错误信息列表
        """
        try:
            df = self._loadExcelData()
            
            if weekday >= 5:
                return ["今天是周末，没有课程"]
            
            dayColumn = self._getWeekdayColumn(weekday)
            
            if dayColumn in df.columns:
                courses = df[dayColumn].dropna().tolist()
                filteredCourses = self._filterCourses(courses)
                
                if not filteredCourses:
                    return ["找不到当天课程信息"]
                
                return filteredCourses
            else:
                return ["找不到当天课程信息"]
        
        except FileNotFoundError as e:
            print(f"课表文件未找到: {self.excelFilePath}")
            return ["课表.xlsx 文件未找到"]
        except pd.errors.EmptyDataError as e:
            print(f"课表文件为空: {self.excelFilePath}")
            return ["课表文件为空"]
        except ValueError as e:
            print(f"参数错误: {e}")
            return [f"参数错误: {str(e)}"]
        except Exception as e:
            print(f"读取课表文件时出错: {e}")
            return [f"读取文件错误: {str(e)}"]
    
    def getCoursesByWeekday(self, weekday: int) -> List[str]:
        """
        根据指定的weekday获取课程列表 (0=Monday, 1=Tuesday, ..., 6=Sunday)
        
        Args:
            weekday: 星期几 (0=Monday, 1=Tuesday, ..., 6=Sunday)
            
        Returns:
            指定星期几的课程列表，如果出错则返回错误信息列表
        """
        return self.getWeekdayCourses(weekday)
    
    def getAllCourses(self) -> Dict[int, List[str]]:
        """
        获取一周的所有课程
        
        Returns:
            字典，键为星期几(0-6)，值为该天的课程列表
        """
        allCourses: Dict[int, List[str]] = {}
        
        for weekday in range(7):
            try:
                courses = self.getWeekdayCourses(weekday)
                allCourses[weekday] = courses
            except Exception as e:
                allCourses[weekday] = [f"获取课程失败: {str(e)}"]
        
        return allCourses
    
    def updateCourseData(self, newData: pd.DataFrame) -> bool:
        """
        更新课程数据并保存到Excel文件
        
        Args:
            newData: 新的课程数据DataFrame
            
        Returns:
            更新成功返回True，失败返回False
        """
        try:
            newData.to_excel(self.excelFilePath, index=False)
            self.courseDataCache = None
            return True
        except FileNotFoundError as e:
            print(f"保存课表文件失败: {self.excelFilePath} - 目录不存在")
            return False
        except PermissionError as e:
            print(f"保存课表文件失败: {self.excelFilePath} - 文件被占用或无写入权限")
            return False
        except Exception as e:
            print(f"保存课表文件时出错: {e}")
            return False
    
    def reloadCourses(self) -> None:
        """
        重新加载课程数据，清除缓存
        
        Raises:
            FileNotFoundError: 当Excel文件不存在时
            Exception: 其他错误
        """
        try:
            self.courseDataCache = None
            self._loadExcelData()
        except FileNotFoundError as e:
            raise FileNotFoundError(f"文件不存在: {self.excelFilePath}。请确保文件存在于正确位置。")
        except Exception as e:
            raise Exception(f"重新加载课程数据时出错: {str(e)}")
    
    def clearCache(self) -> None:
        """清除课程数据缓存"""
        self.courseDataCache = None
