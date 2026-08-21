# -*- coding: utf-8 -*-
# 车头几何重设计补丁：统一参数语义
#   - L(轴距): 前桥 = 后轴 + L（物理=视觉，参数生效）
#   - Lf(车头长度): 车厢 = [后轴, 后轴+Lf]，前悬 = Lf - L（有定义）
#   - d1(第五轮): 后轴向拖挂侧偏置（向后为正），物理+绘制同步翻转
import io, sys

def prep(s, eol="\r\n"):
    return s.replace("\n", eol)

def patch_file(path, patches, eol="\r\n"):
    with io.open(path, "r", encoding="utf-8", newline="") as f:
        content = f.read()
    out = content
    results = []
    for old, new, desc, replace_all in patches:
        o, n = prep(old, eol), prep(new, eol)
        if n in out:
            results.append("SKIP  %s (already applied)" % desc)
            continue
        cnt = out.count(o)
        if cnt == 0:
            results.append("FAIL  %s (not found)" % desc)
        elif cnt == 1 or replace_all:
            out = out.replace(o, n)
            results.append("OK    %s (%d hit)" % (desc, cnt))
        else:
            results.append("FAIL  %s (found %d, need replace_all)" % (desc, cnt))
    if out != content:
        with io.open(path, "w", encoding="utf-8", newline="") as f:
            f.write(out)
        results.append("WROTE %s" % path)
    else:
        results.append("NOCHG %s" % path)
    return results

EOL = "\r\n"

# ================= 通用片段 =================
KIN_STEP_OLD = """    var Hx = state.v * Math.cos(th0) - TR.d1 * th0dot * Math.sin(th0);
    var Hy = state.v * Math.sin(th0) + TR.d1 * th0dot * Math.cos(th0);"""
KIN_STEP_NEW = """    var Hx = state.v * Math.cos(th0) + TR.d1 * th0dot * Math.sin(th0); // 第五轮在后轴后方 d1（向后为正）
    var Hy = state.v * Math.sin(th0) - TR.d1 * th0dot * Math.cos(th0);"""

KIN_PRED_OLD = """      var Hx = vAssumed * Math.cos(th0) - TR.d1 * th0dot * Math.sin(th0);
      var Hy = vAssumed * Math.sin(th0) + TR.d1 * th0dot * Math.cos(th0);"""
KIN_PRED_NEW = """      var Hx = vAssumed * Math.cos(th0) + TR.d1 * th0dot * Math.sin(th0);
      var Hy = vAssumed * Math.sin(th0) - TR.d1 * th0dot * Math.cos(th0);"""

RIGGEOM_OLD = """    var H0x = s.x + TR.d1 * Math.cos(th0), H0y = s.y + TR.d1 * Math.sin(th0); // 第五轮（首节前铰接点）
    var cabL = Math.max(TR.Lf, TR.L + 1);                       // 车厢长：至少容纳轴距 L + 前后悬
    var cabCX = s.x + (TR.L / 2) * Math.cos(th0);               // 车厢中心：后轴 + L/2（前后桥对称）
    var cabCY = s.y + (TR.L / 2) * Math.sin(th0);
    var cabTailX = cabCX - (cabL / 2) * Math.cos(th0), cabTailY = cabCY - (cabL / 2) * Math.sin(th0);
    units.push({ type: "cab", cx: cabCX, cy: cabCY, ang: th0, L: cabL, W: TR.w,
      front: { x: H0x, y: H0y }, tail: { x: cabTailX, y: cabTailY } });"""
RIGGEOM_NEW = """    // 参考点 = 后轴（state 原点，自行车模型）
    // 第五轮（首节前铰点）：后轴向拖挂侧偏置 d1（向后为正）
    var H0x = s.x - TR.d1 * Math.cos(th0), H0y = s.y - TR.d1 * Math.sin(th0);
    // 车头：车厢 = [后轴, 后轴+Lf]，前悬 = Lf - 轴距 L（有定义）
    var cabCX = s.x + (TR.Lf / 2) * Math.cos(th0);
    var cabCY = s.y + (TR.Lf / 2) * Math.sin(th0);
    var cabTailX = s.x, cabTailY = s.y;                         // 车厢后端 = 后轴
    units.push({ type: "cab", cx: cabCX, cy: cabCY, ang: th0, L: TR.Lf, W: TR.w,
      front: { x: H0x, y: H0y }, tail: { x: cabTailX, y: cabTailY } });"""

