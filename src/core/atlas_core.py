#!/usr/bin/python3
import uiautomator2 as u2
from typing import Optional

from src.core.atlas_uri import AtlasUri
from src.core.atlas_map_builder import MapBuilder
from src.core.atlas_page_detector import PageDetecter
from src.core.atlas_navigation_executor import NavigationExecutor
from src.core.atlas_finder import ElementFinder
from src.core.JSXLoader import JSXLoader
from src.core.exceptions import *


class AtlasCore(object):
    def __init__(self, dut):
        """
        初始化 Atlas 核心引擎
        
        参数:
            dsn: 设备序列号 (adb devices 看到的)
        """
        # self.dsn = dsn
        self._uiautomator_device = dut
        self._page_detector = None
        self._page_map = None
        self._navigation_executor = None
        self._element_finder = None
        
        # 加载页面定义和构建地图
        self._load_pages()
    
    def _load_pages(self):
        """加载 JSX 页面定义并构建地图"""
        print("📖 加载页面定义...")
        
        # 1. 解析 JSX 文件
        loader = JSXLoader()
        parsed_components = loader.parse()
        
        # 2. 构建页面地图
        builder = MapBuilder(loader)
        self._page_map = builder.build()
        
        # 3. 初始化页面检测器
        self._page_detector = PageDetecter(self._uiautomator_device)
        
        # 4. 初始化导航执行器
        self._navigation_executor = NavigationExecutor(
            self._uiautomator_device, 
            self._page_detector
        )
        
        # 5. 初始化元素查找器
        self._element_finder = ElementFinder(self._uiautomator_device)
        
        print(f"✅ 页面地图构建完成，共 {len(self._page_map.pages)} 个页面")
    
    def _navigate_and_locate(self, uri: str):
        """
        公共逻辑：解析 URI → 导航 → 定位元素
        返回 (uri_info, element) 或 (None, None) 表示失败
        """
        # 解析 URI
        try:
            uri_info = AtlasUri(uri)
        except Exception as e:
            print(f"   ❌ URI 解析失败: {e}")
            return None, None
        
        # 获取当前页面
        current_page = self._page_detector.get_current_page()
        
        # 导航
        if current_page != uri_info.page:
            path = self._page_map.find_path(current_page, uri_info.page)
            if not path:
                print(f"   ❌ 未找到路径: {current_page} -> {uri_info.page}")
                return None, None
            steps = self._page_map.get_navigation_steps(path)
            success = self._navigation_executor.execute(steps, uri_info.page)
            if not success:
                print(f"   ❌ 导航失败")
                return None, None
        
        # 定位元素（如果有 component）
        element = None
        if uri_info.component:
            selector = {}
            if uri_info.filter:
                selector.update(uri_info.filter)
            else:
                selector['resourceId'] = uri_info.component
            element = self._uiautomator_device(**selector)
            if not element.exists:
                print(f"   ❌ 未找到元素: {selector}")
                return uri_info, None
        
        return uri_info, element




    def execute(self, uri: str) -> bool:
        uri_info, element = self._navigate_and_locate(uri)
        if not uri_info:
            return False
        
        # 纯导航，没有 component
        if not element:
            return True if not uri_info.component else False
        
        # 执行动作
        action = uri_info.action
        if action == 'click':
            element.click()
        elif action == 'press':
            element.click()
        elif action == 'long_click':
            element.long_click()
        else:
            print(f"   ❌ 未知动作: {action}")
            return False
        
        return True

    def query(self, uri: str) -> Optional[str]:
        uri_info, element = self._navigate_and_locate(uri)
        if not uri_info or not element:
            return None
        
        # 获取属性
        action = uri_info.action
        if action == 'text':
            return element.info.get('text', '')
        elif action == 'exists':
            return str(element.exists)
        elif action == 'focused':
            return str(element.info.get('focused', False))
        elif action == 'checked':
            return str(element.info.get('checked', False))
        elif action == 'enabled':
            return str(element.info.get('enabled', False))
        else:
            return str(element.info.get(action, ''))

    
    def get_current_page(self) -> Optional[str]:
        """获取当前页面"""
        return self._page_detector.get_current_page()