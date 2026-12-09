import maya.cmds as cmds, os, json, math
ROOT = r"C:/Users/LANDO/Desktop/maya_models/CAP4134Final"
PROJ = ROOT + "/FinalProject"
SRC = PROJ + "/Models/thefunny.mb"
OUT = PROJ + "/Models/thefunny_withcam.mb"
PB = ROOT + "/Final_Delivery/Playblasts/05_thefunny_v2"
LOG = ROOT + "/Final_Delivery/_working_files/thefunny_cam_log.json"
log = {}
def L(k, v):
    log[k] = v
    with open(LOG, "w") as fh: json.dump(log, fh, indent=1, default=str)
cmds.workspace(PROJ, openWorkspace=True)
cmds.file(SRC, open=True, force=True, prompt=False)
s = int(cmds.playbackOptions(q=True, min=True)); e = int(cmds.playbackOptions(q=True, max=True))
bodies = [b for b in cmds.ls("*CarBody*", type="transform") if cmds.listRelatives(b, shapes=True, type="mesh")]
L("bodies", bodies)
body = bodies[0]
world = [n for n in cmds.ls(assemblies=True) if n not in ("persp", "top", "front", "side")]
wb = cmds.exactWorldBoundingBox(world) if world else None
L("world_bbox", wb)
pts = []
for f in range(s, e + 1, 2):
    cmds.currentTime(f)
    b = cmds.exactWorldBoundingBox(body)
    pts.append(((b[0]+b[3])/2, (b[1]+b[4])/2, (b[2]+b[5])/2, max(b[3]-b[0], b[5]-b[2])))
carlen = max(p[3] for p in pts)
xs = [p[0] for p in pts]; ys = [p[1] for p in pts]; zs = [p[2] for p in pts]
c = ((min(xs)+max(xs))/2, (min(ys)+max(ys))/2, (min(zs)+max(zs))/2)
ext = max(max(xs)-min(xs), max(zs)-min(zs), carlen)
dx, dz = pts[-1][0]-pts[0][0], pts[-1][2]-pts[0][2]
dl = math.hypot(dx, dz)
if dl < carlen * 0.5:
    nx, nz = 0.7071, 0.7071
else:
    nx, nz = -dz / dl, dx / dl
L("analysis", dict(start=pts[0], end=pts[-1], center=c, ext=ext, carlen=carlen, n=(nx, nz)))
dist = ext * 0.9 + carlen * 2.5
cam = cmds.rename(cmds.camera(focalLength=30, nearClipPlane=0.1, farClipPlane=100000)[0], "CrashCam")
h = carlen * 0.9
# slow push-in across the shot, slightly trailing the car
cmds.setKeyframe(cam, at="tx", t=s, v=c[0] + nx*dist*1.15 - dx*0.25)
cmds.setKeyframe(cam, at="tz", t=s, v=c[2] + nz*dist*1.15 - dz*0.25)
cmds.setKeyframe(cam, at="ty", t=s, v=c[1] + h*1.4)
cmds.setKeyframe(cam, at="tx", t=e, v=c[0] + nx*dist*0.85 + dx*0.15)
cmds.setKeyframe(cam, at="tz", t=e, v=c[2] + nz*dist*0.85 + dz*0.15)
cmds.setKeyframe(cam, at="ty", t=e, v=c[1] + h)
tgt = cmds.spaceLocator(name="CrashCamTarget")[0]
for i, f in enumerate(range(s, e + 1, 2)):
    p = pts[i]
    # damped follow: blend car position with shot center so the camera doesn't jitter
    for a, v in zip(("tx", "ty", "tz"), (p[0]*0.7 + c[0]*0.3, p[1]*0.7 + c[1]*0.3, p[2]*0.7 + c[2]*0.3)):
        cmds.setKeyframe(tgt, at=a, t=f, v=v)
cmds.filterCurve(tgt + "_translateX", tgt + "_translateY", tgt + "_translateZ", filter="simplify", timeTolerance=0.05)
cmds.aimConstraint(tgt, cam, aimVector=(0, 0, -1), upVector=(0, 1, 0), worldUpType="vector", worldUpVector=(0, 1, 0))
cmds.setAttr(tgt + ".v", 0)
cmds.setAttr(cmds.listRelatives(cam, shapes=True)[0] + ".renderable", 1)
cmds.setAttr("perspShape.renderable", 0)
cmds.file(rename=OUT); cmds.file(save=True, type="mayaBinary", force=True)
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
