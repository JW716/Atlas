import pytest

class DevicesPlugin:
    
    @pytest.hookimpl(hookwrapper=True)
    def pytest_runtest_call(self, item):
        tv = item.funcargs.get('dut')
        if tv:
            print(f"当前设备{getattr(tv, 'serial', 'unknown')}")
            '''
            getattr(object, name, default) 
            用于动态获取对象的属性值：
            如果对象 object 有名为 name 的属性，则返回该属性的值。
            如果没有该属性，且提供了 default 参数，则返回 default,
            不会抛出 AttributeError。
            '''
        yield

        if tv:
            print('测试完成')