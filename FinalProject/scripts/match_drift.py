import maya.cmds as cmds, math, json, os
ROOT = r"C:/Users/LANDO/Desktop/maya_models/CAP4134Final"
PROJ = ROOT + "/FinalProject"
PB = ROOT + "/Final_Delivery/Playblasts/02_BlackHole_v2"
LOG = ROOT + "/Final_Delivery/_working_files/match_drift_log.json"
log = {}
def L(k, v):
    log[k] = v
    json.dump(log, open(LOG, "w"), indent=1, default=str)
cmds.workspace(PROJ, openWorkspace=True)
cmds.file(PROJ + "/Candyland.mb", open=True, force=True, prompt=False)
car = [c for c in cmds.ls("CarBody", long=True) if cmds.objectType(c) == "transform"][0]
shape = cmds.listRelatives(car, shapes=True, fullPath=True, noIntermediate=True)[0]
bmin = cmds.getAttr(shape + ".boundingBoxMin")[0]; bmax = cmds.getAttr(shape + ".boundingBoxMax")[0]
ext = [bmax[i] - bmin[i] for i in range(3)]
la = ext.index(max(ext))
s = int(cmds.playbackOptions(q=True, min=True))
cmds.currentTime(s)
p0 = cmds.xform(car, q=True, ws=True, t=True)
m = cmds.xform(car, q=True, ws=True, m=True)
head = m[la*4:la*4+3]
vel = None
for f in range(s + 1, s + 40):
    cmds.currentTime(f)
    p = cmds.xform(car, q=True, ws=True, t=True)
    d = [p[0]-p0[0], p[2]-p0[2]]
    if math.hypot(*d) > 0.5:
        vel = d; break
hx, hz = head[0], head[2]
hn = math.hypot(hx, hz)
ang = None
if vel and hn > 1e-6:
    vn = math.hypot(*vel)
    c = (hx*vel[0] + hz*vel[1]) / (hn*vn)
    ang = math.degrees(math.acos(max(-1, min(1, c))))
    if ang > 90: ang = 180 - ang
L("candyland", dict(local_long_axis=la, ext=ext, heading=head, vel=vel, drift_deg=ang, rot=cmds.getAttr(car + ".r")[0]))
A = ang if ang is not None else 35
A = max(10, min(A, 70))

cmds.file(PROJ + "/BlackHoleScene.ma", open=True, force=True, prompt=False)
t1, t2 = 41, 170
mid = (t1 + t2) // 2
cmds.cutKey("CarDrift", at="ry", clear=True)
for f, v in [(t1, 0), (t1 + 8, -8), (t1 + 18, 38), (t1 + 30, 45), (mid, 40), (t2 - 30, 44), (t2 - 12, A), (200, A)]:
    cmds.setKeyframe("CarDrift", at="ry", t=f, v=v)
cmds.cutKey("CarDrift", at="rz", clear=True)
for f, v in [(t1, 0), (t1 + 18, 4), (200, 4)]:
    cmds.setKeyframe("CarDrift", at="rz", t=f, v=v)
for w in ("LWheel", "RWheel"):
    cmds.cutKey(w, at="ry", clear=True)
    for f, v in [(t1, 0), (t1 + 18, -22), (200, -22)]:
        cmds.setKeyframe(w, at="ry", t=f, v=v)
L("applied_drift_at_rift", A)
cmds.file(save=True, type="mayaAscii", force=True)
panel = [x for x in cmds.getPanel(visiblePanels=True) if cmds.getPanel(typeOf=x) == "modelPanel"][0]
cmds.lookThru(panel, "ShotCam")
cmds.modelEditor(panel, e=True, displayAppearance="smoothShaded", displayTextures=True, grid=False, hud=False,
                 manipulators=False, selectionHiliteDisplay=False, locators=False, cameras=False, lights=False, nurbsCurves=False)
cmds.select(clear=True)
if not os.path.isdir(PB): os.makedirs(PB)
cmds.playblast(filename=PB + "/02_BlackHole", format="image", compression="png", startTime=1, endTime=200,
               forceOverwrite=True, viewer=False, showOrnaments=False, offScreen=True, percent=100,
               widthHeight=(1280, 720), framePadding=4, editorPanelName=panel)
L("done", True)
