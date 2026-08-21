# -*- coding: utf-8 -*-
import io

def prep(s, eol="\r\n"):
    return s.replace("\n", eol)

def patch_file(path, patches, eol="\r\n"):
    with io.open(path, "r", encoding="utf-8", newline="") as f:
        content = f.read()
    out = content
    for old, new, desc in patches:
        o, n = prep(old, eol), prep(new, eol)
        if n in out:
            print("SKIP  %s" % desc); continue
        cnt = out.count(o)
        if cnt == 1:
            out = out.replace(o, n)
            print("OK    %s" % desc)
        else:
            print("FAIL  %s (%d hits)" % (desc, cnt))
    if out != content:
        with io.open(path, "w", encoding="utf-8", newline="") as f:
            f.write(out)
        print("WROTE %s" % path)

# ---- v1.0 drawTruck 前桥（多一行「前桥(转向)：阿克曼几何」注释）----
v10_front_old = """    var th0 = s.th[0];
    var halfW1 = TR.w / 2 - 0.05;
    // 前桥(转向)：阿克曼几何
    // 前桥：车厢内（车厢到 Lf/2，避免视觉上伸出红色车厢外）
    // 前桥(转向)：后轴 + 第五轮(d1) + 轴距 L（真实轮距=物理轴距，前轮在车头鼻子下）
    // 前桥(转向)：cab 中心 + L/2（= 后轴 + 轴距 L，轴距参数生效）
    var axX = cab.cx + (TR.L / 2) * Math.cos(cab.ang), axY = cab.cy + (TR.L / 2) * Math.sin(cab.ang);"""
v10_front_new = """    var th0 = s.th[0];
    var halfW1 = TR.w / 2 - 0.05;
    // 前桥(转向)：阿克曼几何
    // 前桥(转向)：后轴 + 轴距 L（物理轴距 = 视觉轴距，L 参数生效；前悬 = Lf - L）
    var axX = s.x + TR.L * Math.cos(th0), axY = s.y + TR.L * Math.sin(th0);"""

# ---- editor.html drawStartTruck 前后桥（注释排版不同）----
ed_start_old = """    var halfW1 = v.TR.w / 2 - 0.05;
    // 后桥：车厢后部内（后轴略前 0.1）
    // 后桥：第五轮位置（后轴前 d1）
    // 后桥：车厢后部内（后轴略前 0.1）
    drawAxleAt(st.x + 0.1 * cx, st.y + 0.1 * cy, th, halfW1, 0.9, 0.45);
    // 前桥(转向)：第五轮 + 轴距 L（真实轮距=物理轴距）
    // 前桥(转向)：车厢内（车厢到 Lf/2）
    drawAxleAt(st.x + (v.TR.Lf/2 - 0.5) * cx, st.y + (v.TR.Lf/2 - 0.5) * cy, th, halfW1, 0.9, 0.45);"""
ed_start_new = """    var halfW1 = v.TR.w / 2 - 0.05;
    // 后桥：后轴位置（车厢后端内侧 0.3，与游戏一致）
    drawAxleAt(st.x + 0.3 * cx, st.y + 0.3 * cy, th, halfW1, 0.9, 0.45);
    // 前桥(转向)：后轴 + 轴距 L（与游戏一致，L 参数生效）
    drawAxleAt(st.x + v.TR.L * cx, st.y + v.TR.L * cy, th, halfW1, 0.9, 0.45);"""

patch_file(r"C:\Users\wwwym\WorkBuddy\倒车模拟\半挂车倒车模拟_v1.0.html",
           [(v10_front_old, v10_front_new, "v10 drawTruck 前桥=后轴+L")])
patch_file(r"C:\Users\wwwym\WorkBuddy\倒车模拟\editor.html",
           [(ed_start_old, ed_start_new, "ed drawStartTruck 前后桥=后轴+L/0.3")])
