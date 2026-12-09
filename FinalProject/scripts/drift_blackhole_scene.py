import maya.cmds as cmds, os
ROOT = r"C:/Users/LANDO/Desktop/maya_models/CAP4134Final"
PB = ROOT + "/Final_Delivery/Playblasts/02_BlackHole"
START, END, t1, t2 = 1, 200, 41, 170
mid = (t1 + t2) // 2
cmds.cutKey("CarDrift", at="ry", clear=True)
for f, v in [(t1, 0), (t1 + 8, -8), (t1 + 18, 38), (t1 + 30, 45), (mid, 40),
             (t2 - 30, 44), (t2 - 16, 20), (t2 - 6, 0)]:
    cmds.setKeyframe("CarDrift", at="ry", t=f, v=v)
cmds.keyTangent("CarDrift", at="ry", itt="spline", ott="spline")
cmds.cutKey("CarDrift", at="rz", clear=True)
for f, v in [(t1, 0), (t1 + 18, 4), (t2 - 16, 4), (t2 - 6, 0)]:
    cmds.setKeyframe("CarDrift", at="rz", t=f, v=v)
for w in ("LWheel", "RWheel"):
    cmds.cutKey(w, at="ry", clear=True)
    for f, v in [(t1, 0), (t1 + 18, -22), (t2 - 16, -22), (t2 - 6, 0)]:
        cmds.setKeyframe(w, at="ry", t=f, v=v)
cmds.file(save=True, type="mayaAscii", force=True)
panel = [p for p in cmds.getPanel(visiblePanels=True) if cmds.getPanel(typeOf=p) == "modelPanel"][0]
cmds.lookThru(panel, "ShotCam")
cmds.select(clear=True)
for f in os.listdir(PB):
    os.remove(os.path.join(PB, f))
cmds.playblast(filename=PB + "/02_BlackHole", format="image", compression="png", startTime=START, endTime=END,
               forceOverwrite=True, viewer=False, showOrnaments=False, offScreen=True, percent=100,
               widthHeight=(1280, 720), framePadding=4, editorPanelName=panel)
open(ROOT + "/Final_Delivery/_working_files/drift_done.txt", "w").write("ok")
