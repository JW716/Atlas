



const RemoteItem = (props) => (
    <item selector = {{class : 'android.widget.RelativeLayout'}}>
        <Action id = 'Unpair_pre' trigger = 'press(Menu)' target = 'UnpairConfirmDialog'/>
        <Action id = 'Unpair' trigger = 'invoke' target = 'FtvBluetoothSettings'/>
        <Data id = 'sn' selector = {{id : 'serial_value'}}/>
    </item>
);

export const BluetoothSetting = () => (
    <Page id = 'Setting/bluetooth' identity = {{text : 'Bluetooth'}}>
        <VerticalScrollingList id = 'device_list' selector = {{id : 'android:id/list'}}>
            <RemoteItem/>
        </VerticalScrollingList>
    </Page>

);
