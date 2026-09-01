# 半挂车倒车模拟（H5 + 关卡编辑器）

半挂车倒车入库/靠台训练的 H5 模拟游戏，附带可视化关卡编辑器。纯 HTML/CSS/JS 单文件实现，无外部依赖，直接双击即可运行，移动端可触控操作。

## 文件清单

| 文件 | 说明 |
|---|---|
| `半挂车倒车模拟_v2.5.2.html` | **唯一交付物**：游戏 + 编辑器同页切换（单文件，移动端优先） |
| `关卡/*.json` | 内置 10 关（用户精调版）+ 自定义关卡导出样例 |
| `sync_levels.py` | **默认关卡导入/导出工具**：在 HTML 两处 `BUILTIN_LEVELS` 与 `关卡/*.json` 之间双向同步（见「开发与验证流程」）。关卡数不硬编码，取 `BUILTIN_LEVELS.length` / 目录文件数 |

> 注：原 `半挂车倒车模拟_v1.0.html`（独立游戏版）、`editor.html`（独立编辑器版）、`半挂倒车模拟.html`（旧版）已停用删除，不再维护；所有功能统一由本文件承载。

> 注意：内置关卡 JSON 的 `name`、车辆等字段即唯一真相来源——HTML 内两处 `BUILTIN_LEVELS` 由脚本从 `关卡/*.json` 同步生成（见「开发与验证流程」），改关卡必须重新同步 HTML，否则游戏/编辑器会读旧值。
> 版本号：在 `<h1>` 标题旁显示 `.ver-tag` 标签（如 `v2.4`），`<title>` 与文件名同步；版本升级按惯例 **git mv** 重命名文件并同步 HTML 内 `window.open` 引用。

## 关卡 JSON 契约

关卡为单个 JSON 对象；导入导出支持 **JSON 数组** `[{...},{...}]` 或 `{levels:[...]}` 包裹多个关卡。

```json
{
  "name": "1 直线入库",
  "start": { "x": 20, "y": 9, "th1": -1.57, "th2": -1.57 },
  "world": { "w": 40, "h": 58 },
  "boundary": [[0,0],[40,0],[40,58],[0,58]],
  "bay": { "poly": [[17,56],[17,38],[23,38],[23,56]], "ang": -1.57 },
  "objects": [
    { "name": "障碍物", "poly": [[...]], "color": "#1eafc2", "pattern": "solid", "ang": 0, "solid": true, "label": "" }
  ],
  "viewport": null,
  "follow": 1,
  "vehicle": null
}
```

| 字段 | 说明 |
|---|---|
| `name` | 关卡名 |
| `start` | 起点：车头后轴坐标 x/y + 车头/挂车朝向 th1/th2（弧度） |
| `world` | 场地尺寸 w×h（米） |
| `boundary` | 外框多边形（顶点数组，米） |
| `bay` | 车位多边形 + 停车方向角 `ang` |
| `objects` | 物体数组：`poly` 多边形、`color` 颜色、`pattern` 纹样（hatch 斜纹/dot 圆点/solid/none）、`ang` 朝向、`solid` 碰撞开关（false = 装饰，不参与碰撞）、`label` 标签 |
| `viewport` | 初始显示范围 {x,y,w,h}，null = 自动取景 |
| `follow` | 跟随灵敏度（0.2~3，默认 1） |
| `vehicle` | 本关专用车辆参数（可选）：`{cab:{L,d1,Lf,w,back,color}, trailer:{d2,w,f,br,color}, trailers}`；`null`/缺省 = 继承全局/默认。`trailers` 为拖挂节数 0~5。**内置关卡均已写入与全局默认一致的车辆定义**（含后悬 `br`），关卡文件自包含 |

## 游戏功能

