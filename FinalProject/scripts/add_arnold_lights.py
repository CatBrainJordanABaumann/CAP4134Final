import maya.cmds as cmds, json
import mtoa.utils as mu
ROOT = r"C:/Users/LANDO/Desktop/maya_models/CAP4134Final"
PROJ = ROOT + "/FinalProject"
log = {}
for tag, rel in [("04_Flyby", "Flyby.mb"), ("05_Crash", "Models/thefunny_withcam.mb")]:
    cmds.file(PROJ + "/" + rel, open=True, force=True, prompt=False)
    sd = mu.createLocator("aiSkyDomeLight", asLight=True)
    shp = sd[0] if cmds.objectType(sd[0]) == "aiSkyDomeLight" else cmds.listRelatives(sd[0], shapes=True)[0]
    cmds.setAttr(shp + ".camera", 0)
    cmds.setAttr(shp + ".intensity", 0.35 if tag == "04_Flyby" else 1.0)
    dl = cmds.directionalLight(intensity=2.0 if tag == "04_Flyby" else 1.2)
    cmds.xform(cmds.listRelatives(dl, parent=True)[0], ro=(-45, 35, 0))
    cmds.file(save=True, force=True)
    log[tag] = [shp, dl]
cmds.file(new=True, force=True)
json.dump(log, open(ROOT + "/Final_Delivery/_working_files/arnold_lights_log.json", "w"))
