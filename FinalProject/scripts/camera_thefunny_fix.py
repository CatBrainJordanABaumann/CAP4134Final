import maya.cmds as cmds, os
ROOT = r"C:/Users/LANDO/Desktop/maya_models/CAP4134Final"
PB = ROOT + "/Final_Delivery/Playblasts/05_thefunny_v3"
s = int(cmds.playbackOptions(q=True, min=True)); e = int(cmds.playbackOptions(q=True, max=True))
cam = "CrashCam"
for a in ("tx", "ty", "tz"):
    cmds.cutKey(cam, at=a, clear=True)
for f, p in [(s, (-38, 14, -32)), (int(s + (e - s) * 0.45), (-36, 13, -8)), (e, (-30, 15, 2))]:
    for a, v in zip(("tx", "ty", "tz"), p):
        cmds.setKeyframe(cam, at=a, t=f, v=v)
cmds.setAttr(cmds.listRelatives(cam, shapes=True)[0] + ".focalLength", 24)
cmds.file(save=True, type="mayaBinary", force=True)
panel = [p for p in cmds.getPanel(visiblePanels=True) if cmds.getPanel(typeOf=p) == "modelPanel"][0]
cmds.lookThru(panel, cam)
cmds.select(clear=True)
if not os.path.isdir(PB): os.makedirs(PB)
cmds.playblast(filename=PB + "/05_thefunny", format="image", compression="png", startTime=s, endTime=e,
               forceOverwrite=True, viewer=False, showOrnaments=False, offScreen=True, percent=100,
               widthHeight=(1280, 720), framePadding=4, editorPanelName=panel)
open(ROOT + "/Final_Delivery/_working_files/funny_fix_done.txt", "w").write("ok")
