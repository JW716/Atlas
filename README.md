# UI 自动化框架设计文档：Project ATLAS (阿特拉斯)

## 1. 背景与痛点 (Background)
目前的 UI 自动化方案（主要基于脚本流程定义）存在以下核心局限：
*   **流程耦合 (Flow-Locked)**：测试用例被绑定在特定的交互路线上（如：必须先回到 Home，再按特定序列进入 WiFi）。这导致脚本极其脆弱，UI 细微变动就会引发链式失败。
*   **强前置要求**：脚本逻辑通常假设了一个固定的初始状态（如 Home 页面），缺乏对任意 UI 状态的适应能力。
*   **实验性质的 POM**：现有的 Page Object Model 仍处于实验阶段，未能解决页面间跳转的自动化与组件化问题。

**Project ATLAS** ( **A**utomated **T**raversal and **L**ayout-based **A**utomation **S**ystem ) 旨在通过“资源导航”彻底重塑自动化流程。ATLAS 是神话中手持地图的天神，本项目正如其名，为自动化引擎提供了一份详尽的 UI 资源地图。引擎根据 PDL 自动规划最优路径，实现从“手动写步骤”到“全自动寻迹”的跨越。

## 2. 核心设计目标 (Design Goals)
*   **资源导航驱动 (Resource-Nav Driven)**：不再描述“怎么走”，而是描述“去哪里”。
*   **状态发现 (State Discovery)**：引擎能够动态识别当前 UI 节点，并根据 PDL 自动规划到目标的路径。
*   **契约化维护 (Contract-Based)**：PDL 是 UI 的唯一真理（Single Source of Truth），实现“脚本与实现彻底解耦”。

## 3. 核心优势：为什么这比写 Selector 强？
虽然 URI 看着长，但它本质上是从“操作代码”变成了“业务契约”：
1.  **心智减负**：脚本开发人员不需要关心 XPath 或 ResourceID。他们只需按照 PDL 定义好的中文/英文业务名称（如 `serial_number`）进行调用。
2.  **一处修改，全局生效**：当 UI 改版（如 ResourceID 变更）时，**只需修改一次 PDL 文件**。所有引用该页面的测试脚本无需修改任何代码即可恢复运行。
3.  **零代码逻辑**：复杂的导航（如：要点 3 次下才能看到 WiFi）被封装在组件策略中。脚本只需说 `wifi.invoke`，引擎自动处理由于页面长度、焦点起始位置带来的复杂按键。

## 4. PDL 形式化描述：Silk-JSX 规范 (正式选择)

经过对比评估，Project ATLAS 正式采用 **Silk-JSX** 作为页面描述语言。虽然 QML 在声明式 UI 上有其优势，但在自动化工具链背景下，JSX 是更优的选择。

### 4.1 为什么选择 JSX 而非 QML？
1.  **生态与引擎 (Engine & Ecosystem)**：
    *   **JSX**: 本质是 JavaScript 的语法扩展，拥有成熟的解析器（如 Babel, SWC）。在 VS Code 插件开发或 Web 预览中，可以直接复用 React/Vue 生态，集成极其简单。
    *   **QML**: 强绑定 Qt 框架，其渲染引擎 (V4) 非常沉重，且与 Python 驱动层的交互较为复杂。
2.  **商用与许可 (Licensing)**：
    *   **JSX**: 完全开源（MIT），无任何授权风险。
    *   **QML**: 涉及 Qt 的 GPL/LGPL/商用许可，对于企业级测试工具链可能引入不必要的法务合规负担。
3.  **工具链支持 (Tooling)**：
    *   JSX 可以直接利用 **TypeScript/TSX** 进行类型约束和自动补全（IntelliSense）。编写 PDL 时，IDE 可以实时提示某个组件支持哪些属性或动作。

### 4.2 Silk-JSX 定义示例