- **驾驶**：左侧转向（⟲⟳）、右侧前进/倒车（F/R），限速滑块；半挂车铰接模型（车头 + **0~5 节挂车**，双桥车轮，链式铰接运动学）
- **关卡**：内置 10 关（直线入库、侧方位移、夹巷偏移、锥桶门、偏位避障、直角靠台×2、斜车位、Z形绕行、紧库靠台）+ 本地自定义关卡
- **胜利判定（可配置三种模式）**：**宽松**（末节中心进车位且整车分列车位两侧）、**严格**（车身所有实体四角都在车位内）、**自由**（不判定，练习）；可选**方向判定**（各节车厢角度偏差平均值 ≤ 阈值）；判定合格后车位变绿保持 1s 弹胜利。判定可在编辑器配置默认值、开始面板"⚖ 停车判定"对话框自定义、运行中 HUD「⚖ 判定」实时修改，并可用"关卡默认"恢复关卡原始配置
- **导入导出（选择式）**：📂 **导入关卡** → 选择导入方式：从 **JSON 文件** 导入 或 **从文本** 导入（主页展开文本框粘贴，支持单关/数组/`{levels:[...]}`，同名自动加序号不丢关，非法项跳过）；📤 **导出关卡** → 复选勾选关卡后，选择导出方式：**JSON 文件**（勾 1 个 = 单关 JSON，勾多个 = 数组 JSON）或 **文本**（主页展开文本框显示 JSON 并尝试写入剪贴板）。导入/导出选择面板与文本框均为**主页内自定义面板**（非弹窗）
- **关卡管理**：删除关卡（复选角标模式）、修改自定义关卡（✏️ 角标选择）、新建关卡
- **车辆参数设置**：主页大按钮「🚛 车辆设置」打开**全屏页面**（完全复用游戏运行界面 #gApp 三段式结构：顶栏 HUD / 主体两栏 / 底栏，不再用对话框）——左字段列表（车头/挂车/拖挂节数 7 项，含自定义 **−/+ 步进**），右**窄列车辆模型预览**（高度充满主体）；保存持久化（localStorage `ct_vehicle`），实时影响物理/碰撞/绘制
- **车辆参数来源**：主页 radio 二选一——**关卡定义**（关卡 `vehicle` 优先，未定义回退全局，默认）/ **全局定义**（忽略关卡车辆，只用全局/默认）；选择持久化（localStorage `veh_src`），进入关卡时自动重绑
- **关卡绑定车辆**：每关可携带 `vehicle` 字段使用不同参数车辆（**内置关卡均已写入默认车辆定义**）；生效优先级受来源选择控制（关卡定义模式：**关卡 vehicle > 用户全局(ct_vehicle) > 默认**）
- **其他**：起点幽灵车提示（多节整车轮廓）、胜利面板（重试/下一关/返回主页）、白天暗色界面

## 编辑器功能

- **工具**：选择（移动/旋转/缩放 3 手柄）、外框、车位、物体（多边形/矩形/圆形）、显示范围、起点（整车轮廓选中/拖放）
- **画布**：滚轮/双指缩放（以光标为锚）、中键/空格拖拽平移、网格吸附（步长自适应）
- **物体**：颜色/纹样/朝向/标签/碰撞开关、复制粘贴（Ctrl+C/V）、撤销重做（Ctrl+Z/Y，栈深 200）
- **导入导出**：导入面板（内置 + 本地 + JSON 文件；多关弹「选择要导入的关卡」对话框）、导出关卡（复选弹窗：当前编辑 + 内置 + 本地）
- **测试闭环**：▶ 测试 = 保存到本地关卡并切回游戏直接进关；🏠 返回 = 保存并回游戏主页（不完整时提示不返回）；✕ 取消 = 不保存返回
- **持久化**：localStorage `ct_custom_level`（当前编辑/测试关卡）、`ct_saved_levels`（导入关卡列表）、`ct_edit_level`（修改标记）
- **车辆参数**：工具栏「🚛 车辆参数」弹窗（含拖挂节数 + 模型预览），**应用到本关**写入 `vehicle` 字段（随关卡 JSON 导出），**继承全局/默认**清空；起点预览（直列多节）与游戏一致

## 开发与验证流程

单文件维护：游戏与编辑器同页（游戏段 `g` 前缀、编辑器段 `e` 前缀），直接在 `半挂车倒车模拟_v2.5.2.html` 内维护。每次改动 git 提交。

**默认关卡同步工具 `sync_levels.py`**（Python 3.6+，标准库即可）：
```bash
python sync_levels.py export [HTML文件]   # 从 HTML 的 BUILTIN_LEVELS 导出 → 关卡/N_名称.json（关卡数取 BUILTIN_LEVELS.length，不硬编码）
python sync_levels.py import [HTML文件]   # 从 关卡/*.json（按数字前缀排序）回写 HTML 两处 BUILTIN_LEVELS（关卡数取目录文件数）
```
HTML 文件名优先级：**命令行第二个参数** > **环境变量 `CT_HTML_FILE`** > 回退默认 `半挂车倒车模拟_v2.5.2.html`。版本升级重命名文件时，用命令行参数或设环境变量指定新文件名即可，无需改脚本。
改动 `关卡/*.json` 后跑 `import` 重新同步 HTML；改动内置关卡想导出时跑 `export`。脚本内置替换后校验（解析断言长度一致、全为对象），防止写坏。

