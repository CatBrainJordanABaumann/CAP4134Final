import maya.cmds as cmds, os, json
ROOT = r"C:/Users/LANDO/Desktop/maya_models/CAP4134Final"
PROJ = ROOT + "/FinalProject"
PB = ROOT + "/Final_Delivery/Playblasts/05_thefunny_v6"
LOG = ROOT + "/Final_Delivery/_working_files/crash_v6_log.json"
cmds.workspace(PROJ, openWorkspace=True)
cmds.file(PROJ + "/Models/thefunny_withcam.mb", open=True, force=True, prompt=False)
s = int(cmds.playbackOptions(q=True, min=True)); e = int(cmds.playbackOptions(q=True, max=True))
NEWMIN = -160.0
res = {}
for o in ("pCube1", "pCube5", "pCube6", "pCube7"):
    if not cmds.objExists(o): continue
    b = cmds.exactWorldBoundingBox(o)
    zmin, zmax = b[2], b[5]
    f = (zmax - NEWMIN) / (zmax - zmin)
    sz = cmds.getAttr(o + ".sz")
    piv = cmds.xform(o, q=True, ws=True, sp=True)
    cmds.xform(o, ws=True, sp=(piv[0], piv[1], zmax), rp=(piv[0], piv[1], zmax))
    cmds.setAttr(o + ".sz", sz * f)
    res[o] = cmds.exactWorldBoundingBox(o)
cmds.file(save=True, type="mayaBinary", force=True)
panel = [x for x in cmds.getPanel(visiblePanels=True) if cmds.getPanel(typeOf=x) == "modelPanel"][0]
cmds.lookThru(panel, "CrashCam")
cmds.modelEditor(panel, e=True, displayAppearance="smoothShaded", displayTextures=True, grid=False, hud=False,
                 manipulators=False, selectionHiliteDisplay=False, locators=False, cameras=False, lights=False)
cmds.select(clear=True)
if not os.path.isdir(PB): os.makedirs(PB)
cmds.playblast(filename=PB + "/05_thefunny", format="image", compression="png", startTime=s, endTime=e,
               forceOverwrite=True, viewer=False, showOrnaments=False, offScreen=True, percent=100,
               widthHeight=(1280, 720), framePadding=4, editorPanelName=panel)
res["done"] = True
json.dump(res, open(LOG, "w"), indent=1)
