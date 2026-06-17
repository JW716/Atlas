const HomePage = () => (
    <Page id="Home" identity={{ package: "com.amazon.tv.launcher" }}>
        <NavigationBar id="com.amazon.tv.launcher:id/menu_apps_gridview">
            <Button
                id="my_stuff_btn"
                contentDesc="My Stuff"
                navigateTo="MyStuff"
            />
            <Button
                id="games_btn"
                contentDesc="Games"
                navigateTo="Games"
            />
            <Button
                id="find_btn"
                contentDesc="Find"
                navigateTo="Find"
            />
            <Button
                id="home_btn"
                contentDesc="Home"
            />
            <Button
                id="live_btn"
                contentDesc="Live"
                navigateTo="Live"
            />
        </NavigationBar>
        <Button
            id="com.amazon.tv.launcher:id/nav_bar_settings"
            contentDesc="Settings"
            navigateTo="Settings/Main"
        />
    </Page>
);
