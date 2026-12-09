import maya.cmds as cmds, os, json, time, traceback
ROOT = r"C:/Users/LANDO/Desktop/maya_models/CAP4134Final"
PROJ = ROOT + "/FinalProject"
OUT = ROOT + "/Final_Delivery/Renders"
LOG = OUT + "/render_progress6.json"
D = OUT + "/04_Flyby"
STARS = PROJ + "/sourceimages/stars.jpg"
prog = {"stars_exists": os.path.exists(STARS)}
def P(): json.dump(prog, open(LOG, "w"), indent=1, default=str)
try:
    cmds.workspace(PROJ, openWorkspace=True)
    cmds.file(PROJ + "/Flyby.mb", open=True, force=True, prompt=False)
    for f in ("StarSkyFile", "file1"):
        if cmds.objExists(f):
            cmds.setAttr(f + ".fileTextureName", STARS, type="string")
    if cmds.objExists("base_color_texture_ncl1_2"):
        cmds.setAttr("base_color_texture_ncl1_2.fileTextureName", PROJ + "/Models/Car/CarTexture.png", type="string")
    info = {}
    for t in cmds.ls(type="transform"):
        sh = cmds.listRelatives(t, shapes=True, type="mesh")
        if sh:
            b = cmds.exactWorldBoundingBox(t)
            info[t] = [round(x) for x in b]
            if t not in ("StarSky", "CarBody") and "Wheel" not in t and "Spoiler" not in t and (b[3]-b[0]) > 50:
                cmds.setAttr(t + ".visibility", 0); info[t].append("hidden")
    prog["meshes"] = info
    cam = [c for c in cmds.ls(type="camera") if cmds.getAttr(c + ".renderable")]
    prog["render_cams"] = cam
    prog["sky_sg"] = cmds.listConnections(cmds.listRelatives("StarSky", shapes=True)[0], type="shadingEngine")
    cmds.file(save=True, force=True)
    for f in os.listdir(D):
        try: os.remove(os.path.join(D, f))
        except Exception: pass
    cmds.setAttr("defaultRenderGlobals.startFrame", 60); cmds.setAttr("defaultRenderGlobals.endFrame", 60)
    cmds.arnoldRender(batch=True)
    tf = D + "/04_Flyby.0060.png"
    size = os.path.getsize(tf) if os.path.exists(tf) else 0
    prog["test_size"] = size; P()
    if size > 200000:
        cmds.setAttr("defaultRenderGlobals.startFrame", 1); cmds.setAttr("defaultRenderGlobals.endFrame", 141)
        prog["started"] = time.strftime("%H:%M:%S"); P()
        cmds.arnoldRender(batch=True)
        prog["done"] = True
    else:
        prog["stopped"] = "test frame still empty"
except Exception:
    prog["error"] = traceback.format_exc()
P()