验证三层：
1. node 提取全部 `<script>` 块做 `new Function()` 语法检查
2. node 运行时测试：游戏/编辑器逻辑均在 IIFE 内，无法外部直调 —— 提取 `<script>` 源码，在最后一个 `})();` 前注入测试块（可访问 IIFE 内部函数/变量），配 DOM/canvas/localStorage 桩（Proxy 全 no-op ctx、getElementById 缓存同元素），`new Function(...)` 注入桩后执行，断言结果写回 `window.__TEST_RESULTS__`
3. Edge headless（`msedge.exe --headless=new --dump-dom --enable-logging=stderr`）真实运行抓 Uncaught 错误 + DOM 元素存在性

## 调试经验 / 易踩的坑

- **数据三处副本，必须同步**：默认车辆几何参数分散在 4 个位置——游戏段 `DEFAULT_VEHICLE`、`TR/TL` 兼容层、编辑器段 `DEFAULT_VEHICLE`、`TR/TL` 兼容层。任何默认值改动要四处一起改（或抽成单源）。挂车几何 = `d2 + f + br`（铰接点→后轴 + 前悬 + 后悬），调长时**总长守恒**（减 `d2` 必加 `br`）。
- **关卡数据两处真相**：`关卡/*.json` 是磁盘真相，但主页与挑战关用的是 HTML 内硬编码的两处 `BUILTIN_LEVELS`（游戏段 / 编辑器段各一）。改 JSON 后**必须用 `sync_levels.py import` 重新同步**，否则运行时仍是旧值——这是「关卡里定义的还是旧参数」的根因。
  - **致命坑**：同步脚本替换时若把定位 marker `var BUILTIN_LEVELS = [`（含 `[`）与数组字符串（以 `[` 开头）直接拼接，会生成 `[[...]]` 双重嵌套 → `BUILTIN_LEVELS.forEach` 只遍历 1 项、`LEVELS` 只生成 1 个无效关、编辑器看不到内置关。**正确做法**：`replacement = "var BUILTIN_LEVELS = " + array_json + ";"`（marker 不含 `[`），替换后 `json.loads` 校验长度。`sync_levels.py` 已内置该修复 + 校验。
- **输入填充优先 DOM 旧值会覆盖新状态**：「恢复默认 / 继承全局」调用 `rebuild*TrailerFields` 时，挂车字段取 `old[i] || TRAILERS[i]`，其中 `old` 从当前 DOM 输入框读旧值，会**优先于**新默认 → 旧值残留。修复：填充输入时加 `forceDefault` 参数，忽略 DOM 旧值（`fillVehicleInputs(true)` / `rebuildEVehTrailerFields(true)`）。
- **编辑器↔游戏切换的来源标记**：`gameBridge.onActivate(opt)` 按 `opt.fromEditor` / `opt.reloadCustom` / `opt.cancel` 区分三种进入来源，决定「开玩」还是「回主页」。三者混淆会导致「测试进游戏↔游戏返回编辑↔编辑器返回主页」闭环错乱。任一返回入口都要正确设置 `gCameFromEditor`。
- **单文件多 script 段作用域**：游戏段为全局脚本、`semiSwitch` 在末尾，`gameBridge` 须在 `semiSwitch` 调用前已定义（变量提升只管声明，不管赋值时机）。
- **中文文件名**：git/命令行需加引号；`git mv` 改名可保留历史（相似度 >50% 记为 rename），且改名后务必同步文件内硬编码的旧文件名引用（如 `window.open("...v2.x.html")`）与文档。
- **App Inventor 桥接层（`feat/appinventor-bridge`）**：WebView 的 `localStorage` 在 App 内不可靠，桥接层把读写路由到 `WebViewString + TinyDB`。三处易错点——① 写入结构 `{"__semi_ws__":1,"data":mem}`，读取要取 `o.data` 而非 `o.__semi_ws__.data`（`__semi_ws__` 是数字，无 `.data`）；② 写入必须**立即同步** `setWebViewString`，不能依赖防抖/`pagehide`（App 关闭时来不及触发会丢数据）；③ 游戏启动读取是同步的，须用 `SemiStore.whenReady()` 延后到桥接层恢复完成。改动桥接脚本块应**整体重写**并做括号/字符串/注释三态平衡校验，零散 `replace` 容易错配。

## 迭代记录

