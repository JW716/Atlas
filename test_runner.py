#!/usr/bin/env python3
import argparse
import sys
import pytest


def main():
    parser = argparse.ArgumentParser(description='自动化测试运行器') #创建一个脚本解析器对象，定义脚本可以接受哪些命令行参数
    parser.add_argument('-t', '--test-file', required=True, help='测试文件路径') #这个就是添加一个脚本可以解析的命令行参数
    parser.add_argument('-sc', '--testbed-config', required=True, help='测试床配置')
    parser.add_argument('-tc', '--test-config', required=True, help='测试配置')
    parser.add_argument('-pt', '--param-config', help='参数化配置')
    parser.add_argument('-m', '--marker', help='只运行指定标记')
    parser.add_argument('-k', '--keyword', help='只运行匹配关键字')
    parser.add_argument('-n', '--workers', default='1', help='并行进程数')
    parser.add_argument('--reruns', default=2, type=int, help='失败重试次数')
    parser.add_argument('--html', default='./reports/report.html', help='报告路径')
    parser.add_argument('-v', '--verbose', action='store_true', help='详细输出')
    
    args = parser.parse_args()
    '''
    parse_args() 的作用是真正执行命令行参数的解析工作，并将解析结果以对象的形式返回。

当你定义了参数规则（通过 add_argument()）后，parse_args() 会：

自动读取 sys.argv（即用户在终端输入的所有参数）。

按照之前定义的规则（如参数名、是否必须、类型、默认值等）进行解析。

检查用户输入的合法性（缺少必须参数、类型错误等）并给出错误提示。

返回一个 Namespace 对象，该对象的属性就是你定义的参数名（如 args.test_file），属性值就是用户传入的具体值（或默认值）。
    '''
    
    pytest_args = [
        args.test_file,
        '--testbed-config', args.testbed_config,
        '--test-config', args.test_config,
        '--html', args.html,
        '--self-contained-html',
        f'--reruns={args.reruns}',
    ]
    
    if args.param_config:
        pytest_args.extend(['--param-config', args.param_config])
    if args.marker:
        pytest_args.extend(['-m', args.marker])
    if args.keyword:
        pytest_args.extend(['-k', args.keyword])
    if args.workers != '1':
        pytest_args.extend(['-n', args.workers])
    if args.verbose:
        pytest_args.append('-v')
    
    sys.exit(pytest.main(pytest_args)) #pytest.main(pytest_arg),pytest 主入口开始真正执行测试


if __name__ == '__main__':
    main()