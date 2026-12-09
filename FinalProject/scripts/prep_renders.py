import maya.cmds as cmds, maya.mel as mel, os, json, subprocess
ROOT = r"C:/Users/LANDO/Desktop/maya_models/CAP4134Final"
PROJ = ROOT + "/FinalProject"
OUT = ROOT + "/Final_Delivery/Renders"
LOG = ROOT + "/Final_Delivery/_working_files/prep_renders_log.json"
log = {}
def L(k, v):
    log[k] = v; json.dump(log, open(LOG, "w"), indent=1, default=str)
SHOTS = [("01_Lab", "Lab1.mb", "persp1", 1, 192),
         ("02_BlackHole", "BlackHoleScene.ma", "ShotCam", 1, 200),
         ("04_Flyby", "Flyby.mb", "persp", 1, 141),
         ("05_Crash", "Models/thefunny_withcam.mb", "CrashCam", 1, 96)]
if not cmds.pluginInfo("mtoa", q=True, loaded=True):
    cmds.loadPlugin("mtoa")
cmds.workspace(PROJ, openWorkspace=True)
bat = ["@echo off", 'set R="C:\\Program Files\\Autodesk\\Maya2027\\bin\\Render.exe"']
for tag, rel, cam, s, e in SHOTS:
    info = {}
    try:
        cmds.file(PROJ + "/" + rel, open=True, force=True, prompt=False)
        cmds.setAttr("defaultRenderGlobals.currentRenderer", "arnold", type="string")
        mel.eval("RenderGlobalsWindow;") if False else None
        if not cmds.objExists("defaultArnoldRenderOptions"):
            import mtoa.core as core; core.createOptions()
        cmds.setAttr("defaultArnoldRenderOptions.renderDevice", 0)
        cmds.setAttr("defaultArnoldRenderOptions.AASamples", 3)
        cmds.setAttr("defaultArnoldDriver.aiTranslator", "png", type="string")
        cmds.setAttr("defaultRenderGlobals.animation", 1)
        cmds.setAttr("defaultRenderGlobals.putFrameBeforeExt", 1)
        cmds.setAttr("defaultRenderGlobals.extensionPadding", 4)
        cmds.setAttr("defaultRenderGlobals.startFrame", s)
        cmds.setAttr("defaultRenderGlobals.endFrame", e)
        cmds.setAttr("defaultResolution.width", 1920); cmds.setAttr("defaultResolution.height", 1080)
        cmds.setAttr("defaultResolution.deviceAspectRatio", 1.7778)
        cs = cmds.listRelatives(cam, shapes=True)[0]
        for c in cmds.ls(type="camera"):
            cmds.setAttr(c + ".renderable", c == cs)
        lights = cmds.ls(type=["directionalLight", "pointLight", "spotLight", "areaLight", "aiSkyDomeLight", "aiAreaLight", "ambientLight"])
        info["lights_before"] = lights
        if not lights:
            import mtoa.utils as mu
            sd = mu.createLocator("aiSkyDomeLight", asLight=True)
            sdt = cmds.listRelatives(sd[0], parent=True)[0] if cmds.objectType(sd[0]) != "transform" else sd[0]
            shp = cmds.listRelatives(sdt, shapes=True)[0]
            cmds.setAttr(shp + ".intensity", 0.0 if tag == "04_Flyby" else 1.0)
            cmds.setAttr(shp + ".camera", 0)
            info["added_skydome"] = sdt
            if tag == "04_Flyby":
                dl = cmds.directionalLight(intensity=2.0)
                cmds.xform(cmds.listRelatives(dl, parent=True)[0], ro=(-40, 30, 0)); info["added_dir"] = dl
        if tag == "02_BlackHole":
            im = cmds.ls(type="aiImagerLensEffects")
            vals = {}
            for i in im:
                for a in cmds.listAttr(i, keyable=False, settable=True) or []:
                    al = a.lower()
                    try:
                        if "bloom" in al and "strength" in al: cmds.setAttr(i + "." + a, 0.3)
                        elif "bloom" in al and "threshold" in al: cmds.setAttr(i + "." + a, 2.0)
                        elif al in ("bloom_radius", "bloomradius", "radius", "simple_radius"): cmds.setAttr(i + "." + a, 4.0)
                    except Exception: pass
                for a in cmds.listAttr(i) or []:
                    if any(k in a.lower() for k in ("bloom", "radius", "mode", "enable")):
                        try: vals[a] = cmds.getAttr(i + "." + a)
                        except Exception: pass
            info["imagers"] = im; info["lens_vals"] = vals
            info["imager_conn"] = cmds.listConnections("defaultArnoldRenderOptions.imagers") or []
        cmds.file(save=True, force=True)
        d = OUT + "/" + tag
        if not os.path.isdir(d): os.makedirs(d)
        sp = (PROJ + "/" + rel).replace("/", "\\")
        bat.append('%%R%% -r arnold -proj "%s" -s %d -e %d -cam %s -rd "%s" -im %s -of png -ai:lve 1 "%s" > "%s\\render_log.txt" 2>&1'
                   % (PROJ.replace("/", "\\"), s, e, cam, d.replace("/", "\\"), tag, sp, d.replace("/", "\\")))
    except Exception as ex:
        info["error"] = str(ex)
    L(tag, info)
bat.append('echo done > "%s\\ALL_RENDERS_DONE.txt"' % OUT.replace("/", "\\"))
bp = OUT + "/render_all.bat"
open(bp, "w").write("\r\n".join(bat) + "\r\n")
cmds.file(new=True, force=True)
subprocess.Popen(["cmd", "/c", bp.replace("/", "\\")], creationflags=0x00000010 | 0x00004000)
L("launched", bp)
