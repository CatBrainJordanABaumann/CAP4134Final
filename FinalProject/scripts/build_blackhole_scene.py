import maya.cmds as cmds, maya.mel as mel, math, os, json
ROOT = r"C:/Users/LANDO/Desktop/maya_models/CAP4134Final"
PROJ = ROOT + "/FinalProject"
BASE = ROOT + "/Final_Delivery/backup_open_scene_before_playblast.ma"
OUTSCENE = PROJ + "/BlackHoleScene.ma"
PB = ROOT + "/Final_Delivery/Playblasts/02_BlackHole"
LOG = ROOT + "/Final_Delivery/_working_files/blackhole_log.json"
log = {}
def L(k, v):
    log[k] = v
    with open(LOG, "w") as fh: json.dump(log, fh, indent=1, default=str)

START, END = 1, 200
R = 230.0
DISK_TOP = 1.0
cmds.workspace(PROJ, openWorkspace=True)
cmds.file(BASE, open=True, force=True, prompt=False)
cmds.playbackOptions(min=START, max=END, ast=START, aet=END)
cmds.currentTime(START)

# ---- car ----
if not cmds.pluginInfo("fbxmaya", q=True, loaded=True):
    cmds.loadPlugin("fbxmaya")
before = set(cmds.ls(assemblies=True))
cmds.file(PROJ + "/Models/Car/Car.fbx", i=True, type="FBX", namespace="car", ignoreVersion=True)
new_tops = [n for n in cmds.ls(assemblies=True) if n not in before]
L("car_tops", new_tops)
for f in cmds.ls("car:*", type="file"):
    p = cmds.getAttr(f + ".fileTextureName")
    cmds.setAttr(f + ".fileTextureName", "Models/Car/" + os.path.basename(p.replace("\\", "/")), type="string")
car = cmds.group(new_tops, name="CarModel")
bb = cmds.exactWorldBoundingBox(car)
dx, dy, dz = bb[3]-bb[0], bb[4]-bb[1], bb[5]-bb[2]
L("car_bbox_raw", bb)
TARGET_LEN = 30.0
fwd = "x" if dx >= dz else "z"
s = TARGET_LEN / max(dx, dz)
cmds.xform(car, scale=(s, s, s), worldSpace=True)
bb = cmds.exactWorldBoundingBox(car)
cx, cz = (bb[0]+bb[3])/2, (bb[2]+bb[5])/2
cmds.move(-cx, -bb[1], -cz, car, relative=True, worldSpace=True)
cmds.makeIdentity(car, apply=True, t=True, r=True, s=True)
bb = cmds.exactWorldBoundingBox(car)
Hc = bb[4]-bb[1]; Wc = (bb[5]-bb[2]) if fwd == "x" else (bb[3]-bb[0])
L("car_dims", dict(fwd=fwd, Hc=Hc, Wc=Wc))
rig = cmds.group(car, name="CarDrift")
cmds.xform(rig, piv=(0, 0, 0), ws=True)
carpath = cmds.group(rig, name="CarPathGrp")
cmds.xform(carpath, piv=(0, 0, 0), ws=True)

# wheels
wheels = [w for w in cmds.ls("car:*", type="transform") if any(k in w for k in ("Wheel", "wheel", "Tire", "tire"))]
axle = "z" if fwd == "x" else "x"
for w in wheels:
    cmds.xform(w, cp=True)
    cmds.setKeyframe(w, at="r" + axle, t=START, v=0)
    cmds.setKeyframe(w, at="r" + axle, t=END, v=-360 * 18)
    cmds.keyTangent(w, at="r" + axle, itt="linear", ott="linear")
L("wheels", wheels)

# path: hidden straight in, arc in front of hole, straight out
pts = [(-R, DISK_TOP, -120), (-R, DISK_TOP, -60), (-R, DISK_TOP, 0)]
for i in range(1, 24):
    a = math.pi - math.pi * i / 24.0
    pts.append((R * math.cos(a), DISK_TOP, R * math.sin(a)))
pts += [(R, DISK_TOP, 0), (R, DISK_TOP, -60), (R, DISK_TOP, -120)]
curve = cmds.curve(ep=pts, d=3, name="CarPathCurve")
mp = cmds.pathAnimation(carpath, c=curve, fractionMode=True, follow=True,
                        followAxis=fwd, upAxis="y", worldUpType="vector", worldUpVector=(0, 1, 0),
                        startTimeU=20, endTimeU=190)
cmds.keyTangent(mp, at="uValue", itt="linear", ott="linear")

# visibility from sampled position
t1 = t2 = None
for f in range(START, END + 1):
    cmds.currentTime(f)
    z = cmds.xform(carpath, q=True, ws=True, t=True)[2]
    if t1 is None and z > -Wc * 0.3: t1 = f
    if t1 is not None and t2 is None and f > t1 + 20 and z < -Wc * 0.3: t2 = f
t2 = t2 or END
cmds.setKeyframe(carpath, at="v", t=START, v=0)
cmds.setKeyframe(carpath, at="v", t=t1, v=1)
cmds.setKeyframe(carpath, at="v", t=t2, v=0)
cmds.keyTangent(carpath, at="v", ott="step")
L("t1_t2", (t1, t2))

# drift
mid = (t1 + t2) // 2
for f, v in [(t1, 0), (t1 + 15, 22), (mid, 28), (t2 - 20, 18), (t2 - 5, 0)]:
    cmds.setKeyframe(rig, at="ry", t=f, v=v)

