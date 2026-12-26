# Moon
### The Boy Who Drew Cats · Character study 02

Moon is a domestic shorthair with a brown-grey mackerel tabby coat, fine ear furnishings and green-gold eyes. The darker stripes follow the skin and coat roots. The face, limbs, ears and tail belong to one continuous body surface. The eyes, lids, teeth, claws, pads and whiskers are separate details on the same rig.

![Moon stepping forward and looking over her shoulder](Previews/Crossing.png)

[Download both editions](https://github.com/dhruv-sarda99/inkwash/releases/tag/moon-v1.0.0) · [Source files](Source/) · [Permission notice](../NOTICE.md)

| Portrait | Warning |
| :---: | :---: |
| ![Green-gold eyes, striped brow and ear furnishings](Previews/Portrait.png) | ![Moon pulls her ears back and shows her teeth](Previews/Warning.png) |

![Full profile of the tabby](Previews/Profile.png)

## Blender files

| File | Intended use | Body quads | Native hair curves |
| --- | --- | ---: | ---: |
| [Moon.blend](https://github.com/dhruv-sarda99/inkwash/releases/download/moon-v1.0.0/Moon.blend) | Close shots and final stills | 367,732 | 931,284 |
| [Moon-Lite.blend](Moon-Lite.blend) | Posing and scene layout | 197,054 | 245,086 |

Both cat files have the same 58-bone rig, controls and 13 camera positions. The [pose presets](Source/poses.py) work on either model. See the [build guide](Source/BUILD.md#shared-scene) to pose Moon beside Winter Wolf using the two Lite files included in this repository.

The files were built and checked in Blender 4.5.9 LTS with automatic script execution disabled. The models include the materials and coat data. No plug-ins, image textures or network connections are required to open them.

## Pose Moon

1. Open a copy of a model. The initial Solid view uses a lighter preview of the coloured strands. Press **F12** for the Cycles render. Switch off **Solid preview** on the controls for a rendered viewport.
2. Select **Moon • Controls** in **00 Pose**. Expand **Custom Properties** in Object Properties. The controls object also moves the entire animal. In the shared scene, **Wolf • Controls** acts on the wolf independently.
3. Use **Carriage** for the neck and **Turn**, **Pitch** and **Tilt** for the head. Adjust gaze, pupil size, eyelids and ears separately. Combine **Jaw** with **Snarl** for a warning. **Claws** moves the sixteen primary claws from retracted to extended.
4. Use **Tail height** and **Tail swing** for the base and **Tail curl** for the tip. The tail has nineteen connected bones.
5. Enable **Plant paws** before moving **Pelvis** in Pose Mode. The four circular paw controls place and orient the feet. Keep each target within reach. Leg stretching is disabled. With **Plant paws** off, pose the leg bones directly.
6. For a different shot use one of the cameras in **Studio • Cameras**. **whole**, **trail**, **behind** and **haunch** show the rear legs. **portrait**, **quarter**, **iris** and **muzzle** cover the face. The source render helper sets the intended aspect and floor visibility for each camera.

To bring Moon into another file use **File → Append**, open the desired model, then choose **Collection → Moon • Felis catus**. The marked collection contains only the animal and its controls. The studio stays behind. When using multiple animals in one scene, identify their paw targets inside the corresponding character collection.

The mesh and fur share a root binding. Preserve the **Root binding** UV islands, **surface_uv_coordinate**, vertex order, **Velvet** and **Pigment** if editing directly. Rebuild the groom if topology changes. Keep an untouched master.

## What was tested

In [six poses](Checks/Full-feet.json), Moon stands on all four paws or lifts one at a time. Each supporting pad stays within 0.03 mm of the floor. Both hind legs keep the knee ahead of the hip-to-hock line and the hock behind the knee-to-heel line.

An additional set of 24 target positions per model moves just one rear paw at a time. The other three sets of pads stayed fixed in [Full](Checks/Full-rear.json) and [Lite](Checks/Lite-rear.json). Both models passed the [jaw](Checks/Full-jaw.json) and [claw](Checks/Full-claws.json) checks.

In the [shared scene test](Checks/Pair.json), turning Moon’s head left the wolf still and vice versa. The two animals returned to their original poses after the test.

## Scope

These files contain poseable assets and still studies. They have no baked movement or automatic collision response. Foot placement, weight transfer and two-character contact must still be animated for each shot. Tests cover the supplied poses and control ranges sampled in the included check files.

[Source and rebuild instructions](Source/BUILD.md) · [Checksums](SHA256SUMS) · [Rights and permissions](../NOTICE.md)

## Hind legs

| Both paws planted | Stepping forward |
| :---: | :---: |
| ![Moon as seen from behind](Previews/Rear.png) | ![Left hind paw about to land](Previews/Step-Left.png) |
