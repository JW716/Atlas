import pytest
import os
import sys

from src.core.JSXLoader import JSXLoader
from src.core.element_loactor import Loador
from src.core.atlas_map_builder import MapBuilder
from src.core.atlas_page_detector import PageDetecter
from src.core.atlas_navigation_executor import NavigationExecutor
from src.core.atlas_finder import ElementFinder
from src.core.atlas_core import AtlasCore
from src.fixture import devices_config_fixture

@pytest.fixture(scope='session')
def atlas(dut):
    return AtlasCore(dut)