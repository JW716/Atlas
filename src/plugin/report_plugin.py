import pytest



class ReportPlugin:
    
    def __init__(self):
        self.results = []
        self.start_time = None

    @pytest.hookimpl(hookwrapper=True)
    def pytest_runtest_makereport(self, item, call):

        outcome = yield  #通过迭代器拿到一个结果对象
        report = outcome.get_result() #获取一个结果实例

        if report.when == 'call': 
            duration = report.stop - report.start #结果实例里面也是有duration， 也可以直接用report.duration
            self.results.append({
                'name' : item.name,
                'duration' : duration,
                'outcome' : 'passed' if report.passed else 'failed',
                'markers' : [n.name for n in item.iter_markers()]
            })

    def pytest_sessionfinish(self, session, exitstatus):

        total = len(self.results)
        passed = len([result for result in self.results if result['outcome'] == 'passed'])
        failed = total - passed

        print(f"\n{'='*60}")
        print(f"测试统计")
        print(f"{'='*60}")
        print(f"总用例: {total}")
        print(f"通过: {passed}")
        print(f"失败: {failed}")
        print(f"通过率: {passed/total*100:.2f}%" if total > 0 else "N/A")
        print(f"{'='*60}")