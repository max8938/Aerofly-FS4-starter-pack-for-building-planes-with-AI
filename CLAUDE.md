# Custom aircraft for Aerofly FS 4

Starting knowledge for building an add-on plane from nothing: 3D model, cockpit, flight model, systems, sounds. 

Unmarked statements were seen working in the simulator or read from its files. *(inferred)* and *(untested)* mean what they say. Where this file and the simulator disagree, trust the simulator and correct this file.

## 0. This project (fill in, then delete the hints)
- Aircraft and variant: ...
- Short name `<plane>`: lower case; it is the name of the folder and of the main files, e.g. `c172`
- Cockpit style and equipment (analog or glass, GPS or not): ...
- Reference material (handbook, three-view, photos, performance tables): ...
- Working rules: commit after each change. Keep the README, and the pilot's manual if there is one, up to date after significant changes. Aerofly's saved flights and routes may be overwritten while testing.

## 1. What you can do yourself
You are not limited to writing files. With computer control you can run the whole loop:

- **Start and operate Aerofly**: choose plane, airport and time of day, look around the cockpit, click switches, fly, take screenshots, compare them with the reference photos.
- **Reload the plane in a running simulator** after editing its `.tmd` files. This takes seconds and needs no conversion (section 4).
- **Read Aerofly's log** to find out why a plane does not load.
- **Read live flight data** (speed, attitude, engine speed) while it flies, if the bridge DLL is installed (section 13).
- **Render the model in Blender** from the command line and look at the pictures before anything goes into the simulator.
- **Read every stock aircraft's configuration**: the `.tmd` files are plain text and are the best documentation there is.

Do these things instead of asking the user to check. Do ask the user to judge looks, sound and VR: only they can.

### Setup to check in the first session
1. **Aerofly FS 4**, usually `C:\Program Files (x86)\Steam\steamapps\common\Aerofly FS 4 Flight Simulator`.
2. **Aerofly FS 4 Aircraft SDK** from IPACS. It holds the installer of the Aircraft Converter and the sample plane `dr400` with its Blender file, textures and configuration.
3. **Aircraft Converter**, installed from the SDK to `%LOCALAPPDATA%\Programs\Aerofly FS 4 Aircraft Converter`.
4. **Blender** with IPACS' export add-on `io_scene_tgi` (File > Export; it exports only, it cannot import).
5. **Python** with numpy and Pillow; Git.
6. **Developer mode**: in `Documents\Aerofly FS 4\main.mcf`, under `developer_settings`, set `<[bool][Enabled][true]>` with Aerofly closed. This adds the command **Reload aircraft** under Settings, Controls, General, Simulation. Give it a key. This file assumes **SHIFT-R**.
7. **Computer control** permission for Aerofly and the converter.
8. Read access to the Aerofly install folder, and write access to `Documents\Aerofly FS 4`.