```jsx
// 1. 定义可复用的原子项 (Item Template)
const RemoteItem = () => (
    <Item selector={{ class: "android.widget.RelativeLayout" }}>
        <Action id="unpair_pre" trigger="press(MENU)" target="UnpairConfirmDialog" />
        <Action id="unpair" trigger="invoke" target="FtvBluetoothSettings" />
        <Data id="sn" selector={{ id: "serial_value" }} />
    </Item>
);

// 2. 页面描述 (Page Declaration)
export const BluetoothSettings = () => (
    <Page id="Settings/Bluetooth" identity={{ text: "Bluetooth" }}>
        <VerticalScrollingList id="device_list" selector={{ id: "android:id/list" }}>
            <RemoteItem />
        </VerticalScrollingList>
    </Page>
);
```

### 4.3 可视化与调试 (Visuals & Debugging)
*   **数字孪生**: 既然 PDL 本身就是 JSX，我们可以直接用 React 渲染出一个逻辑布局图，而不需要任何转换步骤。
*   **热加载**: 修改 PDL 代码，Inspector 预览界面可以像 React 开发一样实现 **HMR (热更新)**，调试即见即所得。

### 4.4 容器与宏组件 (Built-in Elements)
*   `<VerticalScrollingList>` / `<HorizontalScrollingList>`: 内置 DPAD 滚动探查逻辑。
*   `<FocusableGrid>`: 内置 2D 矩阵按键寻迹逻辑。
*   `<StaticPanel>`: 传统布局容器，用于定位固定位置的元素。

## 5. 动作系统 (Action System)

### 5.1 标准化令牌 (Action Tokens)
借鉴 Figma 的 **Trigger** 模型，我们将交互拆分为“寻址”与“触发”。
*   `invoke`: **默认触发器**。等价于“寻址 + SELECT/ENTER”。
*   `focus`: **寻址并停留**。不执行任何确认操作。
*   `press(KEY)`: **特定按键触发器**。在寻址完成后发送特定物理键，常用于呼出上下文菜单（MENU）或快速删除（DEL）。
*   `input(text)`: 执行文本键入。

### 5.2 复合交互示例 (Complex Interactions)
描述“获取特定列表项并执行操作”：
```jsx
// 脚本调用: ui://Bluetooth/device_list.item(text='Remote_1').press(MENU)
// 引擎逻辑: 寻道引擎将光标移动至 `Remote_1`，确认其处于 `focused` 状态后，发送 `KeyEvent.KEYCODE_MENU`。
```

### 5.3 显式等待与同步 (Sync Logic)
允许在 Action 中定义后置同步条件，确保页面跳转稳定。
```jsx
<Action 
    id="go_to_wifi" 
    trigger="invoke" 
    target="FtvNetworkSettings" 
    waitUntil={{ element: "WiFi", timeout: 5000 }} 
/>
```

## 6. 层叠与异常处理 (Layer Management)

### 6.1 全局 Overlay (快捷访问)
Overlay (如 Quick Settings) 提供全局导航捷径。
*   **访问模式**: 建议通过显式接口 `ui://overlay/...` 呼出，以保证流程可控。
*   **URI 示例**: `ui://overlay/QuickSettings/sleep_item.invoke`

### 6.2 局部 Dialog (自愈处理)
页面级 Dialog 用于处理阻塞性弹窗。
*   **Self-Healing**: 引擎在执行 BFS 路径时，若探测到 Dialog，会自动调用其定义的 `auto_handler` (如 dismiss) 消除障碍。

## 7. 动作寻迹 (Action Pathfinding)

为了避免将中间步骤与最终目标混淆，框架支持基于 **动作可达性 (Action Reachability)** 的自动导航。用户只需调用最终的业务目标（Target Action），引擎会自动推导并执行所有前置中间动作（Intermediate Actions）。

### 7.1 核心逻辑：意图驱动寻径
1.  **最终命名**: 将真正完成业务闭环的按钮命名为最终动作名（如 `unpair`）。
2.  **中间命名**: 将触发中间态的操作命名为该动作的“前置”（如 `unpair_pre`）。
3.  **发现算法**: 当 URI 指向 `unpair` 但当前页面不可见时，状态机引擎会搜索跳转图，寻找哪个中间动作（如 `unpair_pre`）能通往含有目标动作（`unpair`）的状态。

### 7.2 示例：解绑流程的 JSX 描述

