import pytest
import os
import sys
import uiautomator2 as u2
import logging
import time


@pytest.fixture(scope='session')
def dut(testbed_config):
    '''
    connect to dut
    '''
    serial = testbed_config.get('TV_device', {}).get('serial')
    if not serial:
        pytest.skip('devices info not be found')  
    device = u2.connect(serial)#拿到一个设备实例对象
    yield device

@pytest.fixture(scope='session')
def ap(testbed_config):
    ap_config = testbed_config.get('openwrt', {})
    if not ap_config.get('ip'):
        pytest.skip('ap_config not be found')
    yield ap_config

@pytest.fixture(scope='session')
def rpi(testbed_config):
    rpi_config = testbed_config.get('rpi', {})
    if not rpi_config.get('ip'):
        pytest.skip('rpi not be found')
    yield rpi_config

@pytest.fixture(scope='function')
def case_result_folder(request):
    test_name = request.node.name
    timestamp = time.strftime("%Y%m%d_%H%M%S")
    folder = f"./reports/case_results/{test_name}_{timestamp}"
    os.makedirs(folder, exist_ok=True)

    yield folder