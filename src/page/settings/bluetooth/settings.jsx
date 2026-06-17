
const MainSettings = () => (
    <Page id="Settings/Main">
        <Button 
            id="bluetooth_btn"
            text="蓝牙设备"
            navigateTo="Settings/Bluetooth" 
        />
        <Button 
            id="wifi_btn"
            text="Wi-Fi网络"
            navigateTo="Settings/Wifi"       
        />
    </Page>
);

const BluetoothSettings = () => (
    <Page id="Settings/Bluetooth">
        <Button 
            id="back_btn"
            text="返回"
            navigateBack="Settings/Main"   
        />
    </Page>
);