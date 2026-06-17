

import os
from urllib.parse import parse_qs
import logging
import re


logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    force=True
)

class JSXLoader: 

    def __init__(self):
        self.logger = logging.getLogger(self.__class__.__name__)

    def parse(self, jsx_dir: str = None):
        
        elements = {}
        re_parsemain_pattern = r'const\s*(\w+)\s*=\s*\(\)\s*=>\s*\((.*?)\);'

        if jsx_dir is None:
            # 自动定位到 src/page 目录（基于 JSXLoader.py 的位置）
            base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            jsx_dir = os.path.join(base_dir, 'src', 'page')
    
        if not os.path.exists(jsx_dir):
            self.logger.warning(f"JSX 目录不存在: {jsx_dir}")
            return elements

        # 递归扫描所有 .jsx 文件
        for root, dirs, files in os.walk(jsx_dir):
            for file in files:
                if file.endswith('.jsx'):
                    file_path = os.path.join(root, file)
                    self.logger.info(f"解析文件: {file_path}")
                    with open(file_path, 'r', encoding='utf-8') as f:
                        jsx_condent = f.read()
                    re_main_matchs = re.finditer(re_parsemain_pattern, jsx_condent, re.DOTALL)
                    for main_match in re_main_matchs:
                        element_name = main_match.group(1)
                        element_body = main_match.group(2)
                        parsed_body = self.parse_ownbody(element_body)
                        elements[element_name] = {'element_name' : element_name, 'type' : 'component', 'element_body' : parsed_body}

        return elements



    def parse_ownbody(self, element_body):
        """解析 JSX 元素体"""
        element_body = element_body.strip()
        
        # 匹配开始标签: <Page id="xxx"> 或 <Page id = 'xxx'>
        # 注意：标签名后面可能有空格，属性之间可能有空格
        re_parsebody_pattern = r'<(\w+)([^>]*)>'
        re_body_matchs = re.match(re_parsebody_pattern, element_body, re.DOTALL)
        
        if not re_body_matchs:
            # 如果不是标签，当作纯文本
            return {'type': 'text', 'content': element_body}
        
        body_name = re_body_matchs.group(1)
        body_attribute = re_body_matchs.group(2)
        
        # 解析属性
        attribltes = self.parse_attribute(body_attribute)
        
        # 检查是否是自闭合标签
        if element_body.rstrip().endswith('/>'):
            return {
                'element_name': body_name,
                'attribltes': attribltes,
                'subbody': []
            }
        
        # 找到对应的结束标签
        remaining_part = element_body[re_body_matchs.end():]
        arg_end = f'</{body_name}>'
        arg_index = remaining_part.find(arg_end)
        
        if arg_index == -1:
            # 没找到结束标签，可能是自闭合但格式不同
            return {
                'element_name': body_name,
                'attribltes': attribltes,
                'subbody': []
            }
        '''
            提取了
                        <Page id="Settings/Bluetooth" identity={{ text: "Bluetooth" }}>

                        </Page>

            第一轮剩余：传入下一个
                            <VerticalScrollingList id="device_list" selector={{ id: "android:id/list" }}>
                                <MenuItemDetailedSettings />
                            </VerticalScrollingList>
            
            此时待return内容
                    {'element_name' : BluetoothSettings,
                    'attribltes' : 空,
                    'element_body' : {'element_name' : Settings/Bluetooth,
                                        'attribltes' : identity={{ text: "Bluetooth" },
                                        'element_body' :【{'element_name' : device_list, 
                                                        'attribltes' : selector={{ id: "android:id/list" }, 
                                                        'subbody' : {element_name' : MenuItemDetailedSettings, 
                                                        'attribltes' : [], 
                                                        'subbody' : []}】
                                                        【{'element_name' : device_list, 
                                                        'attribltes' : selector={{ id: "android:id/list" }, 
                                                        'subbody' : {element_name' : MenuItemDetailedSettings, 
                                                                    'attribltes' : [], 
                                                                    'subbody' : []}    }}
        '''

        '''
            第二轮传入
                            <VerticalScrollingList1 id="device_list" selector={{ id: "android:id/list" }}>
                                <MenuItemDetailedSettings />
                            </VerticalScrollingList>
            提取了

                            <VerticalScrollingList1 id="device_list" selector={{ id: "android:id/list" }}>

                            </VerticalScrollingList>
            传入到下一层
                    <MenuItemDetailedSettings />

            此时待return内容
                    {'element_name' : BluetoothSettings,
                    'attribltes' : 空,
                    'element_body' : {'element_name' : Settings/Bluetooth,
                                        'attribltes' : identity={{ text: "Bluetooth" },
                                        'element_body' : 等待传入subbody}}

            subbody内容
                        【{'element_name' : device_list, 
                        'attribltes' : selector={{ id: "android:id/list" }, 
                        'subbody' : {element_name' : MenuItemDetailedSettings, 
                                    'attribltes' : [], 
                                    'subbody' : []}】
                        【{'element_name' : device_list, 
                        'attribltes' : selector={{ id: "android:id/list" }, 
                        'subbody' : {element_name' : MenuItemDetailedSettings, 
                                    'attribltes' : [], 
                                    'subbody' : []}                                 
                                    】
        '''

        subbody_content = remaining_part[:arg_index]
        remaining_part = remaining_part[arg_index + len(arg_end):]
        
        # 解析子元素
        subbody = self.parse_subbody(subbody_content)
        
        return {
            'element_name': body_name,
            'attribltes': attribltes,
            'subbody': subbody
        }



    def parse_subbody(self, subbody_content):
        """解析子元素列表"""
        subbody_content = subbody_content.strip()
        if not subbody_content:
            return []
        
        remaining_subbody = []
        i = 0
        length = len(subbody_content)
        
        while i < length:
            # 跳过空白
            while i < length and subbody_content[i] in ' \n\t\r':
                i += 1
            
            if i >= length:
                break
            
            # 检查是否是结束标签（不应该出现在这里）
            if subbody_content[i] == '<' and subbody_content[i+1] == '/':
                break
            
            # 找到下一个开始标签
            if subbody_content[i] == '<':
                # 提取完整的标签内容
                tag_start = i
                tag_end = self._find_tag_end(subbody_content, i)
                if tag_end == -1:
                    break
                
                tag_content = subbody_content[tag_start:tag_end]
                
                # 递归解析这个子元素
                parsed = self.parse_ownbody(tag_content)
                if parsed:
                    remaining_subbody.append(parsed)
                
                i = tag_end
            else:
                # 文本节点
                text_end = subbody_content.find('<', i)
                if text_end == -1:
                    text_end = length
                text = subbody_content[i:text_end].strip()
                if text:
                    remaining_subbody.append({'type': 'text', 'content': text})
                i = text_end
        
        return remaining_subbody

    def _find_tag_end(self, content, start):
        """找到标签的结束位置"""
        length = len(content)
        i = start
        in_quote = False
        quote_char = None
        
        while i < length:
            char = content[i]
            
            if char in '"\'' and not in_quote:
                in_quote = True
                quote_char = char
            elif char == quote_char and in_quote:
                in_quote = False
                quote_char = None
            elif char == '>' and not in_quote:
                return i + 1
            
            i += 1
        
        return -1

    def parse_attribute(self, attribute_str: str) -> dict:
        """

        id="Settings/Bluetooth" identity={{ text: "Bluetooth" }}'
        {'id': 'Settings/Bluetooth', 'identity': {'text': 'Bluetooth'}}
        """
        attrs = {}
        if not attribute_str or not attribute_str.strip():
            return attrs
        

        patterns = [
            # id = "value"  (允许空格)
            r'(\w+)\s*=\s*"([^"]*)"',
            # id = 'value'
            r"(\w+)\s*=\s*'([^']*)'",
            # id = {value} 或 id = {{value}}
            r'(\w+)\s*=\s*(\{+[^{}]+\}+)',
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, attribute_str)
            for key, value in matches:
                if value.startswith('{') and value.endswith('}'):
                    inner = value.strip('{}')
                    dict_value = self.parse_jsx_object(inner)
                    attrs[key] = dict_value if dict_value else value
                else:
                    attrs[key] = value.strip()
        
        return attrs

    def parse_jsx_object(self, obj_str: str) -> dict:
        """
         'text: "Bluetooth", contains: true'
        {'text': 'Bluetooth', 'contains': True}
        """
        result = {}
        if not obj_str:
            return result
        
        parts = obj_str.split(',')
        for part in parts:
            if ':' not in part:
                continue
            key, value = part.split(':', 1)
            key = key.strip()
            value = value.strip().strip('"\'')
            

            if value.lower() == 'true':
                value = True
            elif value.lower() == 'false':
                value = False
            
            result[key] = value
        
        return result