```jsx
// 1. 列表项定义：声明前置步骤
const RemoteItem = () => (
    <Item selector={{ class: "...RelativeLayout" }}>
        {/* 中间步骤：按 Menu 键触发弹窗 */}
        <Action id="unpair_pre" trigger="press(MENU)" target="UnpairConfirmDialog" />
    </Item>
);

// 2. 弹窗定义：声明终点动作
export const UnpairConfirmDialog = () => (
    <Page id="UnpairConfirmDialog" identity={{ textContains: "Are you sure?" }}>
        <StaticPanel id="confirm_panel">
            {/* 业务终点：按 Enter 键完成 */}
            <Action id="unpair" selector={{ text: "OK" }} trigger="invoke" target="BluetoothSettings" />
        </StaticPanel>
    </Page>
);
```

### 7.3 执行表现
*   **指令**: `ui://Settings/Bluetooth/device_list.item.unpair`
*   **引擎推导过程**:
    1.  检测到当前 Bluetooth 页面没有 `unpair`。
    2.  查询状态机拓扑：发现执行 `unpair_pre` 可以到达 `UnpairConfirmDialog`。
    3.  验证状态：`UnpairConfirmDialog` 包含 `unpair` 指令。
    4.  **自动执行**: 先执行 `unpair_pre` (按 Menu)，等待状态迁移。
    5.  **目标达成**: 在新状态下执行 `unpair` (按 Enter)。
    6.  **收敛**: 回到主设置页，任务圆满完成。

## 8. 统一接口与数据映射 (Unified Interface & Data)

为了实现跨语言调用，将所有操作抽象为简洁的 URI 路径：
`scheme://[page_path]/[component_path].[action_or_property]`

### 8.1 数据获取逻辑 (Data Mapping)
PDL 应该定义这些数据场。这使得测试用例只需表达“我要检查 IP”，而不需要知道 IP 在哪个 ResourceID 里。

```jsx
export const BluetoothSettings = () => (
    <Page id="Settings/Bluetooth">
        <StaticPanel id="detail_panel">
            <Data id="serial_number" selector={{ id: "com.amazon.tv:id/sn_text" }} />
            <Data id="status" selector={{ id: "com.amazon.tv:id/status_text" }} />
        </StaticPanel>
    </Page>
);
```

**测试脚本逻辑示例**:
1. `atlas.execute("ui://Settings/Bluetooth/device_list.item(text='Remote_1').focus")`
2. `sn = atlas.query("ui://Settings/Bluetooth/detail_panel.serial_number.text")`

### 8.2 属性令牌 (Property Tokens)
除了动作令牌，增加属性令牌用于获取状态：
*   `.text`: 获取元素文本。
*   `.exists`: 返回布尔值，判断元素是否存在。
*   `.focused`: 判断元素当前是否持有焦点。

## 9. JSX 驱动的路径推断 (JSX-Driven Pathfinding)

换成 Silk-JSX 后，路径推断能力不仅没有消失，反而因为 **强类型描述** 变得更加稳健。引擎的工作分为两个阶段：

### 9.1 静态编译期：图构建 (Graph Construction)
ATLAS 引擎会将 JSX 内容解析并构建为一颗 **语义拓扑树**：
*   **节点 (Vertex)**：每一个 `<Page>`, `<Component>`, `<Item>` 都是图中的一个节点。
*   **显式边 (Explicit Edges)**：JSX 中的嵌套关系定义了基本的父子可达性。
*   **隐式边 (Implicit Edges)**：如 `<Action sequence={...}>` 定义了状态间的跳转逻辑。

### 9.2 运行期：意图解析与路径寻找
当你执行 `ui://Settings/Bluetooth/device_1.unpair` 时，引擎会进行以下推理：

1.  **分段路由 (Segment Routing)**：
    *   `ui://Settings` -> 调用系统 Intent 或首页搜索跳转到设置页。
    *   `/Bluetooth` -> 在当前页寻找 `id="Bluetooth"` 的组件并点击。
2.  **动态发现 (Dynamic Discovery)**：
    *   在 `Bluetooth` 页面，引擎发现目标在 `<VerticalScrollingList>` 内。
    *   由于 JSX 描述了该容器具备 `D-PAD` 滚动属性，引擎会自动执行 `DPAD_DOWN` 直到目标 `device_1` 的特征匹配成功。
