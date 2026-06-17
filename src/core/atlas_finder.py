from typing import Dict, Optional
import uiautomator2 as u2
import time
import logging
from src.core.element_loactor import ElementInfo


logging.basicConfig(
    level = logging.INFO,
    format = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

class ElementFinder:

    def __init__(self, dut):
        self.device = dut
        self.loggor = logging.getLogger(self.__class__.__name__)

    def execute(self, execution_info: Dict):
        self.element_info = execution_info.get('element')
        self.action = execution_info.get('action', 'click')
        real_element = self.find_element(self.element_info)

        if not real_element:
            self.loggor.info(f'没有找到真实元素{real_element}')

        return self.perform_action(real_element, self.action, execution_info.get('parameters', {}))

    def find_element(self, element_info: ElementInfo, timeout: int = 10) -> Optional:
        selector = self.build_selector(element_info)
        start_time = time.time()
        while time.time() - start_time < timeout:
            actual_element = self.device(**selector)
            if actual_element.exists:
                self.loggor.info(f'找到真实元素{actual_element}')
                return actual_element
        return None    

    def build_selector(self, element_info: ElementInfo):
        selector = {}
        attrs = element_info.attributes or {}

        if attrs.get('resourceId'):
            selector['resourceId'] = attrs['resourceId']
        elif element_info.id:
            selector['resourceId'] = element_info.id

        if attrs.get('text'):
            selector['text'] = attrs['text']
        elif attrs.get('textContains'):
            selector['textContains'] = attrs['textContains']

        if attrs.get('contentDescription'):
            selector['description'] = attrs['contentDescription']
        elif attrs.get('desc'):
            selector['description'] = attrs['desc']

        if attrs.get('classname'):
            selector['classname'] = attrs['classname']
        
        if attrs.get('packageName'):
            selector['packageName'] = attrs['packageName']

        if attrs.get('selector') and isinstance(attrs['selector'], Dict):
            selector.update(attrs['selector']) # updata是字典合并的功能

        return selector










    def perform_action(self, real_element, action: str, para: Dict):
        
        if action == 'click':
            real_element.click()
            self.loggor.info('点击成功')
        if action == 'press':
            real_element.click()
            self.loggor.info('按压成功')
        if action == 'long_click':
            real_element.long_click()
            self.loggor.info('长按成功')