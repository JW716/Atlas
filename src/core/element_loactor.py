import logging
from typing import Dict
from src.core import JSXLoader
from src.core import atlas_uri

logging.basicConfig(
    level = logging.INFO,
    format = '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    force = True
)

class ElementInfo:
    def __init__(self, element_name: str = None, attributes: str = None, path: str = None, raw_element: str = None):
        self.loggor = logging.getLogger(self.__class__.__name__)
        self.name = element_name
        self.attributes = attributes
        self.path = path or []
        self.raw_element = raw_element
        self.id = self.attributes.get('id')

class Page:
    def __init__(self, page_id: str, component_name: str, root_element: Dict):
        self.id = page_id
        self.component = component_name
        self.root = root_element

        self.find_element_by_id: Dict[str : ElementInfo] = {}
        self.find_element_by_name: Dict[str : list[ElementInfo]] = {}

    def add_element(self, element_info: ElementInfo):
        if element_info.id:
            self.find_element_by_id[element_info.id] = element_info

        if element_info.name:
            if element_info.name not in self.find_element_by_name:
                self.find_element_by_name[element_info.name] = []
            self.find_element_by_name[element_info.name].append(element_info) 

    def get_element_by_id(self, element_id: str):
        return self.find_element_by_id.get(element_id)
    
    def get_element_by_name(self, element_name: str): 
        return self.find_element_by_name.get(element_name, []) 
    
    def __repr__(self):
        return f'Page(id = {self.id}, component = {self.component}, element = {len(self.get_element_by_id)})'

class Loador:
    def __init__(self, jsx_loader): 
        self.loader = jsx_loader
        self.pages: Dict[str, Page] = {}
        self.loggor = logging.getLogger(self.__class__.__name__)

    def load_all_pages(self):
        parsed_components = self.loader.parse()

        for comp_name, comp_data in parsed_components.items():
            page = self.creat_page_from_compnents(comp_name, comp_data)

    def creat_page_from_compnents(self, comp_name: str, comp_data: Dict):
        root_element = comp_data.get('element_body')
        if not root_element:
            self.loggor.info(f'{comp_name} 中没有根元素了 ')
        attributes = root_element.get('attribltes', {})
        page_id = attributes.get('id')
        if not page_id:
            self.loggor.info(f'组件没有id')
            return None

        page = Page(page_id, comp_name, root_element)
        self.index_element(page, root_element, path = [])
        if page:
            self.pages[page_id] = page

        return page

    def index_element(self, page: Page, root_element: Dict, path: list[int]):
        element_name = root_element.get('element_name')
        attributes = root_element.get('attributes', {})

        element_info = ElementInfo(element_name = element_name, attributes = attributes, path = path.copy(), raw_element = root_element)

        page.add_element(element_info)
        subbody = root_element.get('subbody', [])
        for i, child in enumerate(subbody):
            child_path = path + [i]
            self.index_element(page, child, child_path)

    def locate(self, uri_data: Dict):
        page_id = uri_data.get('page')
        container_id = uri_data.get('container')
        component_name = uri_data.get("component")
        filter_params = uri_data.get('filter',{})

        page = self.pages.get(page_id)

        if container_id:
            container_info = page.get_element_by_id(container_id)
        else:
            self.loggor.info(f'container不存在')
            container_info = None


        if component_name:
            if container_info:
                component_info = self.find_component_in_container(component_name, container_info, page)
            else:
                find_in_all_pages_element = page.get_element_by_name(component_name)
                if find_in_all_pages_element:
                    component_info = find_in_all_pages_element[0] # 有可能有多个， 重名问题， 先写自动选第一个， 可能不是想要的哪个，之后改解决办法， 可能通过其他属性确认
        else:
            component_info = None

        if component_info and filter_params:
            component_info = self.apply_filter(component_info, filter_params)

        else:
            component_info = None

        execution_info = {
            "page": page,
            "element": component_info,
            "action": uri_data.get('action', 'click'),
            "original_uri": uri_data
            }

        return execution_info

    def apply_filter(self, element_info: ElementInfo, filter_params: Dict):
        if not filter_params:
            return element_info
        attrs = element_info.attributes or {}

        for key, expected_value in filter_params.items():
            if key == 'text':
                actual_value = attrs.get('text', '')

            elif key == 'id':
                actual_value = element_info.id

            else:
                actual_value = attrs.get(key, '')

            if expected_value not in str(actual_value):
                self.loggor.info('没有匹配条件')
                return None
        
        return element_info








    def find_component_in_container(self, component_name: str, container_info: ElementInfo, page: Page):
        component_all = container_info.raw_element.get('subbody', [])
        for component_one in component_all:
            if isinstance(component_one, Dict):
                component_one_name = component_one.get('element_name')
                if component_one_name == component_name:
                    component_one_attr = component_one.get('attribltes', {})
                    return ElementInfo(element_name = component_one_name, attributes = component_one_attr, raw_element = component_one) 
        return None