3.  **动作回溯 (Action Backtracking)**：
    *   找到 `device_1` 后，目标是 `unpair`。
    *   引擎检查 JSX 描述，发现 `unpair` 有一个 `pre_action="MENU"`。
    *   引擎自动先发送 `KeyEvent.MENU`，等待 UI 变化，再发送 `SELECT` 完成最终动作。

### 9.3 空间导航算法 (Spatial Navigation Algorithm)
在高层级 UI 被 Scaffolder 扁平化后，Page 中可能只剩下数十个平级的 Item，失去了原有的 DOM 树层级。引擎通过以下逻辑推导出 DPAD 的操作序列：

1.  **坐标投影 (Geometric Projection)**：
    每一个 `<Item>` 在定义时，Scaffolder 会强制保留其在原始 XML 中的 `bounds` 坐标。引擎建立一个以当前 Focus 节点为原点的直角坐标系。
2.  **最近邻判定 (Nearest Neighbor Search)**：
    *   **意图判定**：如果你要从 A 移向 B，且 B 在 A 的第四象限，引擎会优先尝试 `DPAD_RIGHT` 和 `DPAD_DOWN`。
    *   **碰撞预测**：引擎会在内存中模拟发送一个方向键，利用空间索引（如 R-Tree）预测焦点会落在哪个邻居上。
3.  **动态拓扑构建**：
    引擎会将页面动态转化为一张“带权有向图”。边（Edge）即为 `UP`, `DOWN`, `LEFT`, `RIGHT` 方向，权重（Weight）由物理距离和系统导航惯性决定。
4.  **循环与溢出处理**：
    如果目标 Item 的 `bounds` 标识为“在屏幕外”（`clipping: true`），引擎会自动插入连续的滚动指令，直到该 Item 的 `bounds` 进入视口，随即重新计算精确的空间映射。

## 10. URI vs URL：标识还是路径？ (Identity vs. Location)

这是一个核心权衡。Project ATLAS 采用的是 **“路径感知标识 (Path-aware URI)”** 策略，即：**逻辑上它是 URI（我是谁），物理上它支持 URL（我怎么去）。**

### 10.1 核心设计：多入口 (Portals)
在 Silk-JSX 中，一个组件或页面可以定义多个“入口点”：
```jsx
<Page id="Bluetooth">
  {/* 入口1：通过 Intent 直接跳转 (最快) */}
  <Portal type="intent" value="settings.bluetooth.view" weight={10} />
  {/* 入口2：通过主菜单路径 */}
  <Portal type="breadcrumb" path="ui://Home/Settings/Device/Bluetooth" weight={50} />
  {/* 入口3：通过快捷设置 */}
  <Portal type="breadcrumb" path="ui://QuickSettings/Bluetooth" weight={30} />
</Page>
```

### 10.2 引擎处理逻辑
*   **快捷定位 (`ui://Bluetooth`)**：如果你只提供目标 ID，引擎会查询所有 `Portal`，并根据 `weight`（权重）选择最优路径（通常是 Intent）。
*   **显式路径 (`ui://QuickSettings/Bluetooth`)**：如果你提供了完整的 Breadcrumb，引擎会强制按照该路径执行。这在测试“特定交互链路”时非常有用。

### 10.3 为什么这样做？ (The Rational)
1.  **解耦与复用**：如果以后业务把 Bluetooth 从主菜单移到了二级菜单，你只需要在 JSX 的 `Portal` 里改一下路径，所有引用 `ui://Bluetooth` 的测试脚本都**无需修改**。
2.  **测试覆盖度**：
    *   **功能测试**：使用简短 URI，让引擎自己找最快路径，保证测试效率。
    *   **链路测试**：使用长 URL，专门验证“从快捷设置进入蓝牙”这一特定用户行为。
3.  **防错机制**：如果用户写了一个 `ui://WrongPath/Bluetooth`，引擎在静态校验期就会对比 JSX 的拓扑结构报错：“在 WrongPath 下未发现 Bluetooth 定义”。

### 10.4 权衡结论
我们不应该强迫用户在“推断”和“显式指定”中二选一。ATLAS 引擎默认是“智能推断”，但接受“人工干预”。

