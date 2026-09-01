---
name: semi-version-bump
description: 半挂车倒车模拟单文件 HTML 项目的版本递增标准流程。当用户要求"递增版本""升级版本号""发版""bump 版本""版本+提交"时使用，自动执行 git mv 重命名主文件、同步主文件内三处版本号、同步 app inventor/index.html、更新 README 与 appinventor-guide 文档引用、更新记忆中的主文件名，并提交（仅版本相关文件，不碰用户其它未提交改动）。
---

# 半挂车倒车模拟 · 版本递增 SOP

## 目的
把每次发版（`vX.Y.Z` 补丁号 +1）的重复操作固化，避免重新分析版本号在各文件中的引用分布与遗漏同步。

## 何时使用
用户提出以下意图、且项目为半挂车倒车模拟单文件 HTML（路径含 `半挂车倒车模拟/原版/倒车模拟`）时触发：
- "递增版本"、"版本升 vX"、"升级版本号"、"发版"、"bump 版本"
- "递增版本并/和提交"

## 关键事实（项目约定，详见 README 第16/81/97行）
- 唯一交付物：单文件 HTML，文件名带版本号 `半挂车倒车模拟_vX.Y.Z.html`。
- 版本升级**惯例 = `git mv` 重命名文件**（不是原地改版本号）；git 记为 rename，保留历史。
- 版本号同时出现在主文件三处：`<title>`、`h1` 旁的 `.ver-tag`、文件内 `window.open("...vX.Y.Z.html")` 自引用。
- `app inventor/index.html` 是主文件的副本（App Inventor WebViewer 经 `file:///android_asset/index.html` 加载），每次改动须 `cp` 整体同步，不必逐处改。
- `sync_levels.py` 的 `DEFAULT_HTML_NAME` 按文档「无需改脚本，用命令行参数 / `CT_HTML_FILE` 环境变量指定新文件名即可」，**版本递增时故意不改它**，避免连带用户未提交的脚本改动；需要时用 `sync_levels.py import 半挂车倒车模拟_vX.Y.Z.html`。
- 记忆（memory）中保存了主文件名引用（标题如「App Inventor 同步主文件规则」），版本递增后须同步更新，否则后续会话会用错文件名 / cp 命令。

## 标准流程（SOP）
1. **取当前版本号**：搜索主文件内 `<span class="ver-tag">` 或 `window.open("半挂车倒车模拟_v` 取到当前 `vX.Y.Z`，补丁号 +1 得新版本 `v(X).(Y).(Z+1)`。
2. **扫描引用范围**：`search_content` 搜旧版本串（如 `v2.5.2`）确认出现文件——主 HTML（title/ver-tag/window.open 三处）、`app inventor/index.html`（副本，稍后整体 cp）、`README.md`（文件名引用 3 处 + 迭代记录表需追加新行）、`appinventor-guide.html`（文件名 + 版本号共 5 处）。
3. **git mv 重命名主文件**：`git mv "半挂车倒车模拟_v旧.html" "半挂车倒车模拟_v新.html"`（中文名加引号）。
4. **更新主文件内版本号**（在新路径上）：用 `replace_all` 将 `v旧` → `v新`，一次性覆盖 title / ver-tag / window.open 三处（主文件内仅这 3 处含完整版本串，安全）。
5. **同步 app inventor 副本**：`cp "半挂车倒车模拟_v新.html" "app inventor/index.html"`。
6. **更新 README.md**：
   - 用 `replace_all` 仅替换文件名串 `半挂车倒车模拟_v旧.html` → `半挂车倒车模拟_v新.html`（覆盖文件清单表、开发流程、默认名回退 3 处）；**切勿**用 `replace_all` 替换裸 `v旧`，否则会误改迭代记录表中历史版本的 `vX` 标签。
   - 在迭代记录表（`## 迭代记录` 表格）顶部，紧接上一版本行之后追加新行 `| \`v新\` | <本次改动摘要，仿历史条目写法：fix/feat 标签 + 要点 + 「版本号升 v新（文件重命名 _v旧.html→_v新.html，同步 window.open 引用与文档）」> |`。old_str 取上一版本整行以保证唯一且不丢失历史，new_str = 原行 + 换行 + 新行。
7. **更新 appinventor-guide.html**：`replace_all` 将 `v旧` → `v新`，覆盖文件名（5 处）与文末「版本 vX」字样。
8. **更新记忆**：搜索记忆中引用旧主文件名的条目（标题含「App Inventor 同步主文件规则」之类），用 `update_memory` 把其中的文件名与 cp 命令 `v旧` → `v新`。
9. **提交**：`git add` 仅本次相关文件（主文件新名、`app inventor/index.html`、`README.md`、`appinventor-guide.html`），`git commit`。`git mv` 已让 git 记为 rename，只需 add 新文件名。`git commit` 信息用 `chore: 版本升 v新 并<本次修复/改动>` 风格。
   - **不要** `git add` 用户其它未提交改动（关卡 `关卡/*.json`、`sync_levels.py`、`.workbuddy/memory` 等）。

## 边界与陷阱
- 若本次版本递增**伴随逻辑改动**（如修复选关 / 返回主页 `curLevel` 指向不一致），先验证边界：末关 `win()` 隐藏「下一关」按钮 + `gNextBtn` 内部 `curLevel < LEVELS.length-1` 守卫，确保连续通关 / 末关不会越界；`LEVELS.length` 含自定义关卡，删除关后有夹紧。
- `app inventor/` 下 `.DS_Store` 与 `.apk` 已在忽略规则内，提交时不要纳入。
- 提交后 `git status --short` 应只剩用户其它未跟踪 / 未提交文件；`grep -c "v新" "app inventor/index.html"` 应为 3（title/ver-tag/window.open）。

## 验证清单
- [ ] 主文件已 `git mv` 到新版本名，且 `git show --stat HEAD` 显示 rename
- [ ] 主文件内 `<title>` / `.ver-tag` / `window.open` 三处均为 `v新`
- [ ] `app inventor/index.html` 已 cp 且版本号一致
- [ ] `README.md` 文件名引用 3 处 + 迭代记录表新行已更新；历史版本标签未被误改
- [ ] `appinventor-guide.html` 文件名与版本号已更新
- [ ] 记忆中主文件名引用已更新
- [ ] 提交仅含版本相关文件，未误带用户其它改动
