import maya.cmds as cmds, os, json, math
ROOT = r"C:/Users/LANDO/Desktop/maya_models/CAP4134Final"
PROJ = ROOT + "/FinalProject"
PB = ROOT + "/Final_Delivery/Playblasts/05_thefunny_v4"
LOG = ROOT + "/Final_Delivery/_working_files/crash_v4_log.json"
log = {}
def L(k, v):
    log[k] = v
    with open(LOG, "w") as fh: json.dump(log, fh, indent=1, default=str)
cmds.workspace(PROJ, openWorkspace=True)
if not cmds.file(q=True, sn=True).endswith("thefunny_withcam.mb"):
    cmds.file(PROJ + "/Models/thefunny_withcam.mb", open=True, force=True, prompt=False)
s = int(cmds.playbackOptions(q=True, min=True)); e = int(cmds.playbackOptions(q=True, max=True))

# ---------- textures ----------
CARDIR = PROJ + "/Models/Car/"
tex = {"car": "CarTexture.png", "tire": "TireTexture.png", "wheel": "TireTexture.png", "spoiler": "SpoilerTexture.png"}
fixed = []
for f in cmds.ls(type="file"):
    p = cmds.getAttr(f + ".fileTextureName") or ""
    base = os.path.basename(p.replace("\\", "/"))
    if base and os.path.exists(CARDIR + base) and not os.path.exists(p):
        cmds.setAttr(f + ".fileTextureName", "Models/Car/" + base, type="string"); fixed.append((f, base))
L("repathed", fixed)
car_meshes = []
for m in cmds.ls(type="mesh", noIntermediate=True):
    t = cmds.listRelatives(m, parent=True, fullPath=True)[0]
    short = t.split("|")[-1].lower()
    if any(k in short for k in ("carbody", "wheel", "spoiler", "tire")):
        car_meshes.append((t, m))
assigned = []
mats = {}
def mat_for(texname):
    if texname in mats: return mats[texname]
    sh = cmds.shadingNode("lambert", asShader=True, name="Crash_" + texname.split(".")[0])
    fn = cmds.shadingNode("file", asTexture=True, name="Crash_" + texname.split(".")[0] + "_file")
    p2 = cmds.shadingNode("place2dTexture", asUtility=True)
    cmds.connectAttr(p2 + ".outUV", fn + ".uvCoord"); cmds.connectAttr(p2 + ".outUvFilterSize", fn + ".uvFilterSize")
    cmds.setAttr(fn + ".fileTextureName", "Models/Car/" + texname, type="string")
    cmds.connectAttr(fn + ".outColor", sh + ".color")
    sg = cmds.sets(renderable=True, noSurfaceShader=True, empty=True, name=sh + "SG")
    cmds.connectAttr(sh + ".outColor", sg + ".surfaceShader")
    mats[texname] = sg
    return sg
for t, m in car_meshes:
    sgs = cmds.listConnections(m, type="shadingEngine") or []
    has_tex = False
    for sg in sgs:
        for sh in cmds.listConnections(sg + ".surfaceShader") or []:
            if cmds.listConnections(sh, type="file"): has_tex = True
    if has_tex: continue
    short = t.split("|")[-1].lower()
    key = "spoiler" if "spoiler" in short else ("tire" if ("wheel" in short or "tire" in short) else "car")
    cmds.sets(m, e=True, forceElement=mat_for(tex[key])); assigned.append((t, tex[key]))
L("assigned", assigned)

# ---------- framing ----------
body = [b for b in cmds.ls("*CarBody*", type="transform") if cmds.listRelatives(b, shapes=True, type="mesh")][0]
pos = {}
for f in range(s, e + 1):
    cmds.currentTime(f)
    b = cmds.exactWorldBoundingBox(body)
    pos[f] = ((b[0]+b[3])/2, (b[1]+b[4])/2, (b[2]+b[5])/2)