FRONT_AX_OLD = """    var th0 = s.th[0];
    var halfW1 = TR.w / 2 - 0.05;
    // 前桥：车厢内（车厢到 Lf/2，避免视觉上伸出红色车厢外）
    // 前桥(转向)：后轴 + 第五轮(d1) + 轴距 L（真实轮距=物理轴距，前轮在车头鼻子下）
    // 前桥(转向)：cab 中心 + L/2（= 后轴 + 轴距 L，轴距参数生效）
    var axX = cab.cx + (TR.L / 2) * Math.cos(cab.ang), axY = cab.cy + (TR.L / 2) * Math.sin(cab.ang);"""
FRONT_AX_NEW = """    var th0 = s.th[0];
    var halfW1 = TR.w / 2 - 0.05;
    // 前桥(转向)：后轴 + 轴距 L（物理轴距 = 视觉轴距，L 参数生效；前悬 = Lf - L）
    var axX = s.x + TR.L * Math.cos(th0), axY = s.y + TR.L * Math.sin(th0);"""

REAR_AX_OLD = """    // 后桥：车厢后部内（后轴略前 0.1）
    // 后桥：第五轮位置（后轴前 d1）
    // 后桥：cab 中心 - L/2（= 后轴）
    drawAxle(cab.cx - (TR.L / 2) * Math.cos(cab.ang), cab.cy - (TR.L / 2) * Math.sin(cab.ang), th0, halfW1, 0.9, 0.45);"""
REAR_AX_NEW = """    // 后桥：后轴位置（车厢后端内侧 0.3，纯视觉内收；物理后轴 = state 原点）
    drawAxle(s.x + 0.3 * Math.cos(th0), s.y + 0.3 * Math.sin(th0), th0, halfW1, 0.9, 0.45);"""

HITCH_OLD = """    // 第五轮连接：连接杆（车头内）到车头后端，铰链圆点画在车头后端（可见）
    var hS = W2S(cab.front.x, cab.front.y);
    var cT = W2S(cab.tail.x, cab.tail.y);
    ctx.strokeStyle = "#4a5560"; ctx.lineWidth = 3;
    ctx.beginPath(); ctx.moveTo(hS.x, hS.y); ctx.lineTo(cT.x, cT.y); ctx.stroke();
    // 铰链圆点画在车头前部（第五轮/挂车连接点，靠前）
    ctx.fillStyle = "#222"; ctx.beginPath(); ctx.arc(hS.x, hS.y, 4, 0, 7); ctx.fill();"""
HITCH_NEW = """    // 第五轮连接：连接杆（第五轮→车厢后端），铰链圆点画在第五轮（后轴后方 d1）
    var hS = W2S(cab.front.x, cab.front.y);
    var cT = W2S(cab.tail.x, cab.tail.y);
    ctx.strokeStyle = "#4a5560"; ctx.lineWidth = 3;
    ctx.beginPath(); ctx.moveTo(hS.x, hS.y); ctx.lineTo(cT.x, cT.y); ctx.stroke();
    ctx.fillStyle = "#222"; ctx.beginPath(); ctx.arc(hS.x, hS.y, 4, 0, 7); ctx.fill();"""

PREV_WHEEL_OLD = """    if (units.length > 0) {
      // 车头车轮（与游戏 drawTruck 一致）：前桥 + 后桥，均在车厢内
      // 车头车轮：前桥 = 中心+L/2（=后轴+轴距 L，轴距生效）、后桥 = 中心-L/2（=后轴）
      drawAx(units[0].cx + (TR.L / 2) * Math.cos(units[0].ang), units[0].cy + (TR.L / 2) * Math.sin(units[0].ang), units[0].W);
      drawAx(units[0].cx - (TR.L / 2) * Math.cos(units[0].ang), units[0].cy - (TR.L / 2) * Math.sin(units[0].ang), units[0].W);"""
PREV_WHEEL_NEW = """    if (units.length > 0) {
      // 车头车轮（与游戏 drawTruck 一致）：前桥 = 后轴 + 轴距 L（输入值实时生效）、后桥 = 后轴 + 0.3
      var cth = units[0].ang;
      drawAx(0 + L * Math.cos(cth), 0 + L * Math.sin(cth), units[0].W);
      drawAx(0 + 0.3 * Math.cos(cth), 0 + 0.3 * Math.sin(cth), units[0].W);"""