## 11. 可视化集成：ATLAS Inspector

由于 Silk-Markup 采用了类 JSX 的语法，这使得 Project ATLAS 天然具备了 **“实时视觉仿真”** 的能力。

### 11.1 UI 数字孪生预览 (Digital Twin Preview)
我们可以直接集成 **React** 开发一个 VS Code 插件（ATLAS Inspector）：
1.  **蓝图渲染**：解析器读取 PDL，将 `<VerticalScrollingList>`、`<FocusableGrid>` 等抽象组件渲染为前端的“线框图”。
2.  **实时同步**：当人工修改 PDL 代码时，侧边栏预览实时更新，确保层级结构 (Nesting) 符合预期。
3.  **交互演练**：在预览界面点击 `<Action>` 按钮，Inspector 会高亮显示状态机规划的跳转路径。

### 11.2 核心价值
*   **脱机自验**：在没有连接真机的情况下，即可校验 UI 定义的逻辑闭环。
*   **文档化资产**：PDL 不只是自动化脚本，它通过可视化变成了项目唯一的、始终保持同步的 **“UI 交互规格说明书”**。
*   **调试提效**：当 BFS 寻径失败时，Inspector 可以可视化地展示“断点”发生在哪个中间状态或哪个 `_pre` 动作。

### 11.3 离线沙盒 (Offline Playaround & Simulation)
基于 React 引擎，ATLAS 能够提供一个完全脱离真机的“沙盒模式”：
1.  **虚拟执行 (Virtual Execution)**：脚本人员在开发脚本时，可以直接在 Inspector 的预览界面点击按钮。引擎会模拟 `SELECT` 事件，并在预览中展示页面跳转（如：点击确认弹窗后，预览会自动跳回设置页）。
2.  **数据 Mock 注入**：你可以为 `<VerticalScrollingList>` 提供一组 Mock 数据。这让你在没有蓝牙遥控器实物的情况下，也能验证“如果有 100 个设备，我的滚动寻迹逻辑是否会超时”。
3.  **零成本“试错”**：不再需要占用昂贵的真机资源或等待冗长的 ADB 连接。在沙盒里，你可以秒级验证复杂的交互链路（如：多层弹窗嵌套）是否定义正确。

## 12. 自动化辅助：ATLAS Scaffolder (脚手架)

为了极大降低首次编写 PDL 的工作量，Project ATLAS 提供了 **Scaffolder** 工具，实现从 Android 原始 XML 到 Silk-Markup 的自动转换。

### 12.1 逆向工程工作流 (Reverse Engineering Flow)
1.  **Dump & Analyze**：通过 `u2.dump_hierarchy()` 获取当前页面的完整 XML 树。
2.  **模式识别 (Pattern Detection)**：
    *   **容器识别**：自动识别 `RecyclerView` 或带有多个相似子节点的布局为 `<VerticalScrollingList>`。
    *   **原型提取**：分析列表子项，提取出共通的属性（ResourceID, Class），自动生成 `<Item>` 模板。
    *   **特征提取**：自动选择最稳定的定位器（优先 `resourceId`，其次 `content-desc` 或 `text`）。
3.  **代码生成 (JSX Generation)**：输出初步的 Silk-Markup 代码，包含初步定义的 `identity` 和 `components`。

### 12.2 智能提炼算法 (Data Thinning & Distillation)
为了解决原始 XML 层级冗余（Over-nesting）的问题，Scaffolder 采用以下策略：
1.  **布局打平 (Layout Flattening)**：自动跳过仅作为容器且无唯一标识（无 ID/Content-desc）的中间层级（如深层嵌套的 `FrameLayout`），直接建立“业务父容器”与“逻辑子项”的关联。
2.  **功能性聚类 (Functional Grouping)**：
    *   **叶子节点溯源**：从具有 business 意义的节点（带有 text 或 clickable 的叶子节点）反向寻找最近的“重复模式父节点”。
    *   **骨架推断**：如果多个分支拥有相似的“指纹”（同样的类名组合、子节点 ID 集合），则判定为同一 `<Item>` 的实例。
