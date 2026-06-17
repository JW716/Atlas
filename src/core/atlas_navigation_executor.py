import uiautomator2 as u2
import time
from typing import List, Dict
import logging


class NavigationExecutor:
    def __init__(self, dut, page_detector):
        self.device = dut
        self.page_detector = page_detector
        self.logger = logging.getLogger(self.__class__.__name__)

    def execute(self, steps: List[Dict], target_page: str):

        start_time = time.time()

        for step in steps:
            action = step.get('action')
            step_index = step.get('step_index')

            if action == 'click':
                success = self.execute_click(step)
                if not success:
                    self.logger.info('点击失败')
                    return False

            elif action == 'wait':
                timeout = step.get('timeout', 2)
                time.sleep(timeout)

            elif action in ('dpad_right', 'dpad_left', 'dpad_down', 'dpad_up', 'dpad_center', 'back', 'home'):
                self.execute_keyevent(action)
                
            else:
                self.logger.info('未知操作内容')

            current_page = self.page_detector.get_current_page()
            if current_page == target_page:
                self.logger.info('到达目的界面')
                return True

        return self.page_detector.get_current_page() == target_page

    def execute_click(self, step: Dict):

        element_info = step.get('element', [])
        element_id = element_info.get('id')
        element_text = element_info.get('text', '')

        if element_id:
            element = self.device(resourceId = element_id)
            if element.exists:
                element.click()
                self.logger.info(f'成功点击元素{element_id}')
                return True
            
        if element_text:
            element = self.device(text = element_text)
            if element.exists:
                element.click()
                self.logger.info(f'成功点击元素{element_text}')
                return True

        self.logger.info(f'Did not find element')
        return False

    def execute_keyevent(self, action):
        key_map = {
            'dpad_right' : 'right',
            'dpad_left' : 'left',
            'dpad_down' : 'down',
            'dpad_up' : 'up',
            'dpad_center' : 'enter',
            'back' : 'back',
            'home' : 'home'
        }
        key = key_map.get(action)
        if key:
            self.device.press(key)
            self.logger.info(f'press {key} button')
        
        else:
            self.logger.info(f'undefined{key}')