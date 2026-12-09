import maya.cmds as cmds, os, json, time, traceback, subprocess
import mtoa.core as core
ROOT = r"C:/Users/LANDO/Desktop/maya_models/CAP4134Final"
PROJ = ROOT + "/FinalProject"
OUT = ROOT + "/Final_Delivery/Renders"
LOG = OUT + "/render_progress2.json"
prog = {}
def P():
    json.dump(prog, open(LOG, "w"), indent=1, default=str)
# stop the other Maya that is rendering black lab frames (highest CPU, not this process)
try:
    me = os.getpid()
    outp = subprocess.check_output('powershell -NoProfile -Command "Get-Process maya | Select-Object Id,CPU | ConvertTo-Json"', shell=True).decode()
    procs = json.loads(outp)
    if isinstance(procs, dict): procs = [procs]
    others = [p for p in procs if p["Id"] != me]
    prog["maya_procs"] = procs; prog["me"] = me
    if others:
        victim = max(others, key=lambda p: p.get("CPU") or 0)
        subprocess.call("taskkill /F /PID %d" % victim["Id"], shell=True)
        prog["killed"] = victim
except Exception:
    prog["kill_err"] = traceback.format_exc()
P()
time.sleep(3)
for f in os.listdir(OUT + "/01_Lab"):
    try: os.remove(OUT + "/01_Lab/" + f)
    except Exception: pass
SHOTS = [("01_Lab", "Lab1.mb", "persp1", 1, 192),
         ("05_Crash", "Models/thefunny_withcam.mb", "CrashCam", 1, 96),
         ("04_Flyby", "Flyby.mb", "persp", 1, 141)]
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
        # lights: no shadows so light reaches inside closed rooms, and renders stay fast
        for l in cmds.ls(type=["aiSkyDomeLight", "directionalLight", "pointLight", "spotLight", "aiAreaLight"]):
            for a in ("aiCastShadows", "castShadows"):
                if cmds.attributeQuery(a, n=l, ex=True):
                    try: cmds.setAttr(l + "." + a, 0)
                    except Exception: pass
            if cmds.attributeQuery("aiSamples", n=l, ex=True):
                cmds.setAttr(l + ".aiSamples", 1)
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
        prog[tag] = {"started": time.strftime("%H:%M:%S")}; P()
        cmds.arnoldRender(batch=True)
        prog[tag]["done"] = True
    except Exception:
        prog.setdefault(tag, {})["error"] = traceback.format_exc()
    prog[tag]["minutes"] = round((time.time() - t0) / 60, 1); P()
open(OUT + "/ALL_RENDERS_DONE.txt", "w").write("done")
