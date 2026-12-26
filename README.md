# Inkwash

Two poseable Blender characters from *The Boy Who Drew Cats*. Each has a continuous skin, a coat of native hair curves and controls for facial expression, posture and paw placement.

![Moon and Winter Wolf on the same studio floor](moon/Previews/At-Scale.png)

| Character | Posing and rebuild guide | Blender downloads |
| --- | --- | --- |
| Moon · Mackerel tabby | [Cat guide](moon/README.md) | [Lite](https://github.com/dhruv-sarda99/inkwash/releases/download/moon-v1.0.0/Moon-Lite.blend) · [Full](https://github.com/dhruv-sarda99/inkwash/releases/download/moon-v1.0.0/Moon.blend) |
| Winter Wolf · Grey wolf | [Wolf guide](wolf/README.md) | [Lite](https://github.com/dhruv-sarda99/inkwash/releases/download/wolf-v1.0.0/Winter-Wolf-Lite.blend) · [Full](https://github.com/dhruv-sarda99/inkwash/releases/download/wolf-v1.0.0/Winter-Wolf.blend) |

Both Lite editions are included in this repository. Open either file in **Blender 4.5 LTS**, or [build the shared scene](moon/Source/BUILD.md#shared-scene) to pose them together. Moon stands closer to the camera in the render above. Both rigs retain their native scale.

## Moon

![Moon stepping forward on three planted paws](moon/Previews/Crossing.png)

Moon has green-gold eyes, a striped coat and sixteen retractable claws. Her 58-bone rig includes a nineteen-joint tail. The Full model has 367,732 body quads and 931,284 hair curves. For a first pose, try **Turn** and **Twist ears** on **Moon • Controls**.

[Cat release](https://github.com/dhruv-sarda99/inkwash/releases/tag/moon-v1.0.0) · [Source](moon/Source/) · [File checksums](moon/SHA256SUMS)

## Winter Wolf

A grey wolf built for close-ups in Blender. A single rig drives the body, expression and winter coat in every view.

![Wolf in mid-step, looking back toward the camera](wolf/preview/crossing.jpg)

### Wolf editions

| Edition | Best for | Skin quads | Hair curves |
| --- | --- | ---: | ---: |
| [Lite · Blender file](https://github.com/dhruv-sarda99/inkwash/releases/download/wolf-v1.0.0/Winter-Wolf-Lite.blend) | Posing, blocking and quick changes | 218,296 | 177,794 |
| [Full · Blender file](https://github.com/dhruv-sarda99/inkwash/releases/download/wolf-v1.0.0/Winter-Wolf.blend) | Detailed stills and close-up work | 441,800 | 1,048,899 |

Both files open in **Blender 4.5 LTS** with the rig, native hair, materials, studio lighting and cameras included. No add-ons or external textures are needed. The repository includes [Lite](wolf/Winter-Wolf-Lite.blend) and the [source for both editions](wolf/src/). Full is available in the [release](https://github.com/dhruv-sarda99/inkwash/releases/tag/wolf-v1.0.0).

**Press F12** for the Cycles portrait. For a first pose, open **Object Properties → Custom Properties** on the selected **Wolf • Controls** object. Try moving **Turn** or **Blink**. To use the character in your own scene, append the **Winter wolf • Canis lupus** collection.

[Posing and rebuild guide](wolf/README.md) · [File checksums](wolf/SHA256SUMS)

### Expression and proportion

| Direct gaze | Warning |
| :---: | :---: |
| ![Winter coat and amber eyes, seen head-on](wolf/preview/portrait.jpg) | ![Raised lip, lowered ears and open jaw in three-quarter view](wolf/preview/warning.jpg) |

![Full side view of the wolf in its neutral stance](wolf/preview/profile.jpg)

These stills were rendered in Cycles from the Full edition. The rig has 49 bones, four optional paw targets and controls for the eyes, ears, muzzle, neck and tail. The coloured Solid preview uses fewer strands for posing. Final renders use the full groom of the selected edition.

## Permission

© 2026 dhruv-sarda99. All rights reserved. Friends with the owner’s permission may use and refine the characters within that permission. See the [rights notice](NOTICE.md) before reuse or redistribution.