EPREV_WHEEL_OLD = """    if (units.length > 0) {
      // 车头车轮（与游戏 drawTruck 一致）：前桥 + 后桥，均在车厢内
      // 车头车轮：前桥 = 中心+L/2（=后轴+轴距 L，轴距生效）、后桥 = 中心-L/2（=后轴）
      drawAx(units[0].cx + (L / 2) * Math.cos(units[0].ang), units[0].cy + (L / 2) * Math.sin(units[0].ang), units[0].W);
      drawAx(units[0].cx - (L / 2) * Math.cos(units[0].ang), units[0].cy - (L / 2) * Math.sin(units[0].ang), units[0].W);"""
EPREV_WHEEL_NEW = """    if (units.length > 0) {
      // 车头车轮（与游戏 drawTruck 一致）：前桥 = 后轴 + 轴距 L、后桥 = 后轴 + 0.3
      var cth = units[0].ang;
      drawAx(0 + L * Math.cos(cth), 0 + L * Math.sin(cth), units[0].W);
      drawAx(0 + 0.3 * Math.cos(cth), 0 + 0.3 * Math.sin(cth), units[0].W);"""

EPREV_GEOM_OLD = """    var units = [];
    var pfY = d1;  // 第五轮（首节前铰点），纵向绘制：车头朝上，挂车依次向下延伸
    var cabL = Math.max(Lf, L + 1);
    units.push({ cx: 0, cy: L / 2, ang: Math.PI / 2, L: cabL, W: wCab, type: "cab", front: { x: 0, y: pfY }, tail: { x: 0, y: L / 2 - cabL / 2 } });"""
EPREV_GEOM_NEW = """    var units = [];
    var pfY = -d1;  // 第五轮（首节前铰点）：后轴向后偏置 d1；纵向绘制车头朝上，负 y = 拖挂侧
    var cabL = Lf;  // 车头长：后轴 → 前端（前悬 = Lf - L）
    units.push({ cx: 0, cy: Lf / 2, ang: Math.PI / 2, L: cabL, W: wCab, type: "cab", front: { x: 0, y: pfY }, tail: { x: 0, y: 0 } });"""

EPREV_HITCH_OLD = """    // 铰链：连接杆（车头内）到车头后端，圆点画在车头后端（可见）
    var hs = P(units[0].front);
    var cT = P(units[0].tail);
    pctx.strokeStyle = "#4a5560"; pctx.lineWidth = 3;
    pctx.beginPath(); pctx.moveTo(hs.x, hs.y); pctx.lineTo(cT.x, cT.y); pctx.stroke();
    // 铰链圆点画在车头前部（第五轮/挂车连接点，靠前）
    pctx.fillStyle = "#222"; pctx.beginPath(); pctx.arc(hs.x, hs.y, 4, 0, 7); pctx.fill();"""
EPREV_HITCH_NEW = """    // 铰链：连接杆（第五轮→车厢后端），圆点画在第五轮（后轴后方 d1）
    var hs = P(units[0].front);
    var cT = P(units[0].tail);
    pctx.strokeStyle = "#4a5560"; pctx.lineWidth = 3;
    pctx.beginPath(); pctx.moveTo(hs.x, hs.y); pctx.lineTo(cT.x, cT.y); pctx.stroke();
    pctx.fillStyle = "#222"; pctx.beginPath(); pctx.arc(hs.x, hs.y, 4, 0, 7); pctx.fill();"""

EEHITCH_OLD = """    // 铰链：连接杆（车头内）到车头后端，圆点画在车头后端（可见）
    var hs = P(units[0].front);
    var cT = P(units[0].tail);
    ePctx.strokeStyle = "#4a5560"; ePctx.lineWidth = 3;
    ePctx.beginPath(); ePctx.moveTo(hs.x, hs.y); ePctx.lineTo(cT.x, cT.y); ePctx.stroke();
    // 铰链圆点画在车头前部（第五轮/挂车连接点，靠前）
    ePctx.fillStyle = "#222"; ePctx.beginPath(); ePctx.arc(hs.x, hs.y, 4, 0, 7); ePctx.fill();"""
