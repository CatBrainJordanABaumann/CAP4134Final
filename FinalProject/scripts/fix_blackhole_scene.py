import maya.cmds as cmds, os, json
ROOT = r"C:/Users/LANDO/Desktop/maya_models/CAP4134Final"
PROJ = ROOT + "/FinalProject"
PB = ROOT + "/Final_Delivery/Playblasts/02_BlackHole"
LOG = ROOT + "/Final_Delivery/_working_files/blackhole_fix_log.json"
log = {}
def L(k, v):
    log[k] = v
    with open(LOG, "w") as fh: json.dump(log, fh, indent=1, default=str)
START, END, R = 1, 200, 230.0
t1, t2 = 41, 170
mid = (t1 + t2) // 2
cmds.currentTime(START)
wheels = [w for w in cmds.ls(type="transform") if w.split(":")[-1] in ("LWheel", "RWheel", "RearWheels")]
for w in wheels:
    cmds.xform(w, cp=True)
    cmds.cutKey(w, at="rx", clear=True)
    cmds.setKeyframe(w, at="rx", t=START, v=0)
    cmds.setKeyframe(w, at="rx", t=END, v=360 * 14)
    cmds.keyTangent(w, at="rx", itt="linear", ott="linear")
L("wheels", wheels)
cmds.cutKey("CarDrift", at="ry", clear=True)
for f, v in [(t1, 0), (t1 + 15, 12), (mid, 15), (t2 - 20, 10), (t2 - 5, 0)]:
    cmds.setKeyframe("CarDrift", at="ry", t=f, v=v)
for a in ("tx", "ty", "tz"):
    cmds.cutKey("ShotCam", at=a, clear=True)
for f, p in [(START, (-R - 160, 75, 230)), (t1, (-R + 30, 60, 215)), (mid, (-70, 45, R + 200)),
             (t2, (R - 110, 65, 215)), (END, (R - 190, 90, 260))]:
    for a, v in zip(("tx", "ty", "tz"), p):
        cmds.setKeyframe("ShotCam", at=a, t=f, v=v)
star = PROJ + "/sourceimages/stars.jpg"
L("star_exists", os.path.exists(star))
cmds.setAttr("StarSkyFile.fileTextureName", star, type="string")
sky = "StarSky"
cmds.setAttr(sky + ".s", 0.6, 0.6, 0.6)
L("sky_shader", cmds.listConnections(cmds.listRelatives(sky, shapes=True)[0], type="shadingEngine"))
for c in cmds.ls(type="camera"):
    cmds.setAttr(c + ".backgroundColor", 0, 0, 0, type="double3")
cmds.file(save=True, type="mayaAscii", force=True)
panel = [p for p in cmds.getPanel(visiblePanels=True) if cmds.getPanel(typeOf=p) == "modelPanel"][0]
cmds.lookThru(panel, "ShotCam")
cmds.select(clear=True)
for f in os.listdir(PB):
    os.remove(os.path.join(PB, f))
cmds.playblast(filename=PB + "/02_BlackHole", format="image", compression="png", startTime=START, endTime=END,
               forceOverwrite=True, viewer=False, showOrnaments=False, offScreen=True, percent=100,
               widthHeight=(1280, 720), framePadding=4, editorPanelName=panel)
L("done", True)
