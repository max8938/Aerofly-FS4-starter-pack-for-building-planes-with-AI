# Starter pack for new Aerofly FS 4 plane creation with AI

What was learned while building an earlier add-on plane, for use with Claude Code in a new project, plus scripts that work for any plane.

## How to start
1. Copy everything inside this folder into the main folder of the new project.
2. Fill in section 0 of [CLAUDE.md](CLAUDE.md): aircraft, short name, cockpit style, reference material. It also lists working rules (commit after each change, keep the manual current, saved flights may be overwritten); delete those you don't want.
3. Add your reference material: the real plane's handbook, three-view, photos, performance tables.
4. Start Claude Code in that folder. It reads `CLAUDE.md` by itself; the setup to check in the first session is in section 1.

You need Windows, Aerofly FS 4, the Aerofly FS 4 Aircraft SDK with its Aircraft Converter, Blender with the Aerofly export add-on, and Python 3 with numpy and Pillow. Let Claude use the computer, so that it can test in the simulator itself.

## What is in it
| File | What it does |
|---|---|
| [CLAUDE.md](CLAUDE.md) | The instructions: building and converting, system wiring, flight model, model and textures, cockpit, tablet with moving map, testing, known pitfalls |
| [tools/check.py](tools/check.py) | Checks a plane's configuration before it goes into Aerofly: broken links, misspelt properties, missing sounds or meshes, start states, joints that are too stiff |
| [tools/check_model.py](tools/check_model.py) | Finds model faults that Blender hides: black speckles, and faces that would show as holes from a seat |
| [tools/live.py](tools/live.py) | Shows, records and replays flight data; needs the bridge `FinalCallATC_AF4_bridge.dll` in `Documents\Aerofly FS 4\external_dll` |
| [tools/open_converter.ps1](tools/open_converter.ps1) | Opens the Aircraft Converter for a plane folder; then click Convert |
| [tools/tmd.py](tools/tmd.py) | File reader used by `check.py` |

## Using the scripts
Run them from the main folder of the project. `<SDK>` is the SDK folder, `<plane>` the short name of the plane.

```
python tools/check.py "<SDK>/aircraft/<plane>"
blender -b <plane>.blend --python tools/check_model.py -- 1.0,0.4,1.0
python tools/live.py show 20 IndicatedAirspeed VerticalSpeed
powershell -ExecutionPolicy Bypass -File tools/open_converter.ps1 "<SDK>\aircraft\<plane>"
```
The numbers after `--` are the position of an eye in the cockpit in metres: forward, left, up. If `blender` is not found, use the full path of `blender.exe`.

- **FAIL** from `check.py` most likely stops the plane from loading or leaves something dead.
- **HINT** means that no stock plane does the same. Look first at unknown classes and properties; unusual outputs often work.

## Limits
- The checks cannot find wrong values, reversed signs or faulty logic. `CLAUDE.md` lists three more checks to write for each plane: cockpit pose, switch logic and performance.
- `live.py` was tested with a running Aerofly in December 2026. It shows nothing until a flight is loaded.
- `open_converter.ps1` was tested only up to its "already open" check. Its start command is the one used in the earlier project.
- Statements in `CLAUDE.md` marked *(inferred)* or *(untested)* are just that.