| 提交 | 内容 |
|---|---|
| `v2.5.1` | fix: **App Inventor 桥接层修复**——修复 `readFromWS` 解析（写入 `{"__semi_ws__":1,"data":mem}`，应取 `o.data`，此前取 `o.__semi_ws__.data` 导致存档永远加载不出）；写入改为**立即同步** `setWebViewString`（不再依赖防抖/`pagehide`，避免 App 关闭时丢数据）；启动读取经 `SemiStore.whenReady()` 延后到恢复完成，消除时序竞争；新增调试浮层（默认关闭，`__dbgOn=true` 可在真机实时打印桥接日志）与 `appinventor-guide.html` 配置/排错文档。版本号升 v2.5.1（文件重命名 `_v2.5.html`→`_v2.5.1.html`，同步 `window.open` 引用与文档） |
| `v2.5.2` | fix: **选关/返回主页关卡指向与开始游戏不一致修复**——通关后点「下一关」仅推进全局 `curLevel` 但未同步选关高亮，返回主页时选关界面指向旧关（如第二关）而「开始游戏」实际进入的是下一关（如第三关）；在「返回主页」与「下一关」两处均调用 `selectLevel(curLevel)`，使选关高亮与开始游戏进入的关卡始终一致。边界安全：末关 `win()` 隐藏「下一关」按钮且 `gNextBtn` 内部 `curLevel < LEVELS.length-1` 守卫，连续通关不会越界；`LEVELS.length` 含自定义/导入关卡，删除关后有夹紧保护。版本号升 v2.5.2（文件重命名 `_v2.5.1.html`→`_v2.5.2.html`，同步 `window.open` 引用与文档） |
| `v2.5` | feat: **全面屏安全边距 + 可调按钮栏距离**——参照 `parking_minitool` 参考版，用 `env(safe-area-inset-*)` 处理灵动岛/Home indicator/圆角安全区；新增两个可调 CSS 变量 `--xb-top-bar`（顶部按钮距离）、`--xb-bottom-bar`（底部按钮距离），**默认 0**（仅用安全距离，不同平台不同）。主页新增「🖥 界面调整」按钮+对话框，顶部/底部按钮距离作为设置项实时生效并 `localStorage` 保存、「恢复默认」；**编辑器抽屉不叠加距离**（页面已应用，嵌套抽屉只留安全区）。**关卡数据**：用户精调 10 关（含车位方向修正）经 `sync_levels.py import` 回写为内置预设；`sync_levels.py` 文件名支持命令行参数/`CT_HTML_FILE` 环境变量。版本号升 v2.5（文件重命名 `_v2.4.html`→`_v2.5.html`） |
| `v2.4` | feat: **停车判定配置**——三种模式：**宽松**（仅末节中心进车位）、**严格**（车身所有实体四角都在车位内）、**自由**（不判定，练习用）；颜色/纹样区分 + 方向判定可选 + 角度阈值（各车厢角度偏差平均值）；编辑器/游戏中均可修改（关卡默认 / 自定义按钮+对话框）、运行中 HUD「⚖ 判定」面板；判定合格后车位变绿保持 1s 弹胜利。UI 打磨：属性按钮自动进选择模式、判定对话框与布局对话框统一样式（顶部居中）、状态栏 `nowrap` 防换行致光标偏移、矩形/圆形绘制起点不吸附网格（角点贴光标）、车位工具强制矩形、外框支持缩放旋转、车位朝向作独立属性、主页导入/导出/取消/删除按钮统一高度+居中+绿色确认导出。**数据真实**——用户精调 10 关（默认严格判定）替换内置预设（游戏+编辑器两处 `BUILTIN_LEVELS`）。**新增 `sync_levels.py`**：默认关卡导入/导出工具，关卡数不硬编码（取 `BUILTIN_LEVELS.length`）。修复致命 bug：`JUDGE_DEFAULT` 未定义致 ReferenceError 车位生成崩溃；`BUILTIN_LEVELS` 替换脚本双重嵌套 `[[...]]` 致编辑器看不到内置关；删除关卡防复活（清 `ct_custom_level`/`ct_edit_level`）；严格判定原只判中心点改为四角。版本号升 v2.4（文件重命名 `_v2.3.html`→`_v2.4.html`，h1 标题加 `.ver-tag` 标签） |
| `v2.2` | feat: 主页导入/导出改为**选择式 + 主页内自定义面板**——导入关卡后先选「JSON 文件 / 文本」，导出关卡勾选后先选「JSON 文件 / 文本」；「从文本导入/导出」不再用独立按钮或弹窗，改为在主页直接展开的文本框面板（导出文本自动尝试写入剪贴板）；移除重复的「导出关卡到文本」「从文本导入关卡」按钮，主页按钮精简为「导入关卡/导出关卡/删除关卡」；版本号升 v2.2（文件重命名 `_v2.1.html`→`_v2.2.html`） |
| `v2.1b` | fix: 默认挂车后悬太短 → 默认参数 `br` 1.2→2.0、`d2` 12.8→12.0（全长 15.5m 不变）；「恢复默认/继承全局」重建挂车字段时忽略 DOM 旧输入（`forceDefault`）修复旧值覆盖；**修复致命 bug**：HTML 内两处硬编码 `BUILTIN_LEVELS` 未与 `关卡/*.json` 同步，导致关卡车辆读到旧参数，已用脚本重新同步 11 内置关 |
| `v2.1` | fix: 编辑器测试↔游戏返回闭环修复（测试进游戏、游戏返回编辑器、编辑器保存/取消返回游戏主页；区分 fromEditor 与 reloadCustom/cancel 来源）；版本号升 v2.1 |
| `12ec3b0` | feat: 车辆设置改为全屏页面（复用游戏运行界面 #gApp 三段式：顶栏HUD/主体两栏/底栏），取代对话框；预览窄列+高度充满；数字输入框 grid 填满、颜色色块紧凑对称 |
| `ae2c4b8` | style: 修改自定义关卡按钮单独配色（柔和紫 #9b7fc2），与车辆设置区分 |
| `4155124` | style: 主页车辆设置/修改关卡按钮改柔和金铜色 #d6a552，突出于深色背景 |
| `8812004` | feat: 内置关卡写入默认车辆定义（三端 4 份数据共 40 关，与 master 默认一致） |
| `ca9d6e9` | feat: 主页车辆设置改大按钮与开始游戏一致 + 车辆参数来源选择（关卡定义/全局定义，localStorage `veh_src`） |
| `f317d49` | refactor: 默认车辆几何参数固定取自 master（TR L:4.0 d1:0.7 Lf:6.0 w:2.4 / TL d2:12.0 w:2.5） |
| `cff42ac` | ui: 车辆参数弹窗重构为紧凑顶栏+两栏布局 |
| `69cf252` | feat: 车辆参数与关卡绑定 + 编辑器可调 + 模型预览 + 拖挂节数 0~5（N 节链式铰接运动学，关卡 vehicle 字段优先于全局） |
| `d7c1aa6` | ui: 车辆参数弹窗改为标准表单布局 |
| `e48b5db` | fix: 新建/修改自定义关卡点返回未保存（saveCurrentLevel + saveAndBack） |
| `9947343` | fix: 游戏批量导入丢关修复；编辑器多关导入弹选择对话框 |
| `b1f6382` | feat: 导出统一为「导出关卡」复选模式（单个/批量） |
| `c92f49b` | feat: 内置关卡替换为用户精调的 10 个关卡（多边形 schema） |
| `905d71c` | ui: 导入按钮去掉 JSON 字样 |
| `f1e80bc` | feat: 关卡导入导出支持 JSON 关卡数组 |
| `7df4d65` | fix: 颜色选择器点一下消失 |
| `2c4a4b1` | feat: 编辑器 ✕ 取消（不保存返回）+ 新建模式默认空白画板 |
| `dfca4c0` | feat: 编辑器返回按钮进顶栏（窄屏可用） |
| `9399281` | feat: 首页新建/修改自定义关卡区分（✏️ 角标） |
| `ce2c8e9` | feat: 编辑器测试直接进关 |
| `2723f24` | feat: 编辑器物体复制/粘贴 |
| `dfb9eff` | fix: 游戏网格彻底跟外框走 |
| `56e4cd3` | fix: 相机取景修复（按外框包围盒） |
| `1c2c2ff` | feat: 网格动态扩展 |
| `5d13e41` | fix: 物体 label 缩小不显示 |
| `d210a28` | feat: 物体标签属性 + 内置 10 关导出 |
| `677e731` | feat: 删除模式自动退出 |
| `48181ba` | ui: 导入/删除提示移到开始面板底部 |
| `ed193eb` | feat: 删除关卡改角标模式 |
| `a419edc` | feat: 通关/删除关卡 |
| `f6bddbb` | fix: 单文件版 bindBtn 改名修复 |
| `d363fc8` | fix: 单文件版初始化崩溃 |
| `b02c8c4` | feat: 单文件版（游戏 + 编辑器同页，取代整合版） |
| ... | 更早：编辑器 VS 重构、多边形关卡系统、视图增强、对比度等 |

