import maya.cmds as cmds, os, json, time, traceback
import mtoa.core as core
ROOT = r"C:/Users/LANDO/Desktop/maya_models/CAP4134Final"
PROJ = ROOT + "/FinalProject"
OUT = ROOT + "/Final_Delivery/Renders"
LOG = OUT + "/render_progress.json"
SHOTS = [("02_BlackHole", "BlackHoleScene.ma", "ShotCam", 1, 200),
         ("01_Lab", "Lab1.mb", "persp1", 1, 192),
         ("05_Crash", "Models/thefunny_withcam.mb", "CrashCam", 1, 96),
         ("04_Flyby", "Flyby.mb", "persp", 1, 141)]
prog = {}
cmds.workspace(PROJ, openWorkspace=True)
for tag, rel, cam, s, e in SHOTS:
    t0 = time.time()
    try:
        cmds.file(PROJ + "/" + rel, open=True, force=True, prompt=False)
        core.createOptions()
        if "defaultArnoldDriver" not in (cmds.listConnections("defaultArnoldRenderOptions.drivers") or []):
            cmds.connectAttr("defaultArnoldDriver.message", "defaultArnoldRenderOptions.drivers", na=True)
        cmds.setAttr("defaultArnoldDriver.aiTranslator", "png", type="string")
        cmds.setAttr("defaultArnoldRenderOptions.renderDevice", 0)
        cmds.setAttr("defaultArnoldRenderOptions.AASamples", 3)
        cmds.setAttr("defaultRenderGlobals.animation", 1)
        cmds.setAttr("defaultRenderGlobals.putFrameBeforeExt", 1)
        cmds.setAttr("defaultRenderGlobals.extensionPadding", 4)
        cmds.setAttr("defaultRenderGlobals.startFrame", s); cmds.setAttr("defaultRenderGlobals.endFrame", e)
        cmds.setAttr("defaultResolution.width", 1920); cmds.setAttr("defaultResolution.height", 1080)
        cs = cmds.listRelatives(cam, shapes=True)[0]
        for c in cmds.ls(type="camera"):
            cmds.setAttr(c + ".renderable", c == cs)
        cmds.setAttr("defaultRenderGlobals.imageFilePrefix", OUT + "/" + tag + "/" + tag, type="string")
        cmds.file(save=True, force=True)
        prog[tag] = {"started": time.strftime("%H:%M:%S")}
        json.dump(prog, open(LOG, "w"), indent=1)
        cmds.arnoldRender(batch=True)
        prog[tag]["done"] = True
    except Exception:
        prog.setdefault(tag, {})["error"] = traceback.format_exc()
    prog[tag]["minutes"] = round((time.time() - t0) / 60, 1)
    json.dump(prog, open(LOG, "w"), indent=1)
open(OUT + "/ALL_RENDERS_DONE.txt", "w").write("done")