y0 = pos[s][1]
impact = next((f for f in range(s, e + 1) if pos[f][1] > y0 + 1.5), (s + e) // 2)
T = pos[impact]
L("impact", (impact, T))
cam = "CrashCam"
cmds.delete(cmds.listRelatives(cam, type="constraint") or [])
for a in ("tx", "ty", "tz", "rx", "ry", "rz"):
    cmds.cutKey(cam, at=a, clear=True)
camshape = cmds.listRelatives(cam, shapes=True)[0]
hap = cmds.getAttr(camshape + ".horizontalFilmAperture") * 25.4
def inview(P, C, f):
    # camera looks from C toward T
    fw = [T[i] - C[i] for i in range(3)]; n = math.sqrt(sum(x*x for x in fw)); fw = [x/n for x in fw]
    up = [0, 1, 0]
    rt = [fw[1]*up[2]-fw[2]*up[1], fw[2]*up[0]-fw[0]*up[2], fw[0]*up[1]-fw[1]*up[0]]
    rn = math.sqrt(sum(x*x for x in rt)); rt = [x/rn for x in rt]
    u2 = [rt[1]*fw[2]-rt[2]*fw[1], rt[2]*fw[0]-rt[0]*fw[2], rt[0]*fw[1]-rt[1]*fw[0]]
    d = [P[i]-C[i] for i in range(3)]
    z = sum(d[i]*fw[i] for i in range(3))
    if z <= 0: return False
    x = sum(d[i]*rt[i] for i in range(3)) / z; y = sum(d[i]*u2[i] for i in range(3)) / z
    hx = (hap / 2) / f; hy = hx / (16/9.0)
    return abs(x) < hx * 1.15 and abs(y) < hy * 1.15
best = None
for cx in (-40, -38, -34, -30):
    for cy in (6, 9, 12, 15):
        for cz in (T[2] - 25, T[2] - 10, T[2], T[2] + 10):
            C = (cx, cy, cz)
            for f in (20, 24, 28, 35, 45, 55):
                startout = not inview(pos[s], C, f)
                endout = not inview(pos[e], C, f)
                vis = sum(1 for k in range(s, e + 1) if inview(pos[k], C, f))
                if startout and endout and vis > (e - s) * 0.35:
                    score = vis - f * 0.5
                    if best is None or score > best[0]:
                        best = (score, C, f, vis)
L("best", best)
if best is None:
    C, f = (-36, 9, T[2] - 10), 35
else:
    _, C, f, _ = best
loc = cmds.spaceLocator(name="CrashCamAim")[0]
cmds.xform(loc, t=T, ws=True); cmds.setAttr(loc + ".v", 0)
cmds.xform(cam, t=C, ws=True)
cmds.setAttr(camshape + ".focalLength", f)
cmds.aimConstraint(loc, cam, aimVector=(0, 0, -1), upVector=(0, 1, 0), worldUpType="vector", worldUpVector=(0, 1, 0))
L("cam", dict(C=C, f=f, start_in=inview(pos[s], C, f), end_in=inview(pos[e], C, f)))
cmds.file(save=True, type="mayaBinary", force=True)
panel = [p for p in cmds.getPanel(visiblePanels=True) if cmds.getPanel(typeOf=p) == "modelPanel"][0]
cmds.lookThru(panel, cam)
cmds.modelEditor(panel, e=True, displayAppearance="smoothShaded", displayTextures=True, grid=False, hud=False,
                 manipulators=False, selectionHiliteDisplay=False, locators=False, cameras=False, lights=False)
cmds.select(clear=True)
if not os.path.isdir(PB): os.makedirs(PB)
cmds.playblast(filename=PB + "/05_thefunny", format="image", compression="png", startTime=s, endTime=e,
               forceOverwrite=True, viewer=False, showOrnaments=False, offScreen=True, percent=100,
               widthHeight=(1280, 720), framePadding=4, editorPanelName=panel)
L("done", True)
