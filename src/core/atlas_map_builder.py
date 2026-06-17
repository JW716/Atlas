import logging
from typing import Dict, List
from collections import deque

logging.basicConfig(
    level = logging.INFO,
    format = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

class PageEdge:
    '''
    mainly recard the jump relationship between from_page and to_page
    '''
    def __init__(self, from_page: str, to_page: str, tigger_element: Dict, action: str = 'click'):
        self.from_page = from_page
        self.to_page = to_page
        self.tigger = tigger_element
        self.action = action

class PageNode:
    '''
    create example for each page
    '''
    def __init__(self, page_id: str):
        self.id = page_id
        self.edges: list[PageEdge] = []
        self.incoming_edges: list[PageEdge] = []

    def add_edges(self, edge: 'PageEdge'):
        self.edges.append(edge)

    def add_incoming_edge(self, edge: 'PageEdge'):
        self.incoming_edges.append(edge)



class PageMap:
    '''
    1. create pages map which include every page and their node
    2. define the method to find the shortest path from start page to end page
    '''
    def __init__(self):
        self.pages: Dict[str, PageNode] = {}
        self.loggor = logging.getLogger(self.__class__.__name__)

    def get_or_creat_page(self, page_id: str):
        if page_id not in self.pages:
            self.pages[page_id] = PageNode(page_id) # 返回一个页面接节点实例
        return self.pages[page_id]
    
    def add_page(self, from_page, to_page, tigger_element, action):
        from_node = self.get_or_creat_page(from_page)
        to_node = self.get_or_creat_page(to_page)

        edge = PageEdge(from_page, to_page, tigger_element, action)
        from_node.add_edges(edge)
        to_node.add_incoming_edge(edge)

    def find_path(self, start: str, end: str):

        if start == end:
            self.loggor.info('当前页面就是要去的页面')
            return []
        
        queue = deque()
        queue.append((start, []))
        visited: set = set() 
        visited.add(start)

        while queue:
            current, path = queue.popleft()
            current_node = self.pages.get(current)
            for edge in current_node.edges:
                if edge.to_page not in visited:
                    new_path = path + [edge]

                    if edge.to_page == end:
                        self.loggor.info('found')
                        return new_path
                    visited.add(edge.to_page)
                    queue.append((edge.to_page, new_path))
        return None
    
    def get_navigation_steps(self, path: list[PageEdge]):
        '''
        let the description of the path be understandable to the exceutor
        '''
        steps = []
        for i, edge in enumerate(path):
            tigger = edge.tigger
            steps.append({
                'step_index': i, 'action': edge.action if edge.action else 'click', 'element': tigger, 'description': f'在{edge.from_page} 点击{edge.tigger} 到{edge.to_page}'
            })
            steps.append({
                'step_index': i, 'action': 'wait', 'timeout': 2, 'description': f'等待{edge.to_page}页面加载'
            })
        return steps

class MapBuilder:
    def __init__(self, jsx_loader):
        self.loader = jsx_loader
        self.page_map = PageMap()
        self.loggor = logging.getLogger(self.__class__.__name__)

    def build(self):
        parsed_components = self.loader.parse()

        for comp_name, comp_data in parsed_components.items():
            root_element = comp_data.get('element_body')
            if not root_element:
                self.loggor.info(f'{comp_name} 中没有根元素了 ')
                continue
            attributes = root_element.get('attribltes', {})
            page_id = attributes.get('id')
            if not page_id:
                self.loggor.info(f'组件没有id')
                continue
            self.extract_navigation(page_id, root_element)

        return self.page_map
            
    def extract_navigation(self, current_page: str, element: Dict, parent_path: str = ""):
        attributes = element.get('attribltes', {})

        if 'navigateTo' in attributes: 
            target_page = attributes['navigateTo']

            tigger_element = {'id' : attributes.get('id'), 'text' : attributes.get('text')}
            self.page_map.add_page(from_page = current_page, to_page = target_page, tigger_element = tigger_element, action = attributes.get('action'))
        
        if 'navigateBack' in attributes:
            target_page = attributes['navigateBack']
            tigger_element = {'id' : attributes.get('id'), 'text' : attributes.get('text')}
            self.page_map.add_page(from_page = current_page, to_page = target_page, tigger_element = tigger_element, action = attributes.get('action'))

        subbody = element.get('subbody', [])
        for i, subbody_element in enumerate(subbody):
            self.extract_navigation(current_page, subbody_element)