## 错误经验记录（本次：文本导入/导出 + 选择式面板）

本次把主页导入/导出改造成「选择式 + 主页内自定义面板」，踩了几个交互/定位坑，逐一记录：

1. **单文件多 IIFE 存在两个同名 `doExportSelected`**（游戏段与编辑器段各一个，分别位于两处 `(function(){...})();` 内）
   - 改「导出」逻辑前先确认目标函数在哪个 IIFE 作用域，别改错副本。主页导出在首个脚本段（`g` 前缀），编辑器导出在第二段（`e` 前缀，读取 `#expList` 的 `.sel`）。两段互不影响，改一段不会破坏另一段。

2. **模态框（`em-modal` position:fixed 覆盖层）在用户环境中显示不可靠**，用户反馈「点导出没有文本框，还是 json 保存对话框」
   - 结论：主页交互若要「可靠可见」，优先用**主页内面板**（与 `gStartPanel`/`gWinPanel` 平级、通过 `style.display` 切换，不依赖 fixed 定位/层级），而不是覆盖层模态框。用户明确要求「文本框是一个自定义的页面」。
   - 做法：新增 `gTextPanel`（导入/导出共用的文本框面板）、`gImportModePanel`（导入方式选择）、`gExportModePanel`（导出方式选择），均挂在 `#gOverlay` 内，显示时 `gStartPanel.style.display="none"`，返回时恢复。

