#!/usr/bin/python3
import re

class AtlasUri:
    def __init__(self, uri: str):
        self.raw_uri = uri
        self.page = None          # 完整页面路径，如 "Settings/Bluetooth"
        self.container = None
        self.component = None
        self.action = None
        self.action_param = None
        self.filter = {}
        self._parse(uri)
    
    def _parse(self, uri: str):
        if not uri.startswith('ui://'):
            raise ValueError(f"URI 必须以 'ui://' 开头: {uri}")
        
        remaining = uri[5:]
        
        # 分离动作（最后一个点号之后）
        if '.' in remaining:
            last_dot = remaining.rfind('.')
            path_part = remaining[:last_dot]
            action_part = remaining[last_dot + 1:]
            self._parse_action(action_part)
        else:
            path_part = remaining
        
        # 解析路径，可能包含过滤器
        self._parse_path(path_part)
    
    def _parse_path(self, path_part: str):
        """解析路径，支持:
           - Settings/Bluetooth
           - Settings/Bluetooth/device_list.item(text='Remote_1')
        """
        # 处理过滤器
        if '(' in path_part and ')' in path_part:
            parts = path_part.split('/')
            if parts:
                last_part = parts[-1]
                match = re.match(r'(\w+)\.(\w+)\((\w+)=[\'"]?(.+?)[\'"]?\)', last_part)
                if match:
                    self.component = match.group(1)
                    filter_key = match.group(3)
                    filter_value = match.group(4)
                    self.filter = {filter_key: filter_value}
                    parts[-1] = self.component
            path_part = '/'.join(parts)
        
        # page 是完整路径（如 "Settings/Bluetooth"）
        self.page = path_part
        
        # 按 '/' 分割
        segments = path_part.split('/')
        if len(segments) >= 2:
            self.container = segments[-1]  # 最后一段作为 container
    
    def _parse_action(self, action_part: str):
        if '(' in action_part and ')' in action_part:
            match = re.match(r'(\w+)\((.+?)\)', action_part)
            if match:
                self.action = match.group(1)
                self.action_param = match.group(2)
        else:
            self.action = action_part
    
    def __repr__(self):
        return f"AtlasUri(page={self.page}, action={self.action}, filter={self.filter})"