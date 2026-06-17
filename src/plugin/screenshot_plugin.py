import pytest
import os
import time

class ScreenshotPlugin:
    '''
    JW 笔记
    1. pytest 先调用你的钩子函数（它返回一个生成器对象）。

    2. pytest 通过 next(gen) 启动生成器，让它运行到第一个 yield 语句处（即 outcome = yield 这行）。

    3. 生成器在 yield 处暂停，等待外部发送值。

    4. pytest 继续执行被包装的原始钩子（例如内置的 pytest_runtest_makereport），获得一个结果对象（比如测试报告）。

    5. pytest 调用 .send(结果对象)，将这个结果对象发送给生成器，赋值给 outcome。

    6. 你的代码拿到 outcome，继续执行后续逻辑（report = outcome.get_result() 等）。
    
    7. 函数执行完毕，生成器结束。


    在你的例子中，原始钩子 pytest_runtest_makereport 的正常返回值是一个 TestReport 对象。

    所以 report = outcome.get_result() 拿到的就是这个 TestReport 实例。

    TestReport 对象包含该测试阶段的详细信息，常用属性有：

    nodeid：测试节点的 ID（如 test_file.py::test_func）

    when：当前阶段 ('setup', 'call', 'teardown')

    outcome：结果字符串 ('passed', 'failed', 'skipped')

    passed / failed / skipped：布尔值，直接判断结果

    longrepr：失败时的详细错误信息

    duration：该阶段耗时（
    '''
    
    @pytest.hookimpl(tryfirst=True, hookwrapper=True)
    def pytest_runtest_makereport(self, item, call):
        outcome = yield
        report = outcome.get_result()
        if report.when == 'call' and report.failed:
            try:
                tv = item.funcargs.get('dut') 
                #item 是 pytest 中表示一个测试用例的对象
                #item.funcargs 是一个字典，用于缓存当前测试用例中已经解析的所有 fixture 的名称and值
                if tv:
                    screenshot_dir = './reports/screenshots'
                    os.makedirs(screenshot_dir, exist_ok=True)
                    filename = f'{screenshot_dir}/{item.name}_{int(time.time())}.png'
                    tv.device.screenshot(filename)
            except Exception as e:
                print(f'screenshot fail and {e}')