# -*- coding: utf-8 -*-
"""
默认关卡 导入/导出 工具
========================
在 HTML 内两处 `BUILTIN_LEVELS`（游戏区 + 编辑器区）与 `关卡/` 目录 JSON 之间同步。
关卡数量不硬编码，始终取 `BUILTIN_LEVELS.length`。

用法：
    python sync_levels.py export [HTML文件]   # 从 HTML 的 BUILTIN_LEVELS 导出到 关卡/N_名称.json
    python sync_levels.py import [HTML文件]   # 从 关卡/*.json（按数字前缀排序）回写 HTML 两处 BUILTIN_LEVELS

HTML 文件名优先级：
    1) 命令行第二个位置参数（如 sync_levels.py import 半挂车倒车模拟_v2.5.html）
    2) 局部环境变量 CT_HTML_FILE（如 set CT_HTML_FILE=半挂车倒车模拟_v2.5.html）
    3) 回退默认 半挂车倒车模拟_v2.5.html
版本升级重命名文件时，改回退值即可，或在命令行/环境变量指定新文件名，无需改脚本逻辑。

依赖：Python 3.6+（标准库即可，无需第三方）
"""
import argparse
import json
import os
import re

BASE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_HTML_NAME = "半挂车倒车模拟_v2.5.html"
LEVELS_DIR = os.path.join(BASE, "关卡")

MARKER = "var BUILTIN_LEVELS = ["
END_MARKER = "];"


def nat_key(path):
    """按文件名开头的数字自然排序（1,2,...,10），避免 10 排到 2 前"""
    m = re.match(r"(\d+)", os.path.basename(path))
    return int(m.group(1)) if m else 999


def find_builtin_blocks(content):
    """返回 [(start, end_end)] 所有 BUILTIN_LEVELS 数组的替换区间（含结束分号）"""
    blocks = []
    idx = 0
    while True:
        start = content.find(MARKER, idx)
        if start < 0:
            break
        end = content.find(END_MARKER, start)
        if end < 0:
            raise SystemExit("ERROR: 未找到 BUILTIN_LEVELS 结束标记 (start=%d)" % start)
        blocks.append((start, end + len(END_MARKER)))
        idx = end + len(END_MARKER)
    return blocks


def parse_builtin(content):
    """从 HTML 提取第一处 BUILTIN_LEVELS 并解析为对象列表"""
    blocks = find_builtin_blocks(content)
    if not blocks:
        raise SystemExit("ERROR: HTML 中未找到 BUILTIN_LEVELS")
    # blocks[0][0] 指向 'var BUILTIN_LEVELS = [' 的 'v'；marker 已含数组开头 '['，
    # 所以从 blocks[0][0] + MARKER.index('[') 处（'['）截取到数组结束 ']'，再去掉尾部 ';'
    stmt = content[blocks[0][0] + MARKER.index("["):blocks[0][1]].strip().rstrip(";").strip()
    arr = json.loads(stmt)
    if not isinstance(arr, list):
        raise SystemExit("ERROR: BUILTIN_LEVELS 不是数组")
    return arr


def resolve_html(args_html):
    """解析 HTML 文件路径：命令行参数 > 环境变量 CT_HTML_FILE > 默认名"""
    name = args_html or os.environ.get("CT_HTML_FILE") or DEFAULT_HTML_NAME
    if os.path.isabs(name):
        return name
    return os.path.join(BASE, name)


def export_levels(html):
    content = open(html, encoding="utf-8").read()
    arr = parse_builtin(content)
    os.makedirs(LEVELS_DIR, exist_ok=True)
    n = len(arr)
    for i, lvl in enumerate(arr, 1):
        title = lvl.get("name") or "level"
        title = re.sub(r"^\d+\s*", "", title)   # 去掉开头的序号（"1 "→""），避免文件名序号重复
        title = title.replace(" ", "_")
        title = re.sub(r"[\\/:*?\"<>|]", "", title)   # 清理文件名非法字符
        fpath = os.path.join(LEVELS_DIR, "%d_%s.json" % (i, title))
        with open(fpath, "w", encoding="utf-8") as f:
            json.dump(lvl, f, ensure_ascii=False, indent=2)
        print("导出 %s" % os.path.basename(fpath))
    print("完成：共 %d 关（取自 BUILTIN_LEVELS.length）" % n)


def import_levels(html):
    files = sorted(
        [os.path.join(LEVELS_DIR, f) for f in os.listdir(LEVELS_DIR) if f.endswith(".json")],
        key=nat_key,
    )
    if not files:
        raise SystemExit("ERROR: 关卡/ 目录下没有 JSON 文件")
    levels = []
    for f in files:
        with open(f, encoding="utf-8") as fp:
            levels.append(json.load(fp))
    array_json = json.dumps(levels, ensure_ascii=False, separators=(",", ":"))
    n = len(levels)

    content = open(html, encoding="utf-8").read()
    blocks = find_builtin_blocks(content)
    if len(blocks) != 2:
        raise SystemExit("ERROR: 期望 2 处 BUILTIN_LEVELS，实际 %d 处" % len(blocks))
    # 从后往前替换，避免索引失效；replacement 不再含 marker 的 '['（防双重嵌套）
    replacement = "var BUILTIN_LEVELS = " + array_json + ";"
    for start, end_end in reversed(blocks):
        content = content[:start] + replacement + content[end_end:]

    # 校验：解析后应为 n 个对象的一维数组
    verify = parse_builtin(content)
    if len(verify) != n or not all(isinstance(x, dict) for x in verify):
        raise SystemExit("ERROR: 替换后校验失败，已中止写盘")

    with open(html, "w", encoding="utf-8") as fp:
        fp.write(content)
    print("完成：回写 %d 关（按关卡目录文件数）到 HTML 两处 BUILTIN_LEVELS" % n)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(prog="sync_levels.py", description="默认关卡导入/导出工具")
    parser.add_argument("cmd", choices=["export", "import"], help="export=HTML→关卡/，import=关卡/→HTML")
    parser.add_argument("html", nargs="?", default=None,
                        help="HTML 文件名（可省略；缺省用环境变量 CT_HTML_FILE 或默认名）")
    args = parser.parse_args()
    html_path = resolve_html(args.html)
    if not os.path.exists(html_path):
        raise SystemExit("ERROR: HTML 文件不存在：%s（可用命令行参数或 CT_HTML_FILE 指定）" % html_path)
    if args.cmd == "export":
        export_levels(html_path)
    else:
        import_levels(html_path)
