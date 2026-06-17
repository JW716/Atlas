


def create_default_page_rules():
    # return {
    #     "Settings/Main": [
    #         {"type": "package", "package": "com.amazon.tv.launcher", "activity": ".ui.HomeActivity_vNext"},
    #         {"type": "text", "text": "Settings", "contains": True},
    #     ],
    #     "Settings/Bluetooth": [
    #         {"type": "package", "package": "com.android.settings", "activity": ".bluetooth.BluetoothSettings"},
    #         {"type": "text", "text": "Bluetooth", "contains": True},
    #         {"type": "resourceId", "id": "android:id/list"},
    #     ],
    #     "Settings/Wifi": [
    #         {"type": "package", "package": "com.android.settings", "activity": ".wifi.WifiSettings"},
    #         {"type": "text", "text": "Wi-Fi", "contains": True},
    #     ],
    #     "Settings/Display": [
    #         {"type": "package", "package": "com.android.settings", "activity": ".DisplaySettings"},
    #         {"type": "text", "text": "Display", "contains": True},
    #     ],
    #     "Settings/Bluetooth/Pairing": [
    #         {"type": "package", "package": "com.android.settings", "activity": ".bluetooth.BluetoothPairingDialog"},
    #         {"type": "text", "text": "Pair", "contains": True},
    #     ],
    # }
    return {
            "Settings/Main": [
                {"type": "package", "package": "com.amazon.tv.launcher"},
            ],
            "Settings/Bluetooth": [
                {"type": "package", "package": "com.amazon.tv.settings.v2"},
                {"type": "text", "text": "Bluetooth"},
            ],
            "Settings/Wifi": [
                {"type": "package", "package": "com.amazon.tv.settings.v2"},
                {"type": "text", "text": "Wi-Fi"},
            ],
        }