EEHITCH_NEW = """    // 铰链：连接杆（第五轮→车厢后端），圆点画在第五轮（后轴后方 d1）
    var hs = P(units[0].front);
    var cT = P(units[0].tail);
    ePctx.strokeStyle = "#4a5560"; ePctx.lineWidth = 3;
    ePctx.beginPath(); ePctx.moveTo(hs.x, hs.y); ePctx.lineTo(cT.x, cT.y); ePctx.stroke();
    ePctx.fillStyle = "#222"; ePctx.beginPath(); ePctx.arc(hs.x, hs.y, 4, 0, 7); ePctx.fill();"""

START_HX_OLD = """    var Hx = st.x + v.TR.d1 * cx, Hy = st.y + v.TR.d1 * cy;      // 第五轮（首节前铰点）"""
START_HX_NEW = """    var Hx = st.x - v.TR.d1 * cx, Hy = st.y - v.TR.d1 * cy;      // 第五轮（后轴向后 d1）"""

START_AX_OLD = """    var halfW1 = v.TR.w / 2 - 0.05;
    // 后桥：第五轮位置（后轴前 d1）
    // 后桥：车厢后部内（后轴略前 0.1）
    drawAxleAt(st.x + 0.1 * cx, st.y + 0.1 * cy, th, halfW1, 0.9, 0.45);
    // 前桥：车厢内（车厢到 Lf/2）
    // 前桥(转向)：第五轮 + 轴距 L（真实轮距=物理轴距）
    // 前桥(转向)：车厢内（车厢到 Lf/2）
    drawAxleAt(st.x + (v.TR.Lf/2 - 0.5) * cx, st.y + (v.TR.Lf/2 - 0.5) * cy, th, halfW1, 0.9, 0.45);"""
START_AX_NEW = """    var halfW1 = v.TR.w / 2 - 0.05;
    // 后桥：后轴位置（车厢后端内侧 0.3，与游戏一致）
    drawAxleAt(st.x + 0.3 * cx, st.y + 0.3 * cy, th, halfW1, 0.9, 0.45);
    // 前桥(转向)：后轴 + 轴距 L（与游戏一致，L 参数生效）
    drawAxleAt(st.x + v.TR.L * cx, st.y + v.TR.L * cy, th, halfW1, 0.9, 0.45);"""

TRUCKHULL_OLD = """    var Hx = st.x + TR.d1 * d1x, Hy = st.y + TR.d1 * d1y;"""
TRUCKHULL_NEW = """    var Hx = st.x - TR.d1 * d1x, Hy = st.y - TR.d1 * d1y;"""

HITPOLY_OLD = """    var Hx = st.x + TR.d1*Math.cos(st.th1), Hy = st.y + TR.d1*Math.sin(st.th1);"""
HITPOLY_NEW = """    var Hx = st.x - TR.d1*Math.cos(st.th1), Hy = st.y - TR.d1*Math.sin(st.th1);"""

BOUNDS_OLD = """        if (cs[i].x < minx) minx = cs[i].x; if (cs[i].x > maxx) maxx = cs[i].x;
        if (cs[i].y < miny) miny = cs[i].y; if (cs[i].y > maxy) maxy = cs[i].y;
      }
    }"""
BOUNDS_NEW = """        if (cs[i].x < minx) minx = cs[i].x; if (cs[i].x > maxx) maxx = cs[i].x;
        if (cs[i].y < miny) miny = cs[i].y; if (cs[i].y > maxy) maxy = cs[i].y;
      }
    }
    // 第五轮连接点纳入包围盒（无挂车时避免铰链圆点被裁掉）
    if (units.length > 0) { var _f = units[0].front; if (_f.x < minx) minx = _f.x; if (_f.x > maxx) maxx = _f.x; if (_f.y < miny) miny = _f.y; if (_f.y > maxy) maxy = _f.y; }"""

BOUNDS2_OLD = """        if (cs[i2].x < minx) minx = cs[i2].x; if (cs[i2].x > maxx) maxx = cs[i2].x;
        if (cs[i2].y < miny) miny = cs[i2].y; if (cs[i2].y > maxy) maxy = cs[i2].y;
      }
    }"""
BOUNDS2_NEW = """        if (cs[i2].x < minx) minx = cs[i2].x; if (cs[i2].x > maxx) maxx = cs[i2].x;
        if (cs[i2].y < miny) miny = cs[i2].y; if (cs[i2].y > maxy) maxy = cs[i2].y;
      }
    }
    // 第五轮连接点纳入包围盒（无挂车时避免铰链圆点被裁掉）
    if (units.length > 0) { var _f = units[0].front; if (_f.x < minx) minx = _f.x; if (_f.x > maxx) maxx = _f.x; if (_f.y < miny) miny = _f.y; if (_f.y > maxy) maxy = _f.y; }"""

