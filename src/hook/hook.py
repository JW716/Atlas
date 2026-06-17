# 钩子函数	自动调用时机	你做什么
# pytest_addoption(parser)	pytest 启动时	定义命令行参数
# pytest_configure(config)	pytest 配置阶段	注册标记、插件
# pytest_collection_modifyitems(config, item)	收集完测试用例后	修改/过滤测试用例
# pytest_runtest_setup	每个测试开始前	准备环境
# pytest_runtest_call	执行测试时	记录时间
# pytest_runtest_teardown	每个测试结束后	清理资源
# pytest_runtest_makereport	每个测试完成后	生成报告、失败截图
# pytest_sessionfinish	整个测试会话结束时	汇总结果、发通知
import pytest
import os
import sys
from src.plugin.devices_plugin import DevicesPlugin
from src.plugin.report_plugin import ReportPlugin
from src.plugin.screenshot_plugin import ScreenshotPlugin

def pytest_addoption(parser):
    '''
    添加命令行参数
    '''
    parser.addoption('--testbed-config', action='store')
    parser.addoption('--test-config', action='store')
    parser.addoption('--param-config', action='store')

def pytest_configure(config):
    '''
    注册插件
    '''
    config.pluginmanager.register(ScreenshotPlugin(), 'Screenshot_Plugin') #ScreenshotPlugin() also can be instantiation
    config.pluginmanager.register(ReportPlugin(), 'Report_Plugin')
    config.pluginmanager.register(DevicesPlugin(), 'Devices_Plugin')


def pytest_collection_modifyitems(config, items):
    '''
    动态跳过测试
    '''
    pass

def pytest_sessionfinish(session, exitstatus):
    '''
    测试会话结束时的清理
    可以在这里发送通知，汇总结果等
    '''
    pass