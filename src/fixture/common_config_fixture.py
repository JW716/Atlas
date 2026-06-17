import pytest
import yaml


@pytest.fixture(scope='session')
def testbed_config(request):
    testbed_config_file = request.config.getoption('--testbed-config')
    if not testbed_config_file:
        pytest.skip('需要指定testbed_config')

    with open(testbed_config_file, 'r') as f:
        testbedconfig = yaml.safe_load(f)
    
    return testbedconfig

@pytest.fixture(scope='session')
def test_config(request):
    test_config_file = request.config.getoption('--test-config')
    if not test_config_file:
        pytest.skip('需要指定test_config')

    with open(test_config_file, 'r') as f:
        testconfig = yaml.safe_load(f)

    return testconfig

@pytest.fixture(scope='session')
def param_config(request):
    param_config_file = request.config.getoption('--param-config')
    if not param_config_file:
        pytest.skip('需要指定param_config')

    with open(param_config_file, 'r') as f:
        paramconfig = yaml.safe_load(f)

    return paramconfig