3.  **坐标辅助判定 (Spatial Heuristics)**：利用 XML 中的 `bounds` 属性，辅助判定列表的排列方向（水平 vs 垂直），从而自动选择 `<VerticalScrollingList>` 或 `<FocusableGrid>`。

### 12.3 交互式向导 (Guided Scaffolding Wizard)
为了确保转换的准确性，Scaffolder 提供“向导模式”，将逆向工程变为人机协作的过程：
1.  **节点候选 (Candidate Highlighting)**：工具在 Inspector 视图中高亮显示它推断出的“业务节点”，询问用户：“这是否为一个列表项 (Item)？”
2.  **重命名建议 (Naming Suggestions)**：基于提取的文本或 ID，向导提供语义化建议（例如：发现文本 'Bluetooth'，建议 `id="BluetoothButton"`），用户确认或修改。
3.  **容器类型确认 (Container Tuning)**：用户可以手动修正容器类型或参数。
4.  **交互捕获 (Action Injection)**：用户手动执行操作时，Scaffolder 捕获该事件并询问是否记录为 Trigger。

## 13. 错误处理标准 (Status Codes)
*   `404_PAGE_NOT_FOUND`: 当前 UI 无法匹配任何 Page Identity。
*   `405_ROUTE_BLOCKED`: 目标可达但被未知弹窗阻断。
*   `501_COMPONENT_ERROR`: 组件寻迹算法在当前 UI 层级下失败。

## 14. 设计哲学 (Philosophy)
*   **Separation of Concerns (关注点分离)**：Driver 负责手，Engine 负责脑，PDL 负责地图。
*   **Robustness over Speed (稳定性优于速度)**：维护成本远比速度重要。
*   **Device Agnostic (设备无关)**：描述逻辑页面而非物理坐标。

## 15. 执行优化策略 (Performance & Execution Strategy)

为了平衡 U2 (UIAutomator2) 的特性，ATLAS 引擎在执行时遵循 **“快慢路径切换”** 原则，最大限度减少昂贵的 `dump` 操作。

### 15.1 最小化 Dump 频率 (Smart Snapshots)
*   **预测执行 (Blind Commands)**：在已知布局的情况下（如 `<VerticalScrollingList>`），如果目标在 5 行之后，引擎会执行一次连续的 `[DOWN, DOWN, DOWN, DOWN, DOWN]` 序列，而不是每按一次就进行一次 `dump`。
*   **局部验证 (Fast-Probe)**：利用 U2 的基础 Selector（如 `d(resourceId="...").exists`）进行廉价的状态确认，只有当基础验证失败或发生页面级跳转（Portal）时，才触发全量 `dump` 重建拓扑。
*   **状态缓存 (State Caching)**：引擎维护一个内存中的“虚拟焦点”状态。只要没有收到明显的 UI 变更信号，引擎优先相信内存模型中的坐标映射。

### 15.2 操作卸载 (UI Offloading)
*   **端侧寻道 (On-Device Seek)**：对于长列表滚动，引擎通过 U2 的 `scrollable` 特性，将“滚动直到看见文本”这一逻辑卸载到 Android 系统底层执行，核心引擎只接收最终的“可见/不可见”反馈。
*   **批量动作 (Action Batching)**：将 `pre_action` 和 `target_action` 组合为一个原子的“指令包”发送给执行端，减少跨进程通信（RPC）的往返次数。

### 15.3 异步感知 (Asynchronous Awareness)
*   **乐观跳转**：当触发一个 `Action` 且目标是已定义的 `PageB` 时，引擎会立即进入“预备 PageB”状态。它会先尝试使用 `PageB` 的廉价特征进行快速轮询，而不是等待全局超时再 dump。

## 16. 开发者体验与心智负担 (DX & Mindedness)

这是一个非常务实的顾虑。为了确保 JSX 不会成为门槛，Project ATLAS 从设计之初就考虑了“消费型”和“生产型”角色的分离：

### 16.1 角色分工：消费 vs. 生产
*   **脚本编写员 (Consumer)**：**几乎不需要写 JSX**。他们只需要在脚本中调用 `atlas.execute("ui://...")`。URI 的结构是直观的业务语义，心智负担极低。
*   **PDL 维护员 (Producer)**：负责编写 JSX。通常由熟悉业务逻辑的资深架构师或自动化专家担任。