### Where things are
| What | Where |
|---|---|
| Source of the plane | `<SDK>\aircraft\<plane>\` |
| Converted plane, loaded by the simulator | `Documents\Aerofly FS 4\aircraft\<plane>\` |
| Simulator log | `Documents\Aerofly FS 4\tm.log` |
| Converter log | `Documents\Aerofly FS 4 Aircraft Converter\tm_aircraft_converter.log` |
| Simulator settings, key bindings | `Documents\Aerofly FS 4\main.mcf`, `gc-map.mcf` |
| Stock aircraft | `<Aerofly install>\aircraft\` |

## 2. How to work
- **Generate everything with scripts** (Python for configuration and textures, Blender Python for the model) and change the scripts, never the exported files. A plane reaches thousands of objects; one layout file should feed geometry, textures, wiring and click spots, so that they cannot drift apart.
- **Measure before modelling.** Take stations from a three-view (position, width, height, cross-section) and join them with smooth curves. Fix the origin and axes on day one.
- **Prove the pipeline first**: a rough shape with simple physics that converts, loads and flies. Then the exterior, then flight model tuning, cockpit, systems, textures, sounds, liveries, manual.
- **Copy the wiring of a stock plane** for every system. An unknown property name stops the whole plane from loading.
- **Change one thing at a time** when hunting a fault in the simulator.
- **Write down new pitfalls** in this file: what happened, the cause, the fix, and how it was checked.
- **Respect licences.** IPACS' models, textures and sounds must not be shipped with your plane or put in its repository. The same goes for photo textures whose terms forbid redistribution; look for CC0. Use reference photos to understand the layout, and draw your own dials and textures.

### Repository
Commit scripts, `.tmd`, `.tmc` and hand-made assets. Leave out the SDK, `.blend`, `.tgi` and everything the scripts rebuild. Put `* -text` in `.gitattributes`, so that line endings stay as they are.

## 3. Files of a plane
| File | Contents |
|---|---|
| `<plane>.tgi` | model, exported from Blender; becomes `.tmb` |
| `*.png` | textures; become `.ttx` |
| `*.wav` | sounds; become `.tsb` |
| `<plane>.tmd` | everything that lives: physics, systems, graphics, sounds |
| `controls.tmd` | click spots for mouse and VR |
| `<plane>_cold`, `_start`, `_takeoff`, `_clean`, `_landing.tmd` | start states: cold and dark, ready to start, on the runway, cruise, approach |
| `<plane>_gear.tmd`, `<plane>_flaps.tmd` | gear and flap positions, tagged `up`, `down`, `takeoff`, ... |
| `<plane>.tmc` | name, ICAO code, description, masses, speeds, contact spheres |
| `copilot.tmc` | speeds and flap settings for the simulator's own copilot |
| `model.tmc` | converter settings: texture sizes, list of liveries |
| `option.tmc` | name of a livery; one in the main folder, one in each livery folder |
| `preview_<plane>.tif` | menu picture |

A start state repeats an object with its class and name and only the values that differ. Set **both** a lever's `input_...` value and the position of the servo that follows it, or parts travel at the start. Also set back whatever must be healthy in a new flight (failures, breakers, counters).

For the fuel and payload menu, write the mass limits and mean chord into `<plane>.tmc` and add an `aircraft_masses` object plus `persons` and `cargo` objects, as the stock `b58` does.

### Syntax
Everything is `<[type][name][value]>`, nested. Objects sit at 12 spaces and their properties at 16; simple scripts can rely on that in generated files (expand tabs first in stock files).

```
<[file][][]
    <[modelmanager][][]
        <[pointer_list_tmuniverse][DynamicObjects][]
            <[input_switch][TaxiLightSwitch][]
                <[string8][Message][Controls.Lighting.Taxi]>
                <[float64][Value][0.0]>
            >
        >
        <[pointer_list_tmgraphics][GraphicObjects][]
        >
        <[pointer_list_tmsound][SoundObjects][]
        >
    >
