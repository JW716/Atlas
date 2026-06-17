import pytest

@pytest.mark.bluetooth
class TestBluetooth:
    
    def test_navigate_to_blurtooth(self, atlas):

        assert atlas.execute("ui://Settings/Bluetooth")

    def test_navigate_to_wifi(self, atlas):

        assert atlas.execute("ui://Settings/Wifi")