SAVE_CHK_OLD = """    if (!(nT >= 0 && nT <= 5)) { vehMsg.textContent = "挂车节数需为 0~5 的整数"; return; }
    TR.Lf = Lf;"""
SAVE_CHK_NEW = """    if (!(nT >= 0 && nT <= 5)) { vehMsg.textContent = "挂车节数需为 0~5 的整数"; return; }
    if (!(Lf > L)) { vehMsg.textContent = "车头长度需大于轴距（前轮才能在车厢内，前悬 = Lf - L）"; return; }
    TR.Lf = Lf;"""

ESAVE_CHK_OLD = """    if (!(nT >= 0 && nT <= 5)) { eVehMsg.textContent = "挂车节数需为 0~5 的整数"; return; }
    state.vehicle = { cab: { L: L, d1: d1, Lf: Lf, w: wCab }, trailer: { d2: d2, w: wTrail }, trailers: nT };"""
ESAVE_CHK_NEW = """    if (!(nT >= 0 && nT <= 5)) { eVehMsg.textContent = "挂车节数需为 0~5 的整数"; return; }
    if (!(Lf > L)) { eVehMsg.textContent = "车头长度需大于轴距（前轮才能在车厢内，前悬 = Lf - L）"; return; }
    state.vehicle = { cab: { L: L, d1: d1, Lf: Lf, w: wCab }, trailer: { d2: d2, w: wTrail }, trailers: nT };"""

D1_COMMENT_OLD = """    d1: 0.7,                 // 后轴 -> 第五轮(牵引销) 距离"""
D1_COMMENT_NEW = """    d1: 0.7,                 // 后轴 -> 第五轮(牵引销)，向后为正（拖挂侧）"""

# ================= 单文件版（游戏段 + 编辑器段） =================
sf_path = r"C:\Users\wwwym\WorkBuddy\倒车模拟\半挂车倒车模拟_单文件版.html"
sf_patches = [
    (KIN_STEP_OLD, KIN_STEP_NEW, "sf step() d1 翻转", False),
    (KIN_PRED_OLD, KIN_PRED_NEW, "sf predict() d1 翻转", False),
    (RIGGEOM_OLD, RIGGEOM_NEW, "sf rigGeom 车厢=[0,Lf] 第五轮向后", False),
    (FRONT_AX_OLD, FRONT_AX_NEW, "sf drawTruck 前桥=后轴+L", False),
    (REAR_AX_OLD, REAR_AX_NEW, "sf drawTruck 后桥=后轴+0.3", False),
    (HITCH_OLD, HITCH_NEW, "sf drawTruck 铰链注释", False),
    (PREV_WHEEL_OLD, PREV_WHEEL_NEW, "sf drawPreviewRig 车轮用输入 L", False),
    (BOUNDS_OLD, BOUNDS_NEW, "sf drawPreviewRig 包围盒含第五轮", False),
    (HITPOLY_OLD, HITPOLY_NEW, "sf truckHitsPoly d1 翻转", False),
    (START_HX_OLD, START_HX_NEW, "sf drawStartTruck 第五轮向后", False),
    (START_AX_OLD, START_AX_NEW, "sf drawStartTruck 前后桥=后轴+L/0.3", False),
    (TRUCKHULL_OLD, TRUCKHULL_NEW, "sf truckHull d1 翻转", False),
    (EPREV_GEOM_OLD, EPREV_GEOM_NEW, "sf drawEditorPreviewRig 车厢=[0,Lf] 第五轮向后", False),
    (EPREV_WHEEL_OLD, EPREV_WHEEL_NEW, "sf drawEditorPreviewRig 车轮用输入 L", False),
    (BOUNDS2_OLD, BOUNDS2_NEW, "sf drawEditorPreviewRig 包围盒含第五轮", False),
    (EEHITCH_OLD, EEHITCH_NEW, "sf drawEditorPreviewRig 铰链注释", False),
    (SAVE_CHK_OLD, SAVE_CHK_NEW, "sf saveVehicleConfig Lf>L 校验", False),
    (ESAVE_CHK_OLD, ESAVE_CHK_NEW, "sf applyEVehToLevel Lf>L 校验", False),
    (D1_COMMENT_OLD, D1_COMMENT_NEW, "sf TR d1 注释", False),
    ('<label for="gVehLf">车头长度</label>', '<label for="gVehLf">车头长度(后轴→前端)</label>', "sf 游戏弹窗 label Lf", False),
    ('<label for="gVehD1">第五轮距离</label>', '<label for="gVehD1">第五轮偏置(向后为正)</label>', "sf 游戏弹窗 label d1", False),
    ('<label>车头长度</label>', '<label>车头长度(后轴→前端)</label>', "sf 编辑器弹窗 label Lf", False),
    ('<label>第五轮距离</label>', '<label>第五轮偏置(向后为正)</label>', "sf 编辑器弹窗 label d1", False),
]

