# Artwork

Every machine is a 3D model rendered with RimWorld's fixed camera: only the machine turns, never the light or the camera.
One unit is one tile and the front is -Y. All patients lie on the same size of bed.

- `source/`: the owner's pictures (made with Gemini) that the models follow. `ct_biobed_enclosed.png` has the CT scanner
  (left) and the biobed (middle), which are **not modelled yet**; `bed_machines_first.png` is an earlier version.
- `machines/`: the ten machines from all four sides. `hyperbaric` and `incubator` also come as `base` and `dome`, so a
  patient can be drawn in between.
- `mri/`: the MRI whole, and in layers (`base`, `table`, `strap`, `cover`) so the table can slide with a patient on it.
- `preview/`: animations and sheets for looking at, not for the game.

## Rendering

Needs `bpy` (Blender as a Python module), numpy, scipy and Pillow; the previews also need cairosvg and ffmpeg.

    python3 Source/Art/machines.py <out folder> <pixels> south,east,north,west [machine ...]
    python3 Source/Art/animate.py <frames folder> south [machine ...]
    python3 Source/Art/preview.py <frames folder> all|sides out.mp4
    python3 Source/Art/mri_model.py <out folder> <pixels> south,east,north,west
    python3 Source/Art/mri_layers.py            # writes /tmp/mri/L, which mri_animation.py reads

`scene3d.py` is a copy of the one in Slopkea Furniture.
