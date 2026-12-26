# Rebuilding Moon

Skip this step to use the supplied Blender models. Run the commands from `moon/Source` in a checkout of this repository. The commands assume Blender 4.5 LTS is on your path. You may substitute the absolute path to its executable.

## Build

Use a Python environment with NumPy and SciPy installed. The geometry scripts run under that interpreter. Blender uses its own bundled Python for assembly and tests.

```text
python -m pip install -r requirements.txt
python make.py --edition lite --blender blender
python make.py --edition full --blender blender
```

The builder writes intermediate arrays to the edition folder inside cache, the model to release and a JSON report to qc. To keep an existing build use a fresh directory with `--out`. Use `--stage geometry`, `--stage assemble` or `--stage check` for an individual stage. A rebuild uses fixed random seeds. Byte-for-byte equivalence across Python libraries or Blender versions is not guaranteed.

## Render a study

For the Full examples place [Moon.blend](https://github.com/dhruv-sarda99/inkwash/releases/download/moon-v1.0.0/Moon.blend) in `moon/` alongside the Lite file, or change the path following `--load` to use your build. Both editions support the same studies.

```text
blender --background --factory-startup --disable-autoexec --python-exit-code 1 --python studio.py -- --load ../Moon.blend --shots whole --study standing --width 1920 --samples 24 --out profile
blender --background --factory-startup --disable-autoexec --python-exit-code 1 --python studio.py -- --load ../Moon.blend --shots trail --study stride --width 1920 --samples 24 --out crossing
blender --background --factory-startup --disable-autoexec --python-exit-code 1 --python studio.py -- --load ../Moon-Lite.blend --shots quarter --study listen --width 900 --samples 12 --out listening
blender --background --factory-startup --disable-autoexec --python-exit-code 1 --python studio.py -- --load ../Moon.blend --shots whole --study transfer --width 1520 --samples 19 --out right
blender --background --factory-startup --disable-autoexec --python-exit-code 1 --python studio.py -- --load ../Moon.blend --shots whole --study transfer_left --opposite --width 1520 --samples 19 --out left
```

The PNGs appear in qc. The presets are independent still poses. Start each one from a freshly opened model. To change just a control add `--pose "Turn=-12,Blink=0.1"`. Use the table below with `--shots`, `--study`, `--width` and `--samples` to reproduce each Full study. The final command above uses `--opposite` to place the physical camera on the other side.

| Gallery image | Camera | Study | Width | Samples |
| --- | --- | --- | ---: | ---: |
| Portrait | portrait | portrait | 1664 | 26 |
| Listening | quarter | listen | 1536 | 22 |
| Profile | whole | standing | 1920 | 24 |
| Mid-step | trail | stride | 1920 | 24 |
| Warning | quarter | warning | 1536 | 24 |
| Hip and thigh | haunch | stride | 1400 | 18 |
| From behind | behind with `--opposite` | standing | 1440 | 18 |
| Other rear view | behind | standing | 1440 | 18 |
| Right paw lifted | whole | transfer | 1520 | 19 |
| Left paw lifted | whole with `--opposite` | transfer_left | 1520 | 19 |

Further poses include curious, relax, blink, turn, step, reach, lift, gather and stalk.

## Checks

```text
blender --background --factory-startup --disable-autoexec --python-exit-code 1 --python validate.py -- ../Moon.blend full
blender --background --factory-startup --disable-autoexec --python-exit-code 1 --python footprint.py -- ../Moon.blend
blender --background --factory-startup --disable-autoexec --python-exit-code 1 --python rear_check.py -- ../Moon.blend
blender --background --factory-startup --disable-autoexec --python-exit-code 1 --python claw_check.py -- ../Moon.blend full
blender --background --factory-startup --disable-autoexec --python-exit-code 1 --python mandible.py -- ../Moon.blend full
blender --background --factory-startup --disable-autoexec --python-exit-code 1 --python usage_qc.py -- ../Moon.blend full-append
```

Validation checks the body surface, control drivers, hair attachments, eyes and planted feet. The footprint test moves the head and tail while monitoring the feet and compares every pad with its target. It checks the direction of knee and hock flexion on both sides in six poses, including two with a raised hind paw. The claw test uses the evaluated skin to measure retraction and deployment. The mandible test checks that the chin follows the lower teeth at four jaw openings. The append test uses a clean scene and checks the saved result before producing a Solid preview.

The rear leg check moves one paw in isolation while tracking the other three. It measures bone lengths, knee and hock orientation and the surface edges of the thigh and lower leg. There are four forward offsets and three lift heights per side. The files in [Checks](../Checks/) contain measurements in millimetres, angles in degrees and dimensionless edge length ratios.

## Shared scene

Create a self-contained scene of both characters from the two Lite models included in the repository. The [shared studio preview](../Previews/At-Scale.png) uses the Full versions.

```text
blender --background --factory-startup --disable-autoexec --python-exit-code 1 --python pair.py -- --cat ../Moon-Lite.blend --wolf ../../wolf/Winter-Wolf-Lite.blend --samples 0 --save release/StudioPair.blend
```

To render directly use the desired Full files, supply a positive sample count, omit `--save` and add `--width 1836 --samples 20 --out Together`. The result appears in qc. The scripts never need credentials.

Check the new Lite pair with the command below. This test measures each animal while the other turns, then checks that both return to the starting pose.

```text
blender --background --factory-startup --disable-autoexec --python-exit-code 1 --python pair_check.py -- release/StudioPair.blend
```
