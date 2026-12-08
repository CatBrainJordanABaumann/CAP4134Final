import maya.cmds as cmds
import glob
import os

NODE = "file1"
FOLDER = r"C:\Users\LANDO\Documents\maya\projects\FinalProject\sourceimages"

# Count how many halo images exist
num_images = len(glob.glob(os.path.join(FOLDER, "halo.*.png")))

# Get the timeline range
start = int(cmds.playbackOptions(query=True, minTime=True))
end = int(cmds.playbackOptions(query=True, maxTime=True))

# Remove any old keys or expression on Image Number
cmds.cutKey(NODE, attribute="frameExtension", clear=True)
old = cmds.listConnections(NODE + ".frameExtension", type="expression") or []
if old:
    cmds.delete(old)

# One key per frame, wrapping back to image 1 after the last one
for frame in range(start, start + num_images + 1):
    image = (frame - start) % num_images + 1
    cmds.setKeyframe(NODE, attribute="frameExtension", time=frame, value=image)

# Stepped = jump straight to each number, no in-between values
cmds.keyTangent(NODE, attribute="frameExtension", outTangentType="step")
cmds.setInfinity(NODE, attribute="frameExtension", preInfinite="cycle", postInfinite="cycle")

print(f"Keyed one {num_images}-frame loop, cycling forever")