# ================= v1.0 =================
v10_path = r"C:\Users\wwwym\WorkBuddy\倒车模拟\半挂车倒车模拟_v1.0.html"
v10_patches = [
    (KIN_STEP_OLD, KIN_STEP_NEW, "v10 step() d1 翻转", False),
    (KIN_PRED_OLD, KIN_PRED_NEW, "v10 predict() d1 翻转", False),
    (RIGGEOM_OLD, RIGGEOM_NEW, "v10 rigGeom 车厢=[0,Lf] 第五轮向后", False),
    (FRONT_AX_OLD, FRONT_AX_NEW, "v10 drawTruck 前桥=后轴+L", False),
    (REAR_AX_OLD, REAR_AX_NEW, "v10 drawTruck 后桥=后轴+0.3", False),
    (HITCH_OLD, HITCH_NEW, "v10 drawTruck 铰链注释", False),
    (PREV_WHEEL_OLD, PREV_WHEEL_NEW, "v10 drawPreviewRig 车轮用输入 L", False),
    (BOUNDS_OLD, BOUNDS_NEW, "v10 drawPreviewRig 包围盒含第五轮", False),
    (HITPOLY_OLD, HITPOLY_NEW, "v10 truckHitsPoly d1 翻转", False),
    (SAVE_CHK_OLD, SAVE_CHK_NEW, "v10 saveVehicleConfig Lf>L 校验", False),
    (D1_COMMENT_OLD, D1_COMMENT_NEW, "v10 TR d1 注释", False),
    ('<label for="vehLf">车头长度</label>', '<label for="vehLf">车头长度(后轴→前端)</label>', "v10 弹窗 label Lf", False),
    ('<label for="vehD1">第五轮距离</label>', '<label for="vehD1">第五轮偏置(向后为正)</label>', "v10 弹窗 label d1", False),
]

# ================= editor.html =================
ed_path = r"C:\Users\wwwym\WorkBuddy\倒车模拟\editor.html"
ed_patches = [
    (TRUCKHULL_OLD, TRUCKHULL_NEW, "ed truckHull d1 翻转", False),
    (START_HX_OLD, START_HX_NEW, "ed drawStartTruck 第五轮向后", False),
    (START_AX_OLD, START_AX_NEW, "ed drawStartTruck 前后桥=后轴+L/0.3", False),
    (EPREV_GEOM_OLD, EPREV_GEOM_NEW, "ed drawEditorPreviewRig 车厢=[0,Lf] 第五轮向后", False),
    (EPREV_WHEEL_OLD, EPREV_WHEEL_NEW, "ed drawEditorPreviewRig 车轮用输入 L", False),
    (BOUNDS2_OLD, BOUNDS2_NEW, "ed drawEditorPreviewRig 包围盒含第五轮", False),
    (EEHITCH_OLD, EEHITCH_NEW, "ed drawEditorPreviewRig 铰链注释", False),
    (ESAVE_CHK_OLD, ESAVE_CHK_NEW, "ed applyEVehToLevel Lf>L 校验", False),
    ('<label>车头长度</label>', '<label>车头长度(后轴→前端)</label>', "ed 弹窗 label Lf", False),
    ('<label>第五轮距离</label>', '<label>第五轮偏置(向后为正)</label>', "ed 弹窗 label d1", False),
]

all_ok = True
for path, patches, name in [(sf_path, sf_patches, "单文件版"), (v10_path, v10_patches, "v1.0"), (ed_path, ed_patches, "editor")]:
    print("===== %s =====" % name)
    for r in patch_file(path, patches, EOL):
        print("  " + r)
        if r.startswith("FAIL"):
            all_ok = False
print("\nALL_OK" if all_ok else "\nHAS_FAIL")
sys.exit(0 if all_ok else 1)
