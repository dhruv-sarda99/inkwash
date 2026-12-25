# Working with Winter Wolf

[Download the model](../README.md) · [Permission notice](../NOTICE.md) · [Source](src/)

## First pose

1. Open either `.blend` file in Blender 4.5 LTS. The opening camera faces the wolf. Press **F12** to render the full coat for that edition. The first render can take several minutes on a laptop.
2. Find **Wolf • Controls** under **00 Pose** in the Outliner. It should already be selected. Open **Object Properties** (orange square) and expand **Custom Properties**.
3. Try **Turn** at −25 and **Look sideways** at 6. The fur, lids and whiskers follow the head. Right-click a property and choose **Reset to Default Value** to restore it.
4. Press **Numpad 0** to leave the camera. Enable **Overlays** in the viewport header to see the bones and foot controls. Select **Wolf • Armature** and enter Pose Mode for the spine, shoulders and legs.

The opening view uses a thinner coloured coat in Solid shading. For a live Cycles preview, turn **Solid preview** off and switch to Rendered shading. F12 always uses the actual hair. You can hide the **05 Groom** collection with its eye icon while adjusting a pose.

## Controls

| Property | Effect |
| --- | --- |
| Carriage | Raises or lowers the neck while counter-rotating the head. |
| Turn, Pitch, Tilt | Turn the head, lift the muzzle and roll the head in degrees. Positive Turn is the wolf’s left. |
| Look sideways, Look up | Steer both eyes in degrees. |
| Blink | Moves both eyelids around the corneas. 0 is open and 1 is closed. |
| Ears, Ear offset | Fold the ears back and introduce a left–right difference. |
| Jaw, Snarl | Open the jaw and lift the upper lip. For the warning pose, try 0.14 and 0.92 with Ears at 0.83. |
| Brush | Bends the tail to either side. |
| Plant paws | Switches the four legs to inverse kinematics (IK). |
| Solid preview | Reduces strand density and shows vertex colours for interactive posing. |

The whole wolf follows the **Controls** object. To shift weight with feet planted, enable **Plant paws**, then move **Pelvis** in Pose Mode. To lift one foot, move its **Paw** circle in Object Mode. The target is at ground level. Its rotation changes the foot angle. Keep targets within reach of the leg, or move the shoulder or hip. The solver does not stretch bones or simulate ground collision. Switch **Plant paws** off to rotate the leg bones directly.

## Bring the wolf into another scene

Use **File → Append**, open the downloaded file, enter **Collection**, then select **Winter wolf • Canis lupus**. That collection includes the body, rig, groom and controls. The cameras, floor and lighting stay in the studio scene. Use Cycles and add lighting in the destination scene.

Both editions have the same bone names and control layout. Their skin vertices and hair roots differ. Transfer poses by bone name and control values. Keep each edition’s mesh, surface UVs and groom together.

The **Root binding** UV layer holds a separate island per skin quad. The **Pigment**, **Detail space**, **Winter** and **surface_uv_coordinate** attributes are part of the asset. Preserve these when editing. Remeshing, changing face order or repacking the binding UVs requires a new groom binding. Keep a working copy before doing that.

## Rebuild from source

The downloaded Blender files work on their own. Only contributors changing the procedural model need the build tools.

The release was built with Blender 4.5.9 LTS, Python 3.12, NumPy and SciPy. Use a separate Python environment. From the repository root, with `blender` on your PATH, run

```sh
python -m pip install -r wolf/src/requirements.txt
python wolf/src/make.py --edition lite
python wolf/src/make.py --edition full
```

Use `--blender "path/to/blender"` to select a specific executable. The script generates geometry with standard Python, assembles the project in Blender and reopens the file to test it with script auto-execution disabled. By default it saves to `wolf/src/release/`. Use a fresh `--out` directory to retain previous builds.

| Area | Source files |
| --- | --- |
| Scale and common landmarks | `frame.py` uses centimetres with +X forward and +Z up. Blender coordinates use metres. |
| Skin and head | `form.py`, `skull.py` and `surface.py` generate the connected quad skin. |
| Eyes, muzzle, teeth and claws | `features.py` and `bite.py` build independent detail meshes. |
| Fur and markings | `coat.py`, `groom.py` and `vellus.py` define colour, direction, length and root attachment. |
| Rig | `skeleton.py`, `binding.py`, `rig.py`, `lids.py` and `contact.py` define the rest skeleton, weights, expressions and feet. |
| Presentation | `studio.py`, `poses.py`, `viewport.py` and `finish.py` create the studio, still poses, display options and portable file. |
| Verification | `validate.py` checks skin topology, attachment distances, driver evaluation, foot placement and dependencies. |

The `--stage` option accepts `geometry`, `assemble`, `check` or `all`. Geometry data is local to each edition in `wolf/src/cache/`. Test reports and stills appear in `wolf/src/qc/`.

### Render the study poses

These examples use the checked-in Lite file. Replace its path with the Full download to render the denser coat. Each command opens a new scene and writes a PNG without changing the model.

```sh
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P wolf/src/studio.py -- --load wolf/Winter-Wolf-Lite.blend --out study --shots portrait,whole --width 1000 --samples 16
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P wolf/src/studio.py -- --load wolf/Winter-Wolf-Lite.blend --study crossing --out step --shots trail --width 1200 --samples 16
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P wolf/src/studio.py -- --load wolf/Winter-Wolf-Lite.blend --study warning --out snarl --shots quarter --width 1000 --samples 16
```

Other study names are `watch` and `rest`. Additional camera names are `face`, `profile`, `hero`, `stand`, `behind`, `iris`, `muzzle` and `feet`. The command sets the correct aspect ratio for each camera.

### Share a refinement

If you have the owner’s permission, make a branch and submit the source changes with a small before-and-after still from the same camera. Include the edition, Blender version and pose used. Keep caches, personal files and generated builds out of the change.