### 16.2 降低 JSX 维护成本的“三板斧”
1.  **自动生成 (Scaffolding First)**：90% 的 JSX 代码是通过 **ATLAS Scaffolder** 从 Android XML 自动生成的。维护员只需进行“填空式”的名字修改。
2.  **强类型补全 (IntelliSense)**：借力 TypeScript 生态。维护员输入 `<VerticalScrollingList ` 时，IDE 会通过类型提示主动告知有哪些 Props 可选，无需查阅文档。
3.  **所见即所得 (Inspector)**：不需要运行测试脚本。直接在侧边栏看 Inspector 预览，就像在做网页前端开发一样，反馈链路从“分钟级”缩短到“毫秒级”。

### 16.3 为什么这比 YAML 轻松？
*   **YAML 的痛点**：层级深了之后极其容易缩进错误，且没有任何类型检查，报错通常在运行时才发现。
*   **JSX 的优势**：有了语法高亮、自动闭合标签、以及 Inspector 的实时报错，PDL 的排错成本远低于 YAML。

### 16.4 结论
**JSX 只是底层描述语言，由于有 Scaffolder 和 Inspector 的加持，它在 ATLAS 项目中更像是一张“可交互的地图”而非“沉重的代码包”。**

## 17. 动态参数化导航 (Dynamic & Parameterized Navigation)

对于像“遥控器升级”这种依赖特定动态实例的路径，ATLAS 通过 URI 谓词配合 JSX 模板来解决。

### 17.1 谓词选择器 (Predicate Selectors)
脚本不再调用固定的路径，而是通过过滤条件来定位动态路径的“中间站”：
*   **语义定位**：`ui://Settings/Remotes/device_list.item(text="LivingRoom_Remote").upgrade`
*   **物理定位**：`ui://Settings/Remotes/device_list.item(index=0).upgrade`
*   **状态特征**：`ui://Settings/Remotes/device_list.item(status="Battery Low").upgrade`

### 17.2 引擎处理逻辑：基于“锚点”的路径推导
1.  **锁定锚点 (Anchoring)**：在容器内启动空间扫描，直到找到匹配谓词的特定 `Item` 实例作为“当前上下文锚点”。
2.  **上下文内动作 (Contextual Action)**：
    *   如果 `upgrade` 按钮就在该 Item 内部（如：列表项里直接有个升级图标），引擎直接在该 Item 的 `bounds` 内寻找并点击。
    *   如果 `upgrade` 动作定义在详情页，组件通过 `target="RemoteDetailPage"` 声明跳转。引擎会自动执行 `invoke` (点击进入) 后，在详情页上下文继续执行升级。

## 18. 路径语法规范：URI vs URL (Syntax & Transitions)

针对你的疑问，我们对路径语法进行以下严格定义：

### 18.1 符号解构
*   **斜杠 `/` (Containment)**：表示 **“容器嵌套”**。用于在静态布局中定位组件。
    *   `Settings/Bluetooth`: Bluetooth 页面是 Settings 的逻辑子集。
*   **点号 `.` (Transition/Member)**：表示 **“状态迁移”或“成员访问”**。
    *   `page.action`: 在该页面执行动作。
    *   `action.sub_action`: 连续动作流。

### 18.2 链式调用：Action 后面接什么？
ATLAS 的 URI 支持 **“无限链式跳转”**。其逻辑本质是 **状态机 (FSM) 的路径描述**：

1.  **Action 后面可以接 Action** (`Action -> Action`)：
    *   示例：`...item.unpair.confirm`
    *   逻辑：执行 `unpair` 后，引擎预期 UI 会发生迁移。在新状态下，继续寻找并执行 `confirm`。
2.  **Action 后面可以接 Page** (`Action -> Page`)：
    *   示例：`...settings.invoke/WifiPage.connect`
    *   逻辑：虽然 `invoke` 隐藏了跳转，但有时为了严谨，我们可以显式指定跳转后的目标页面容器，强制引擎校验是否到达了 `WifiPage`。
3.  **Page 后面必须接 Action 或 Data**：
    *   Page 本身是静态容器，不可被“执行”。必须指定具体的原子操作。