3. **按钮文字/入口的冗余设计反而让用户困惑**
   - 最初同时保留「导出关卡」和「导出关卡到文本」两个按钮，用户点「导出关卡」仍走 json 下载。后改为**统一入口**：点「导出关卡」→ 勾选 → 弹「导出方式」选择（JSON 文件 / 文本）。导入同理（JSON 文件 / 文本）。逻辑收敛、主页更干净，也符合「导出照抄原导出代码，最后一步可选 json 或文本」的意图。

4. **剪贴板写入是异步 + 可能被拒**：`navigator.clipboard.writeText()` 返回 Promise，需 `.catch` 兜底（提示手动复制），且要同时保留「📋 复制」按钮走 `execCommand('copy')` 兼容无 Clipboard API 的环境。

5. **`var gStartPanel` 定义位置晚于引用它的函数**：同 IIFE 内 `var` 提升仅保证声明不报错，但赋值时机在函数执行前完成（回调在用户点击时才运行），故函数内安全。但**事件绑定语句**若在赋值前执行并立即用到元素，会拿到 null——本次 `showImportModePanel` 等在绑定回调内才用 `gStartPanel`，安全。

## 错误经验记录（本次：车辆设置全屏化）

本次将车辆设置从对话框改为全屏页面，踩了多个「CSS 特异性 / 全局规则泄漏」的坑，逐一记录：

1. **全局 `input[type=number] { width:56px }` 泄漏到所有输入框**（最隐蔽）
   - 编辑器工具栏的紧凑样式选择器没限定作用域，对全局所有 `<input type=number>` 生效。
   - 它（0,1,1）与 `.vm-field input { width:100% }`（0,1,1）**特异性相同，但定义位置靠后，CSS 后者胜出**，导致车辆设置的数字输入框被强制 56px，`width:100%`/`flex:1`/grid 全被压死。
   - **教训**：全局元素选择器（`input[type=...]`）务必限定作用域（如 `#editorView input[...]`）；排查「宽度撑不开」先搜是否有全局 `width` 固定值。

2. **`display:contents` 与 flex 嵌套时，子项宽度拉伸不可靠**
   - 用 `display:contents` 让 form 子元素直接参与父级 grid/flex，导致 `.gv-left { flex:1 }` 没真正占满剩余空间。
   - **教训**：要「占满剩余宽度」，用 **CSS Grid 的 `minmax(0, 1fr)`** 比 flex 更可靠（`0` 最小宽度防内容撑开列），且不要依赖 `display:contents` 的拉伸行为。

3. **原生 `<input type=color>` 放进 `38px 1fr 38px auto` 的 grid 单子项容器会溢出**
   - 颜色字段没有 −/+ 步进按钮，但仍包在 `.vm-input-wrap`（grid 结构）里，grid 把 color input 塞进 38px 首列，`width:100%` 溢出，撑出水平滚动条。
   - **教训**：结构不匹配的字段（如纯颜色选择）不要放进「步进按钮网格」，应移出或让容器回退为 block/flex。

4. **原生 color input 色块不对称**
   - 默认 `padding`（容器 4px + swatch-wrapper 2px）让色块居中留白，视觉不对称、不饱满。
   - **教训**：想让色块铺满容器，需同时清空 `::-webkit-color-swatch-wrapper` 的 padding 和容器 padding，色块圆角与容器一致。

## 错误经验记录（本次：方向盘模式 + 布局编辑）

本次新增移动端方向盘模式与布局编辑自定义，踩了多个「事件绑定 / 层级 / 触摸手势」的坑，逐一记录：

