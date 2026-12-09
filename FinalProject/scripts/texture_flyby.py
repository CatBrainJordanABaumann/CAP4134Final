import maya.cmds as cmds, os, json
ROOT = r"C:/Users/LANDO/Desktop/maya_models/CAP4134Final"
PROJ = ROOT + "/FinalProject"
PB = ROOT + "/Final_Delivery/Playblasts/04_Flyby"
LOG = ROOT + "/Final_Delivery/_working_files/texture_flyby_log.json"
log = {}
def L(k, v):
    log[k] = v; json.dump(log, open(LOG, "w"), indent=1, default=str)
cmds.workspace(PROJ, openWorkspace=True)
cmds.file(PROJ + "/Flyby.mb", open=True, force=True, prompt=False)
index = {}
for d, _, fs in os.walk(PROJ + "/Models"):
    for f in fs:
        if f.lower().endswith((".png", ".jpg", ".jpeg", ".tga")):
            index.setdefault(f.lower(), os.path.relpath(os.path.join(d, f), PROJ).replace("\\", "/"))
for f in os.listdir(PROJ + "/sourceimages"):
    index.setdefault(f.lower(), "sourceimages/" + f)
rep = []
for f in cmds.ls(type="file"):
    p = cmds.getAttr(f + ".fileTextureName") or ""
    full = p if os.path.isabs(p) else os.path.join(PROJ, p)
    base = os.path.basename(p.replace("\\", "/")).lower()
    if base and not os.path.exists(full) and base in index:
        cmds.setAttr(f + ".fileTextureName", index[base], type="string"); rep.append((f, index[base]))
L("repathed", rep)
mats = {}
def mat_for(rel):
    if rel in mats: return mats[rel]
    n = os.path.splitext(os.path.basename(rel))[0]
    sh = cmds.shadingNode("lambert", asShader=True, name="Tex_" + n)
    fn = cmds.shadingNode("file", asTexture=True, name="Tex_" + n + "_file")
    p2 = cmds.shadingNode("place2dTexture", asUtility=True)
    cmds.connectAttr(p2 + ".outUV", fn + ".uvCoord"); cmds.connectAttr(p2 + ".outUvFilterSize", fn + ".uvFilterSize")
    cmds.setAttr(fn + ".fileTextureName", rel, type="string")
    cmds.connectAttr(fn + ".outColor", sh + ".color")
    sg = cmds.sets(renderable=True, noSurfaceShader=True, empty=True, name=sh + "SG")
    cmds.connectAttr(sh + ".outColor", sg + ".surfaceShader")
    mats[rel] = sg
    return sg
done = []
for m in cmds.ls(type="mesh", noIntermediate=True, long=True):
    t = cmds.listRelatives(m, parent=True, fullPath=True)[0]
    short = t.split("|")[-1].lower(); path = t.lower()
    rel = None
    if "spoiler" in short: rel = "Models/Car/SpoilerTexture.png"
    elif any(k in short for k in ("wheel", "tire")): rel = "Models/Car/TireTexture.png"
    elif "carbody" in path: rel = "Models/Car/CarTexture.png"
    elif "door" in short: rel = "Models/Lab/DoorTexture.png"
    elif "person" in short or "human" in short or "scientist" in short: rel = "Models/Lab/PersonTexture.png"
    elif "light" in short or "lamp" in short: rel = "Models/Lab/LightTexture.png"
    if rel and os.path.exists(PROJ + "/" + rel):
        cmds.sets(m, e=True, forceElement=mat_for(rel)); done.append((t, rel))
L("assigned", done)
L("all_meshes", [cmds.listRelatives(m, parent=True)[0] for m in cmds.ls(type="mesh", noIntermediate=True)])
cmds.file(save=True, force=True)
panel = [x for x in cmds.getPanel(visiblePanels=True) if cmds.getPanel(typeOf=x) == "modelPanel"][0]
cmds.lookThru(panel, "persp")
cmds.modelEditor(panel, e=True, displayAppearance="smoothShaded", displayTextures=True, grid=False, hud=False,
                 manipulators=False, selectionHiliteDisplay=False, locators=False, cameras=False, lights=False, nurbsCurves=False)
cmds.select(clear=True)
for f in os.listdir(PB):
    os.remove(os.path.join(PB, f))
s = cmds.playbackOptions(q=True, min=True); e = cmds.playbackOptions(q=True, max=True)
cmds.playblast(filename=PB + "/04_Flyby", format="image", compression="png", startTime=s, endTime=e,
               forceOverwrite=True, viewer=False, showOrnaments=False, offScreen=True, percent=100,
               widthHeight=(1280, 720), framePadding=4, editorPanelName=panel)
L("done", True)