>
```
`controls.tmd` has one list, `<[pointer_list_tmcontrol][ControlObjects][]`. Lists are written `[ a b c ]`, maps `[ (0.0 0.0) (1.0 5.0) ]`. Write plain decimals, not `1e-06`.

### Units and axes
- Metres, kilograms, seconds, radians, pascals, m/s, newtons.
- **X forward, Y left, Z up.** Seen from the pilot's seat, right on the panel is -Y.
- Headings are mathematical angles: 0 is east, counter-clockwise is positive. Compass heading = 90 - degrees.
- Pitch input is positive for nose down (as in the SDK sample).

## 4. Build, convert, reload
**Only `.tmd` files changed**: copy them to `Documents\Aerofly FS 4\aircraft\<plane>\` and press SHIFT-R in the simulator. No conversion. Keep the source folder in step, because the next Convert overwrites the installed files.

**Model, textures, sounds, liveries or `.tmc` changed**: export, then run the converter.

### Start the converter
```powershell
powershell -ExecutionPolicy Bypass -File tools/open_converter.ps1 "<SDK>\aircraft\<plane>"
```
The script passes the two arguments that the converter needs, `"dir='<converter folder>'"` and `"model='<source folder of the plane>'"`. Without them it opens but hangs at "starting" after Convert. Then someone has to click **Convert**: the user, or you through computer control. Afterwards read the converter log.

- "Target ... .tmd is newer than source" stops the conversion early and leaves the old model in place. Compare the two files; if they are the same, `touch` the source and convert again *(cure untested)*.
- Textures are shrunk to 2048 unless `model.tmc` lists them under `convert_texture_settings` with `MaxTextureSize` 4096. List `_color` and `_normal` names (the converter turns `_bump` into `_normal`).
- Livery textures should be square with power-of-two sides. A 512 x 256 one crashed the converter.
- Normal in the converter log of a plane that works: "narrow hull" errors, and warnings that `MassMap` and `Stations` of a `fuel_tank` are not known.
- An `_illumination` texture was taken only for materials that also had an `_ambient` texture.

### When the plane does not load
A red **STOP sign** means that a `.tmd` has an error. Search `tm.log` for the plane's name, `not found`, `not a member` and `syntax error`; it names the object and property. After fixing it, press SHIFT-R. **The simulation can stay paused** after a load error: switches work but nothing moves. Press P.

## 5. How the system wiring works
`<plane>.tmd` is a network of small objects. Each reads the outputs of others by name and is calculated in every physics step. There is no scripting; logic is built from gates, selectors, integrators and servos.

```
key, joystick or click --message--> input_... --> logic, electrics, servos --> physics
                                                       |
                                                    output (published)
                                                       |-- by ...ID --> graphics_input --> rotation --> part
                                                       |-- by ...ID --> soundinput --> mapping --> loop
                                                       '-- by ...ID --> control_input --> moving click spot
```

### Rules of referencing
1. Inside one list, refer directly: `<[string8][Input][MainBus.Output]>`. A constant may stand in place of a reference: `[1.0]`.
2. From graphics, sounds and `controls.tmd` to a physics object, use a property ending in **`ID`** with type `uint32`: `<[uint32][InputID][GearLeverSignal.Output]>`. Without the ID the plane shows the STOP sign.
3. What is read by ID must be published: an object of class `output`, an `input_...`, `event_...` or `needle` object, or a source that an `output_free` publishes (then read the source, not the `output_free`).
4. **Never end the name of a published object in "Output".** Readers by ID silently get 0, without any log entry. Use "...Signal".
5. An `output` object cannot be read by other physics objects or by a `sender`. Point them at its source.
6. `input_button` has no readable `.Output`. Add an `input_active` with the same message and read that.

### Building blocks
| Purpose | Classes |
|---|---|
| Two-position switch, toggle, several positions | `input_switch`, `input_binary`, `input_discrete` |
| Momentary | `input_button` (sounds), `input_active` (1 while held), `input_event` (fires events), `input_discrete_momentary` |
| Lever, axis, knob, radio frequency | `input_lever`, `input_default`, `input_control`, `input_knob`, `input_pair` |
| Logic | `logic_and`, `logic_or`, `logic_invert`, `logic_xor`, `logic_greater`, `logic_equal`, `logic_set`, `logic_confirm_delay` |
| Arithmetic | `product`, `sum`, `maximum`, `mixlinear`, `linear`, `clamp`, `linear_interpolation`, `multiplexer`, `constant` |
| Time and movement | `servolinear`, `servoclassic`, `first_order_low_pass`, `needle`, `integral_clamped`, `state_frozen` |
| Events | `event_edge_rising`, `event_edge_falling`, `event_linear`, `event_demultiplexer`, `event_pulse`, `event_repeat`, `event_sound` |
| Electrics | `electrical_bus`, `electrical_battery`, `electrical_generator`, `electrical_switch`, `electrical_switch_diode`, `electrical_load`, `electrical_starter` |
| Fuel | `fuel_tank`, `fuel_valve`, `fuel_rail`, `fuel_pump`, `fuel_engine` |
| Air data and navigation | `pitot_tube`, `airspeed_indicator`, `altimeter`, `vertical_speed_indicator`, `attitude_indicator`, `heading_indicator`, `nav_receiver`, `adf_receiver`, `dme_transceiver`, `transponder`, `radar_altimeter` |
| To other programs | `sender` with a `Message` |

- `logic_and`, `logic_or`, `product`, `sum` and `maximum` take one list `Inputs`. `logic_xor`, `logic_greater` and `logic_equal` take `Input0` and `Input1`. A wrong name gives the STOP sign.
- Gates are the way to add conditions: "lamp lit" = switch AND breaker AND no failure, with an `electrical_load` between bus and lamp, so that it goes out when the voltage drops.
- `integral_clamped` with input 1.0 counts seconds. Use it for timers, wear and damage.
- `multiplexer` chooses an input with `InputSelect`; `event_demultiplexer` sends an event one of several ways.
- For one click that acts on many things, use an `input_event` whose `Events` list calls `X.Reset` or `X.Set`. No stock control carries two messages of the same kind.
- To make one switch force others off, fire `<switch>.Reset` on an `event_edge_rising`. Do not invert the switch's state in the logic: VR sets a switch directly to up or down, so the picture and the state drift apart.
- `input_active` with `event_edge_rising` lost about half of quick mouse clicks. An `input_event` on the message took every one.
- No random-number class was found. The fraction of a running clock mixed with the pitot pressure does the job.
- **Failures**: give each one an `input_binary` and its inverse (`...Absent`), and feed the inverse into the gates of the system it breaks. `state_frozen` gives blocked instruments, an extra `fuel_engine` with a constant flow gives a leak.

### Example: a light from switch to lamp
```
DynamicObjects:
<[input_switch][TaxiLightSwitch][]
    <[string8][Message][Controls.Lighting.Taxi]>
    <[float64][Value][0.0]>