1. **`loadLayout` 从 localStorage 读旧格式覆盖整个 `uiLayout`，缺新字段导致后续 `applyLayout` 访问 undefined 抛异常**
   - 新增 `uiLayout.speed/stage/dir/control` 字段时，旧存档里没有这些键，`uiLayout = o` 整体覆盖后 `uiLayout.speed.r` 抛 `TypeError`。
   - **后果**：该错误发生在脚本靠后（布局初始化），**其后所有代码（含关卡渲染）中断**，关卡列表全部消失。
   - **教训**：从 localStorage 读配置务必**逐字段合并默认值**（`def` 兜底），不要整体覆盖；新增字段要同步 loadLayout 的兼容逻辑。

2. **重构时把 `window.addEventListener("pointermove/pointerup", moveEditDrag/endEditDrag)` 丢失**，导致控制元素「虚线框出现但不跟随、且永不消失」
   - `startEditDrag` 被 pointerdown 触发（虚线框=`dragging` class 出现），但 **`moveEditDrag`/`endEditDrag` 从未被绑定**——控制元素不跟随拖动，松手也不移除 dragging。
   - **教训**：事件绑定（尤其 window 级 move/up）改完布局/重构后要**全局搜索确认监听仍存在**；「元素有视觉反馈但不响应」优先查对应事件 handler 是否被绑定。

3. **`pointer-events: none` 父层 + 子元素 `pointer-events: auto` 在覆盖层（`position:absolute; inset:0`）上不可靠**
   - 让 `#gSteerLayer` 为 `pointer-events:none`（穿透画布），期望子元素 `auto` 生效；但点击控制元素区域实际穿透到画布，触发画布拖动而非控制元素拖动。
   - **修复**：`#gSteerLayer` 改 `pointer-events:auto`，画布拖动改为**在该层上做事件委托**，用 `e.target.closest()` 判断是否命中控制元素/面板（是则交由其处理，否则作画布拖动）。
   - **教训**：覆盖层的指针事件用「委托 + 目标判断」比「父 none + 子 auto」可靠。

4. **`#gStage` 的 `transform: translate` 会改变 `getBoundingClientRect()`，被用作控制元素拖动参照导致位置计算错乱**
   - 画布可拖动后 `#gStage` 带 translate，用它当参照算控制元素相对位置会偏移。
   - **教训**：被平移/变换的元素不要用作其它元素的坐标参照；改用固定的容器（如 `#gSteerLayer`，不被 translate）。

5. **移动端拖动画布触发页面滚动（手势冲突）**
   - 画布拖动在 `#gSteerLayer` 上委托，但该层没有 `touch-action:none`，触摸拖动时浏览器默认滚动被触发、pointermove 中断。
   - **修复**：`#gSteerLayer` 加 `touch-action:none`；同时给其中的**布局面板**单独 `touch-action:manipulation`（面板内按钮/滑块正常点击，不受影响）。
   - **教训**：要自绘拖动的覆盖层必须显式 `touch-action:none`，但内部需要点击的控件要单独恢复 `manipulation`。

6. **移动端 `touch-action:none` 区域内按钮的 click 可能不合成，点「完成」没反应**
   - 面板被 `#gSteerLayer` 的 `touch-action:none` 覆盖影响，按钮 click 事件不触发。
   - **修复**：面板 `touch-action:manipulation`，且关键按钮（`#lpDone`）额外监听 `pointerup` 即时响应。

## 错误经验记录（本次：停车判定 + 编辑器打磨 + 真实数据同步 v2.4）

本次实现了完整的停车判定配置 + 编辑器/游戏中动态修改 + 用户精调关卡替换预设，踩了几个「真实数据 vs 代码、字符串拼接、状态回退」的坑，逐一记录：

1. **未定义常量导致 `ReferenceError` 静默崩溃（最隐蔽的「车位无法绘制」根因）**
   - `JUDGE_DEFAULT` 常量在游戏区定义但**编辑器区未定义**，三处使用（车位生成 `JSON.parse(JSON.stringify(JUDGE_DEFAULT))`、属性面板初始化、关卡加载兜底）全在编辑器区。
   - 后果：`rectNew/circleNew/finishDraft` 生成车位时抛 `ReferenceError: JUDGE_DEFAULT is not defined` → `state.bay` 永远不被赋值 → 「车位无法绘制」/「无法选中」。
   - 旧版本（无 judge 字段时）能成功是偶然，添加 `judge` 字段后才暴露。
   - **教训**：跨 IIFE 共享的常量要么**单源**（全局可访问），要么**每个作用域各定义一份**（且保持一致）；定义前先 grep 确认所有使用点。判定这类「跨编辑器+游戏」的功能常量在两区都得有。

