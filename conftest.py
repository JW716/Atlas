import pytest
import sys
import os
import yaml

from src.fixture.common_config_fixture import *
from src.fixture.devices_config_fixture import *
from src.fixture.atlas_fixture import *

from src.hook.hook import *

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


