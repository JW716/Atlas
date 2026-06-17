

from typing import Dict, List
import uiautomator2 as u2
from src.core import atlas_page_rules


class PageDetecter:

    def __init__(self, dut):
        self.device = dut
        self.each_page_rules: Dict[str, List[Dict]] = {}
        self.rules = atlas_page_rules.create_default_page_rules()
        for page_id, rule in self.rules.items():
            self.register_page_rule(page_id, rule)

    def register_page_rule(self, page_id: str, rules: List[Dict] ):
        self.each_page_rules[page_id] = rules

    def get_current_page(self):
        page_id = self.detect_by_package_activity()
        if page_id:    
            return page_id

        page_id = self.detect_by_screen_text()
        if page_id:
            return page_id
        
        page_id = self.detect_by_resource_id()
        if page_id:
            return page_id

    def detect_by_package_activity(self):
        
        current_app = self.device.app_current()
        package = current_app.get('package', '')
        activity = current_app.get('activity', '')
        for page_id, rules in self.each_page_rules.items():
            for rule in rules:
                if rule.get('type') != 'package':
                    continue
                expected_package = rule.get('package')
                if expected_package and expected_package not in package:
                    continue
                expected_activity = rule.get('activity')
                if expected_activity and expected_activity not in activity:
                    continue
                return page_id

    def detect_by_screen_text(self):
        
        all_text = []
        text_element = self.device(text=True)
        for element in text_element:
            text = element.info.get('text','')
            if text:
                all_text.append(text)

        for page_id, rules in self.each_page_rules.items():
            for rule in rules:
                if rule.get('type') != 'text':
                    continue

                expected_text = rule.get('text')
                if not expected_text:
                    continue

                if rule.get('contain', False):
                    for screen_text in all_text:
                        if expected_text in screen_text:
                            return page_id
                        
                else:
                    if expected_text in all_text:
                        return page_id
                    
        
    def detect_by_resource_id(self):
                
        all_ids = []
        id_element = self.device(resourceId='.*') #获取所有非空 resource-id 的控件
        for element in id_element:
            id = element.info.get('resourceId','')
            if id:
                all_ids.append(id)

        for page_id, rules in self.each_page_rules.items():
            for rule in rules:
                if rule.get('type') != 'resourceId':
                    continue

                expected_resourceId = rule.get('type')
                if not expected_resourceId:
                    continue

                if expected_resourceId in all_ids:
                        return page_id