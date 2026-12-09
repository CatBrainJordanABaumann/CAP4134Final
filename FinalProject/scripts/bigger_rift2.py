import maya.cmds as cmds, os, json
ROOT = r"C:/Users/LANDO/Desktop/maya_models/CAP4134Final"
PROJ = ROOT + "/FinalProject"
PB = ROOT + "/Final_Delivery/Playblasts/02_BlackHole_v3"
if not cmds.file(q=True, sn=True).endswith("BlackHoleScene.ma"):
    cmds.workspace(PROJ, openWorkspace=True)
    cmds.file(PROJ + "/BlackHoleScene.ma", open=True, force=True, prompt=False)
DISK_TOP = 1.0
rs = 5.0
g = "rift2_place"
cmds.setAttr(g + ".s", rs, rs, rs)
cmds.setAttr(g + ".ty", DISK_TOP + 14.17 * rs * 0.42 - 7.858 * rs)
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
json.dump({"done": True, "rs": rs}, open(ROOT + "/Final_Delivery/_working_files/rift2_log.json", "w"))
