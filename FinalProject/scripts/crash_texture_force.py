import maya.cmds as cmds, os, json
ROOT = r"C:/Users/LANDO/Desktop/maya_models/CAP4134Final"
PB = ROOT + "/Final_Delivery/Playblasts/05_thefunny_v5"
LOG = ROOT + "/Final_Delivery/_working_files/crash_v5_log.json"
s = int(cmds.playbackOptions(q=True, min=True)); e = int(cmds.playbackOptions(q=True, max=True))
mats = {}
def mat_for(texname):
    if texname in mats: return mats[texname]
    sh = cmds.shadingNode("lambert", asShader=True, name="CarTex_" + texname.split(".")[0])
    fn = cmds.shadingNode("file", asTexture=True, name="CarTex_" + texname.split(".")[0] + "_file")
    p2 = cmds.shadingNode("place2dTexture", asUtility=True)
    cmds.connectAttr(p2 + ".outUV", fn + ".uvCoord"); cmds.connectAttr(p2 + ".outUvFilterSize", fn + ".uvFilterSize")
    cmds.setAttr(fn + ".fileTextureName", "Models/Car/" + texname, type="string")
    cmds.connectAttr(fn + ".outColor", sh + ".color")
    sg = cmds.sets(renderable=True, noSurfaceShader=True, empty=True, name=sh + "SG")
    cmds.connectAttr(sh + ".outColor", sg + ".surfaceShader")
    mats[texname] = sg
    return sg
done = []
for m in cmds.ls(type="mesh", noIntermediate=True, long=True):
    t = cmds.listRelatives(m, parent=True, fullPath=True)[0]
    short = t.split("|")[-1].lower()
    path = t.lower()
    if "carbody" not in path and not any(k in short for k in ("wheel", "spoiler", "tire")):
        continue
    key = "SpoilerTexture.png" if "spoiler" in short else ("TireTexture.png" if ("wheel" in short or "tire" in short) else "CarTexture.png")
    cmds.sets(m, e=True, forceElement=mat_for(key)); done.append((t, key))
cmds.file(save=True, type="mayaBinary", force=True)
panel = [p for p in cmds.getPanel(visiblePanels=True) if cmds.getPanel(typeOf=p) == "modelPanel"][0]
cmds.lookThru(panel, "CrashCam")
cmds.modelEditor(panel, e=True, displayTextures=True, displayAppearance="smoothShaded")
cmds.select(clear=True)
if not os.path.isdir(PB): os.makedirs(PB)
cmds.playblast(filename=PB + "/05_thefunny", format="image", compression="png", startTime=s, endTime=e,
               forceOverwrite=True, viewer=False, showOrnaments=False, offScreen=True, percent=100,
               widthHeight=(1280, 720), framePadding=4, editorPanelName=panel)
json.dump({"assigned": done, "done": True}, open(LOG, "w"), indent=1)