2. **Python 脚本字符串拼接产生**双重嵌套**（`[[...]]`）—— 同步关卡脚本的核心 bug**
   - 替换 HTML 内 `BUILTIN_LEVELS` 数组时，把定位 marker `var BUILTIN_LEVELS = [`（**含 `[`**）与 `array_json`（**以 `[` 开头**）直接拼接：
     ```python
     replacement = marker + " " + array_json + end_marker  # end_marker = "\n];"
     # → "var BUILTIN_LEVELS = [ " + "[{...}]" + "\n];" = "var BUILTIN_LEVELS = [[{...}]\n];"
     ```
   - 后果：JS 解析为**外层数组包内层数组**，`BUILTIN_LEVELS.forEach` 只遍历到 1 个元素（内层数组当作 1 个 item），`LEVELS = BUILTIN_LEVELS.map` 只生成 1 个无效关卡。
   - 表现：游戏「只有 1 个关卡」、编辑器「看不到内置关卡」；`json.loads` 解析 2D 数组为 1D 数组时**长度仍为内层数**（混淆）。
   - **教训**：替换时 marker 末字符与 replacement 首字符**不要重叠**——要么 marker 不含 `[`、要么 `replacement = "var BUILTIN_LEVELS = " + array_json + ";"`（去掉 marker 的 `[`，让 array_json 自带）；替换后用 `json.loads` 解析并断言 `len(arr) == N`（期望关卡数），并断言 `all(isinstance(x, dict) for x in arr)`（防止二维嵌套）。

3. **「关卡导入失败」与「数据缺失」是同一根因**：用户精调的关卡 JSON 本身没问题（用编辑器导入内置功能验证正常），问题在**用脚本替换进 BUILTIN_LEVELS 后**的运行时——而双重嵌套 bug 让运行时只看到 1 个关卡（不是失败，是「几乎全无」）。**先验证替换结果再用 git commit**。

4. **状态回退与缓存：版本升级后浏览器缓存旧 JS**
   - 用户反馈「看不到 X」「导入失败」时，**首要怀疑是缓存**（Ctrl+Shift+R），但也要验证**磁盘上文件是否真的被替换成功**。
   - 教训：每次重大修改后用 `git diff` / `git status` 确认改动落盘，再用 `curl` 预览服务器确认服务端返回新版本（这次 `data.count("var BUILTIN_LEVELS = [")` 返回 2、`"10 紧库靠台" in data` True，确认服务器是新版本）。

5. **底栏 `flex-wrap: wrap` 致画布高度变化 → 光标偏移**
   - `#status` 工具提示变长触发换行 → 状态栏从 1 行变 2 行 → 挤压 `#main` → `#stage`/`#cv` 高度变小 → 但编辑器没监听 status 尺寸变化，view 基准未更新 → `toWorld` 映射错位。
   - **修复**：`#status` 改 `flex-wrap: nowrap; overflow: hidden`，hint 用 `text-overflow: ellipsis`；**根治是「画布高度恒定」**，而不是「画布变了再 resize」。
   - 教训：可变的浮动内容（提示、消息、计数）**不能让其影响主布局尺寸**；用 `position: absolute` 或 `nowrap + ellipsis` 隔离。

6. **属性面板依赖 `selected` 显示判定 → 用户没选中时看不到**
   - 修复方法：openProps 时自动选车位（`if (!selected && state.bay) selected = { type: "bay" }`）+ `propsPinned` 防止点画布被收。
   - 教训：用户期望「点开就看到结果」——**主动选择默认值**，别让用户先操作再看到内容。

7. **判定按钮 toggle vs 实时生效 vs 确认/取消的取舍**
   - 用户三次改变主意：toggle + 完成 → toggle + 确认/取消 → 撤销回 toggle + 完成。**每种模式都有 UX 取舍**。
   - 最终（toggle + 实时生效 + 完成关闭）符合「所见即所得」+「轻量」原则；用户也明确表达「撤销不要这次修改」。
   - 教训：**实现前先确认**用户对交互模式的偏好，避免反复返工。

8. **「关卡默认」按钮需要保留原始判定快照**
   - 关卡原始判定（关卡定义）被运行时改过后，需要在 `selectLevel` 时**深拷贝快照**为 `levelJudgeOrig`，「关卡默认」按钮才能恢复到原始值。
   - 教训：提供「重置为默认」时，**初始默认值必须独立保存**，不能从「当前可能已修改的状态」读。

完整历史见 `git log`；每日开发日志见 `.workbuddy/memory/`（不纳入版本控制）。