>
<[electrical_load][TaxiLight][]
    <[string8][InputEnable][TaxiLightSwitch.Output]>
    <[string8][InputVoltage][MainBus.Output]>
    <[string8][AddLoad][MainBus.AddLoad]>
    <[float64][MinimumVoltage][15.0]>
    <[float64][RatedCurrent][8.9]>
>
<[output_free][TaxiLightPublished][]
    <[string8][Input][TaxiLight.Output]>
>
GraphicObjects:
<[graphics_input][TaxiLightLevel][]
    <[uint32][InputID][TaxiLight.Output]>
>
```
`TaxiLightLevel.Output` then goes into the `InputModulation` of a `graphics_pointlight` (the visible lamp) and a `graphics_conelight` (the light it throws).

### Which stock plane to learn from
| Subject | Aircraft |
|---|---|
| Simple piston plane, moving map, own Blender file | `dr400` (SDK) |
| Piston engines, electrics | `c172`, `b58`, `p38` |
| Retractable gear | `b58`, `p38`, `bf109e` |
| Turboprop, advanced autopilot, flight management | `c90gtx`, `kodiak100`, `q400` |
| Jets | `lj45`, `mb339`, `b737`, `a380`, `concorde` |
| Fighters, `display_text` | `f15e`, `f18` |
| Gliders | `asg29`, `antares`, `ask21` |

Some stock folders hold only small readable `.tmd` files, and the helicopters' files show no rotor classes, so there is little to learn from those. Stock `.tmb` models are binary; no way to get an editable mesh back was found.

## 6. Flight model
- **Bodies**: `rigidbody` objects for fuselage, wings with engines, gear parts and propellers, joined by `multibody_joint`. `collisionhull` gives them contact shapes from named meshes.
- **Air**: `airfoil` holds the coefficients, `aerowing` the wing stations and flaps, `aerofuselage` the bodies, `airbrake` the drag of an extended gear.
- **Gear**: a hinged leg moved by a `hydraulic_cylinder`, then a sprung wheel carrier with an `oleo_pneumatic_damper`, then a `wheel`. Doors and legs follow one sequence servo through `linear_interpolation` maps.
- **Propeller**: `jointtorque` as the shaft, `governor`, `propeller`.
- Aerofly publishes no formulas. Write a small calculator (strip theory for wings, blade elements for propellers) on the numbers in your `.tmd`, check it on a stock plane, then correct it with recorded flights. The propeller part matched the recorded take-off thrust within about 5 %.

### Pitfalls
- **Unlocked joints that are too stiff** (`Kd` divided by the inertia they move) most likely made the physics return NaN, which Aerofly reports as a crash. The highest rates in working planes were about 886/s for turning and 480/s for sliding joints.
- **One engine per shaft.** Two `engine2` objects on one shaft stopped the real one and threw the parked plane backwards.
- `engine2` behaves like a choked throttle: at part throttle it gives constant power, not torque. It has no turbocharger; an oversized engine whose throttle is limited by a map over altitude gives one.
- Its idle speed depends only on `ThrottleIdle`.
- **Fuel moves in the tank**: hard braking or a hard turn starved the engines. A constant `InputFuelPressure` of `127000.0` cured it. Fuel starvation then has to act through `InputMixture`: a `product` of mixture lever, "engine not failed" and "line has fuel".
- A failed fuel pump alone does not stop `engine2`.
- **Starter too weak**: stock planes start with engines running, so this shows only after a shutdown. Torque behaves like voltage x current / rated speed. Test a restart early, on the ground and in the air.
- An engine cut in flight goes on windmilling at governed speed; the RPM gauge shows nothing. Fuel flow and EGT do.
- A feathered propeller stops only when the mixture is cut as well. Calculate the feather angle at which the wind has no turning effect.
- An `oleo_pneumatic_damper` with attachment points close together can fold through its dead centre in a hard landing and stay there.
- The flight assistance setting **"Trim" hides trim faults**. Switch it off when testing trim.

## 7. 3D model and textures
### Blender to Aerofly
- The exporter reads a material's custom property **`Shader`**: `standard exterior`, `glass exterior`, `standard interior`, `glass interior`, `glass interior instrument`.
- It reads image textures plugged into the Principled BSDF. File names decide the channel by suffix:

| Texture | Principled input | Meaning |
|---|---|---|
| `_color` | Base Color | colour |
| `_bump` | Normal, through a Bump node | relief; exported as `_normal` |
| `_specular` | Specular IOR Level | strength of highlights |
| `_reflection` | Metallic | mirroring |
| `_light` | Emission Color | self-lit |
| `_ambient` | found by name beside `_color` | baked contact shadows |
| `_illumination` | not connected; same base name | which areas the panel lights light up |
| `_specular_alpha` | not connected; same base name | gloss |
| `_color_alpha` | not connected; same base name | transparency |

- The **object name** in Blender is the name used in `GeometryList`. Everything that moves, lights up or disappears by itself must be an object of its own. Give each object one material.
- To repeat a small relief tile, put a Mapping node before the image; the exporter writes `uvscaling` = 1 / Scale.
- Run Blender without a window: `blender -b file.blend --python script.py -- arguments`.

### Pitfalls
- **Collapsed UVs**: triangles whose texture coordinates fall on one point or line show as black speckles in Aerofly, though Blender renders them well. Give plain-coloured faces a small real UV area.
- **Faces seen from behind are not drawn** and look like holes. Check with rays from every seat. Automatic normal recalculation can turn open caps inside out.
- Two faces sharing a texture area share its baked shadows: black triangles.
- Baked shadows stay where they were when parts move. Bake again.
- Bake at 128 samples or more and smooth the result; noise in the ambient sheet makes surfaces look rough.
- A bake that runs out of memory can still write a completely black file. Check for that. At 4096 pixels a bake needs 2 to 3 GB; run two at most on 16 GB.
- Render previews on the processor while Aerofly is running; several at once on the graphics card crashed Blender.
- Glass shaders hide the texture colour. Paint coloured lamp covers with a standard material.
- A nearly black surface needs one constant colour. A drift of one or two steps out of 255 shows as coloured blotches.
- Without a `_specular_alpha` map, the panel mirrored like gloss paint. A specular of 0 there and a low gloss (24 of 255) made it matt.
- A flat, one-sided propeller disc showed solid black from the front on a Mac. Use a closed lens with some depth.
- "A bit worn" means slight scuffs. First attempts were judged far too worn, too shiny and too rough.

### Liveries and the menu picture
A livery is a subfolder with its own `option.tmc` (`Type` `repaint`) and textures of the same names, for changed sheets only. It is converted only if the folder is listed under `Repaints` in `model.tmc`. If `preview_<plane>.tif` (RGBA) exists, it becomes the menu picture; otherwise the converter renders a flat one. Render it with a hard sun, a sky to reflect and visible glass. The wheels of stock planes stand at about 54 % of its height.

## 8. Cockpit
- **Moving part**: `graphics_input` (reads the physics by ID) -> `graphics_linear_interpolation` or a scaling -> `graphics_rotation` or `graphics_translation` -> `InputTransform` of the `rigidbodygraphics`.
- **Order of chained movements**: the object named in `InputTransform` acts first, then the object that names it. For a part that turns and is then carried away, the rotation is the `InputTransform` of the translation.
- `InputHide` on a `rigidbodygraphics` hides a part (1 = hidden).
- `linkagegraphics` and `torsionlinkgraphics` draw struts and links between two moving bodies.
- **Digits**: `texture_animation_numeric_display` or `display_text`, drawn into a texture. With number drums in a colour texture, a light colour of about 4 reads well; 400 to 1000 burned to white.
- **Instrument light**: `InputIllumination0` with the `_illumination` texture. Lamp colour can be mixed in the `.tmd` (`graphics_color` on a white light texture), so it can be tuned with SHIFT-R.
- **Cabin light at night**: `graphics_conelight` with `Interior` true. Constant self-lit cabin sheets look flat. Narrow cones were lit for one eye only in VR; a cone without an edge was not.
- A `graphics_pointlight` inside opaque skin is invisible. Put it inside a lens object.

### Click spots (`controls.tmd`)
`control_cylinder`, `control_box` and `control_sphere` with a `Type`: `button`, `switch toggle`, `switch`, `knob`, `lever`, `lever toggle`, `wheel`, `stick`. A `control_message` says what is sent: `OnPush`, `OnStep` or `OnRotate`, with `Message`, `Qualifiers` (`event`, `toggle`, `step`, `value`) and `Value`.

- Spots on moving parts need their own chain: `control_input` -> `control_rotation` or `control_translation` -> `InputTransform`.
- A click on something without a spot goes to the **nearest** spot. Put a spot with an unused message on lamps and other dead places.
- Hide a spot by moving it 1000 m away with a `control_translation`.
- `knob` turns with the mouse wheel. In VR, make spots generous and keep them away from places that hands pass by accident.
- Your own message names work (`Controls.MyThing`). Known names also react to the user's key bindings; "Hook" sends `Controls.HookRelease` and is free on most planes.

### Autopilot (`autopilot_advanced`) without a flight management system
- `InputNavigationSourceIsFMC` must be `0.0`, or NAV arms and never follows a VOR.
- `EventTrim` is a plain string (`PitchTrim.Step`); in list brackets the plane does not load.
- `StepBankAngle` works only in the basic lateral mode and its step is in radians.
- Set `PowerOnSelectedAltitude` very high (20000), or the start altitude is captured on engagement.
- It starts a flight director in go-around mode. Fire `SynchronizePitch` and `SelectBasicVerticalMode` when it comes on.

## 9. A tablet in the cabin
A tablet can be modelled as a normal part, **animated**, and used as a touch screen. It suits planes with an analog panel very well: it adds a map without a GPS in the panel. What worked:

- **Movement**: an `input_binary` (out or stowed) drives a `servolinear` from 0 to 1. Its published value feeds three `graphics_linear_interpolation` maps, one each for x, y and z, plus rotations. Lead the path around the pilot, not through them. A second position works the same way, such as a mount on the yoke, where it moves with the wheel. While the autopilot flies, draw that yoke at rest, so that keys can be hit in VR (if the yoke moves while the tablet is on it, it is hard to touch tablet buttons in VR).
- **Screens**: every page is a flat object in front of the tablet, shown or hidden with `InputHide`. An `input_discrete` holds the page number and a `logic_equal` per page decides which is visible.
- **Keys**: `control_box` spots that ride along with the tablet and are moved 1000 m away while their page is hidden. Behind them lies one spot with an unused message, or taps go through to the switches behind the tablet.
- **Night**: dim the screen with the day / night switch.

Useful content: checklists by phase of flight; the moving map with zoom keys; departure and arrival runways with their ILS frequency and course; switches for failures with an info card for each; random failures and damage from rough flying; repair. Also possible with the same means: weight and balance, performance tables, engine data, notes.

### Moving map
Aerofly draws it itself. The stock `dr400` has the basic example.

```
display objects -> graphics_animation_render_list / _render_switch -> graphics_animation_display -> texture_animation (TextureName = <sheet>_color)
```
- `texture_animation_map_display` draws the ground, `display_navigation_overlay` the route, airports, VORs, NDBs and the plane.
- The overlay needs **`InputPosition`**: `satellite_navigation_system.OutputPosition` -> `output_vec3` -> `graphics_input_vec3` (by ID). Without it, everything piles up on one spot and zooming does nothing.
- The two layers have separate zooms, a factor of 2 per step and of opposite sign. On a square 1024 target: ground = level + 5, overlay = 2.5 - level. Other sizes need other offsets. Test: zoomed in at the start of a runway, the airport's symbol must lie at the middle of the runway.
- An empty render list draws nothing; switch to it while the map is hidden.

### Route, ILS and text
- `flight_management_system` reads the route set in the simulator's menu: airports, runways and one automatically tuned ILS (frequency in Hz). It needs `FlightPhase` in the start states; without it the frequency stays 0.
- Phases 0 and 1 give the departure ILS, 3 to 6 and 8 that of the approach. For both at once use two objects started in phases 1 and 5, given no position and no speed.
- The arrival ILS appears only if the route has an ILS approach, not a bare runway. `OutputAutotuningILSCourse` is in radians, counter-clockwise from east.
- Text: `constant_text`, `float_to_text`, `int_to_text`, `multiplexer_text` -> `output_text` -> `graphics_input_text` -> `display_text` in the render list. `FontID` 1 is a normal font without a degree sign, 2 and 3 are seven-segment.

### GPS units
The program contains unused display classes that look like a GNS 530 / 430 (`display_gps_large`, `display_gps_small`, `LargeGPS.*` messages). No readable stock plane wires them *(untested)*. Glass cockpits of stock planes use their own `display_...` and `graphics_display_g1000_...` classes; copy the wiring from such a plane.

## 10. Sounds
Chain: `soundinput` (by ID) -> `soundmapping` (volume, pitch) -> `soundmultiply` -> `soundloop`, or `sound_multi` for clicks triggered by an `event_sound`. `External` or `Internal` set to `false` limits a sound to inside or outside.

You can compute your own loops with Python: engine from firing pulses, propeller from blade passes, wind and tyres from filtered noise. Build them on whole cycles, so that they loop without a click, and mix a listening sample for the user before converting.

## 11. Checks
`tools/` holds the checks that work for any plane. They need the file layout of section 3 and Python 3; the model check needs Blender.

```
python tools/check.py "<SDK>/aircraft/<plane>"
blender -b <plane>.blend --python tools/check_model.py -- 1.0,0.4,1.0
```
Run `check.py` before every conversion or reload. It takes seconds. **FAIL** most likely stops the plane from loading or leaves something dead. **HINT** means that no stock aircraft does the same: look first at unknown classes and properties, because a misspelt one stops the whole plane from loading; unusual outputs often work. It cannot find wrong values, signs or logic. The numbers after `--` of the model check are the eyes of pilot and passengers (x,y,z in metres); it takes under a minute per seat.

| Check | Tests |
|---|---|
| `check.py` | names, links and brackets; what is read by ID is published; classes, properties and outputs against all stock aircraft; start states, sound files and mesh names; damping of joints |
| `check_model.py` | collapsed texture coordinates; faces seen from behind |
| Pose (write it for your plane) | apply one known flight condition to the cockpit in Blender and render it: checks pivots, axes, signs, scales, and that click spots lie on their parts |
| Logic (write it) | step through switches, breakers and failures in Python |
| Performance (write it) | stall, climb, speeds and single-engine control against the handbook |

## 12. Testing in the simulator
**Loop**: edit the scripts, build the `.tmd`, run the checks, copy it to the installed folder, SHIFT-R, look or measure.

- Views: **1** cockpit seats, **2** cabin, **3** outside, **4** ground. Press again to cycle; the fourth and fifth outside views can be turned with the mouse.
- Drag with the left button on a part without a click spot to look around. SHIFT-R restores the standard view.
- One scroll call turns a knob by **one notch**, whatever amount is given. Send many. Dragging a `knob` by computer control did nothing; dragging a `wheel` type worked.
- P pauses. If nothing moves, check that `Simulation.Time` advances before you blame the wiring.
- SHIFT-R in flight puts the plane on a nearby runway with engines idling.
- Location, approach marker of a runway, Short final, Fly now: the plane flies itself into the runway. Good for testing hard landings.
- For repeatable ground tests, make a scratch copy of the `.tmd` in which a timer (`integral_clamped`) drives throttle and brakes through maps. Restore the real file afterwards.
- "Skip ahead" along a route left the engines without fuel until SHIFT-R *(cause unknown)*. Do not judge the fuel system after it.
- Do not minimise Aerofly by computer control; its menu hung once after that.
- Take screenshots by day and by night, and from the pilot's seat as well as close up.

## 13. Live data
Aerofly passes its messages to DLLs in `Documents\Aerofly FS 4\external_dll`. **It has no readable data interface of its own**: `tools/live.py` needs the user's bridge (for example, `FinalCallATC_AF4_bridge.dll` from FinalCallATC project), which publishes the messages as JSON text in shared memory. Do not change that DLL. Without it, judge by instruments and screenshots, or ask the user.

```
python tools/live.py show 20 IndicatedAirspeed VerticalSpeed
python tools/live.py record flight1.jsonl.gz 600
python tools/live.py read flight1.jsonl.gz EngineRotationSpeed
```
Start long recordings in the background and fly meanwhile.
- Useful names: `Aircraft.IndicatedAirspeed`, `.GroundSpeed`, `.VerticalSpeed`, `.Altitude`, `.Height`, `.Pitch`, `.Bank`, `.AngleOfAttack`, `.EngineRotationSpeed1`, `.Throttle`, `.Flaps`, `.Gear`, `Autopilot.ActiveLateralMode`, `Navigation.NAV1Frequency`, `Simulation.Time`. Units are SI and radians.
- Many of these exist only because the plane sends them. Add `sender` and `sender_body` objects as in the stock planes.
- The shared memory is empty until a flight is loaded. A read can catch the bridge in the middle of writing and get only the beginning; `live.py` checks for that and reads again. Do the same in your own scripts.
- The bridge names only messages on its own list; others arrive under `unknown`, and a name can occur more than once.
- **To see any inner value**, point the `Input` of an existing `sender` in the installed `.tmd` at it, press SHIFT-R and read it. Put it back afterwards.
- Fit drag and engine power from recorded flights.
