
const MenuItemDetailedSettings = () => (
    <Item>
        <Data id="name" selector={{ id: "com.amazon.tv.settings.v2:id/action_title" }} />
        <Action id="select" trigger="invoke" target="FtvRemoteSettings" />
    </Item>
);

export const BluetoothSettings = () => (
    <Page id="Settings/Bluetooth" identity={{ text: "Bluetooth" }}>
        <Button 
            id="back_btn"
            text="返回"
            navigateBack="Settings/Main"   
        />
        <VerticalScrollingList id="device_list" selector={{ id: "android:id/list" }}>
            <MenuItemDetailedSettings />
        </VerticalScrollingList>
    </Page>
);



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
        <VerticalScrollingList 
            id="device_list"
            selector={{ id: "android:id/list" }} 
        >
            <MenuItemDetailedSettings />
        </VerticalScrollingList>
    </Page>
);