### 18.3 结论：Intent-based Path
URI 的本质不是文件路径，而是 **“意图链”**。
*   `ui://A/B.c.d` 意味着：“在 A 容器的 B 组件里，执行动作 c，并在产生的后果中执行动作 d”。

## 19. 边缘计算：下沉至 Android 端执行 (On-Device Execution)

虽然 Android 并不直接执行 JSX 源码，但我们可以通过“编译”实现边缘侧的高性能自动化：

### 19.1 架构模型：Teacher-Student 模式
*   **PC 端 (Teacher)**：开发者编写 JSX，由 **ATLAS Compiler** 将其静态处理为轻量级的 **拓扑地图 (Topological Model)**（格式为 Protobuf 或 FlatBuffers）。
*   **手机端 (Student)**：内嵌轻量级的 **ATLAS Runtime (Java/Kotlin)**。它不运行 JS 引擎，而是直接解析编译后的拓扑地图。

### 19.2 核心优势
1.  **极速响应 (Zero Latency)**：Runtime 直接与 native 的 `AccessibilityNodeInfo` 交互。寻址动作（如在长列表中搜寻目标）在内存中完成，不再依赖 ADB 传输 XML，操作延迟从“秒级”降至“毫秒级”。
2.  **闭环自愈 (Local Self-healing)**：由于逻辑在设备端，当出现非预期的系统弹窗或网络加载圈时，Agent 可以根据本地加载的 PDL 指令立即做出“打断重试”或“自动取消”决策。
3.  **弱网/离线测试**：支持在断开 ADB 连接的情况下，由手机独立完成复杂的巡检流程并记录日志。

### 19.3 结论
**JSX 是人类易读的“源代码”，而下发到手机的是机器高效执行的“二进制秘籍”。** 这套方案完美兼顾了开发者的便捷性（JSX/Inspector）与生产环境的极致性能。

## 20. 极度借力：为什么 PDL 选择了 JSX 这种“现成品”？ (Shared DNA)

借用 JSX 这种成熟设计，确实让 Project ATLAS 的设计成本降低了 80%。我们并不是在发明一种新语言，而是在 **“借壳上市”**。

### 20.1 我们复用了哪些“完善的设计”？
1.  **组件化模式 (Component Pattern)**：JSX 完美的 `props` 和 `children` 机制直接解决了 PDL 的原子化复用问题。例如：`<RemoteItem type="bluetooth" />`，这在 YAML 里需要极其复杂的 `$ref` 或 `include` 才能实现。
2.  **树状拓扑 (Tree Topology)**：UI 树天然就是嵌套的，JSX 的嵌套语法与 Android/TV UI 的 DOM 结构在心智模型上是 **1:1 映射** 的。
3.  **表达式注入 (Expression Injection)**：你可以直接在 PDL 里写 `{wifi_ssid}` 这样的变量占位符，这套 `{}` 语法是现成的，脚本人员理解成本极低。
4.  **IDE 生态继承**：我们无需自研编辑器。直接给 VS Code 装一个标准的 JSX 插件，语法高亮、自动闭合标签、代码折叠全都是现成的。

### 20.2 最终 PDL 与“真正 JSX”的区别
虽然长得一样，但它们的 **“生命周期”** 完全不同：

| 维度 | 真正 JSX (如 React) | ATLAS PDL (Silk-JSX) |
| :--- | :--- | :--- |
| **最终产物** | 渲染出真实的 DOM 像素点 | 渲染出逻辑上的 **“寻径拓扑图”** |
| **执行时机** | 用户看到 UI 时执行 | 引擎需要 **“找按钮”** 时执行 |
| **核心 Prop** | `style`, `onClick`, `className` | `selector`, `action`, `portal`, `trigger` |
| **逻辑本质** | **视觉模版** (How it looks) | **业务契约** (What it represents) |

### 20.3 总结
**Silk-JSX 是“形似而神不同”。** 
它是披着 JSX 外衣的分布式配置协议。这种选择让我们跳过了“语言开发”的深坑，直接进入了“业务逻辑”的高速路。它让 PDL 的设计从“白手起家”变成了“拎包入住”。