# ---- rifts ----
def shift_rift(ns, sA, sB):
    for c in cmds.ls(ns + ":*", type="animCurve"):
        dest = cmds.listConnections(c + ".output", plugs=True) or []
        if any(d.endswith("frameExtension") or d.endswith(".fe") for d in dest):
            continue
        times = cmds.keyframe(c, q=True, timeChange=True) or []
        late = [i for i, t in enumerate(times) if t > 100]
        early = [i for i, t in enumerate(times) if t <= 100]
        if late:
            cmds.keyframe(c, e=True, index=(late[0], late[-1]), relative=True, timeChange=sB)
        if early:
            cmds.keyframe(c, e=True, index=(early[0], early[-1]), relative=True, timeChange=sA)

rs = max(2.4 * Hc / 14.17, 1.4 * Wc / 8.34)
for ns, x, sA, sB in [("rift1", -R, t1 - 54, t1 + 18 - 191), ("rift2", R, t2 - 66, t2 + 8 - 191)]:
    bef = set(cmds.ls(assemblies=True))
    cmds.file(PROJ + "/Models/Rift.ma", i=True, type="mayaAscii", namespace=ns, ignoreVersion=True)
    tops = [n for n in cmds.ls(assemblies=True) if n not in bef]
    g = cmds.group(tops, name=ns + "_place")
    cmds.xform(g, piv=(0, 0, 0), ws=True)
    cmds.setAttr(g + ".s", rs, rs, rs)
    cmds.setAttr(g + ".t", x, DISK_TOP + 0.6 * Hc - 7.858 * rs, 0)
    shift_rift(ns, sA, sB)
L("rift_scale", rs)

# ---- camera ----
cam = cmds.camera(focalLength=28, nearClipPlane=1, farClipPlane=20000)[0]
cam = cmds.rename(cam, "ShotCam")
for f, p in [(START, (-R - 70, 30, 120)), (t1, (-R + 10, 20, 95)), (mid, (-30, 12, R + 75)),
             (t2, (R - 70, 28, 95)), (END, (R - 110, 45, 130))]:
    cmds.setKeyframe(cam, at="tx", t=f, v=p[0]); cmds.setKeyframe(cam, at="ty", t=f, v=p[1]); cmds.setKeyframe(cam, at="tz", t=f, v=p[2])
aimtgt = cmds.spaceLocator(name="CamAimTarget")[0]
cmds.pointConstraint(carpath, aimtgt)
cmds.aimConstraint(aimtgt, cam, aimVector=(0, 0, -1), upVector=(0, 1, 0), worldUpType="vector", worldUpVector=(0, 1, 0))
cmds.setAttr(aimtgt + ".v", 0)
try:
    cmds.aimConstraint(cam, "LensRing", e=True)
    cmds.aimConstraint("persp", "LensRing", e=True, remove=True)
except Exception as e:
    L("lens_err", str(e))

# ---- stars + light ----
sky = cmds.polySphere(r=6000, sx=60, sy=30, name="StarSky")[0]
cmds.polyNormal(sky, normalMode=0, userNormalMode=0, ch=False)
sh = cmds.shadingNode("surfaceShader", asShader=True, name="StarSkyShader")
tx = cmds.shadingNode("file", asTexture=True, name="StarSkyFile")
p2 = cmds.shadingNode("place2dTexture", asUtility=True)
cmds.connectAttr(p2 + ".outUV", tx + ".uvCoord"); cmds.connectAttr(p2 + ".outUvFilterSize", tx + ".uvFilterSize")
cmds.setAttr(p2 + ".repeatU", 4); cmds.setAttr(p2 + ".repeatV", 2)
cmds.setAttr(tx + ".fileTextureName", "sourceimages/stars.jpg", type="string")
cmds.connectAttr(tx + ".outColor", sh + ".outColor")
cmds.select(sky); cmds.hyperShade(assign=sh)
skys = cmds.listRelatives(sky, shapes=True)[0]
for a in ("castsShadows", "receiveShadows"):
    cmds.setAttr(skys + "." + a, 0)
lt = cmds.directionalLight(intensity=1.5, rgb=(1, 0.85, 0.75))
cmds.xform(cmds.listRelatives(lt, parent=True)[0], ro=(-35, -30, 0))

# ---- render settings ----
cmds.setAttr("defaultRenderGlobals.animation", 1)
cmds.setAttr("defaultRenderGlobals.putFrameBeforeExt", 1)
cmds.setAttr("defaultRenderGlobals.extensionPadding", 4)
cmds.setAttr("defaultRenderGlobals.startFrame", START)
cmds.setAttr("defaultRenderGlobals.endFrame", END)
cmds.setAttr("defaultResolution.width", 1920); cmds.setAttr("defaultResolution.height", 1080)
cmds.setAttr("defaultResolution.deviceAspectRatio", 1.7777)
for c in cmds.ls(type="camera"):
    cmds.setAttr(c + ".renderable", c == cmds.listRelatives(cam, shapes=True)[0])

cmds.currentTime(START)
cmds.file(rename=OUTSCENE)
cmds.file(save=True, type="mayaAscii", force=True)
L("saved", OUTSCENE)

# ---- playblast ----
panel = [p for p in cmds.getPanel(visiblePanels=True) if cmds.getPanel(typeOf=p) == "modelPanel"][0]
cmds.lookThru(panel, cam)
cmds.modelEditor(panel, e=True, displayAppearance="smoothShaded", displayTextures=True, grid=False,
                 hud=False, manipulators=False, selectionHiliteDisplay=False, locators=False,
                 nurbsCurves=False, lights=False, cameras=False)
cmds.select(clear=True)
if not os.path.isdir(PB): os.makedirs(PB)
cmds.playblast(filename=PB + "/02_BlackHole", format="image", compression="png", startTime=START, endTime=END,
               forceOverwrite=True, viewer=False, showOrnaments=False, offScreen=True, percent=100,
               widthHeight=(1280, 720), framePadding=4, editorPanelName=panel)
L("done", True)
print("BLACKHOLE_DONE")
