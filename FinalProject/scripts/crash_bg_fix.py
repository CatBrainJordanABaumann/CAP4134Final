import maya.cmds as cmds, os, json
ROOT = r"C:/Users/LANDO/Desktop/maya_models/CAP4134Final"
PB = ROOT + "/Final_Delivery/Playblasts/05_thefunny_v6"
LOG = ROOT + "/Final_Delivery/_working_files/crash_v6_log.json"
s = int(cmds.playbackOptions(q=True, min=True)); e = int(cmds.playbackOptions(q=True, max=True))
loc = "CrashCamAim"
p = cmds.xform(loc, q=True, ws=True, t=True)
cmds.xform(loc, ws=True, t=(p[0], p[1], p[2] + 7))
cmds.file(save=True, type="mayaBinary", force=True)
old_bg = cmds.displayRGBColor("background", q=True)
old_grad = cmds.displayPref(q=True, displayGradient=True)
cmds.displayPref(displayGradient=False)
cmds.displayRGBColor("background", 0.16, 0.2, 0.2)
panel = [x for x in cmds.getPanel(visiblePanels=True) if cmds.getPanel(typeOf=x) == "modelPanel"][0]
cmds.lookThru(panel, "CrashCam")
cmds.select(clear=True)
if not os.path.isdir(PB): os.makedirs(PB)
try:
    cmds.playblast(filename=PB + "/05_thefunny", format="image", compression="png", startTime=s, endTime=e,
                   forceOverwrite=True, viewer=False, showOrnaments=False, offScreen=True, percent=100,
                   widthHeight=(1280, 720), framePadding=4, editorPanelName=panel)
finally:
    cmds.displayRGBColor("background", *old_bg)
    cmds.displayPref(displayGradient=old_grad)
json.dump({"old_bg": old_bg, "grad": old_grad, "done": True}, open(LOG, "w"))
