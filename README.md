# Roly-Poly Feather Cat Toy

A self-righting (weeble) cat toy with a replaceable feather on top. Bat it, it wobbles and pops back upright. Designed to print on a **Creality K1 SE** in **PLA**.

## How it works
The bottom is a true **R40 hemisphere**. Loose **steel BBs** sit in the base, dropping the center of gravity well below the sphere center, so the toy always rights itself. The BBs also rattle — extra prey appeal. The feather lives in a friction-fit socket on top and can be swapped when a cat destroys it.

Body Ø 80 mm · height ~72 mm · 3 mm walls · two parts (Base + Cap, press-fit lap joint).

## Files
- `RolyPolyCatToy_Fusion360.py` — **parametric Fusion 360 script** (the editable CAD master). Run it in Fusion to build the model; tweak any dimension under *Modify → Change Parameters*.
- `roly_base.stl` — print this, then fill with BBs.
- `roly_cap.stl` — top dome with feather socket.
- `roly_assembled.stl` — both seated together (visual reference only).
- `preview_exploded.png`, `preview_section.png` — visual references.
- `build_toy.py` — the script that generated the STLs (mesh/boolean version).
- 2D sketch (Figma): https://www.figma.com/design/bz6LfXKS9YyFg4rBh5zY9I

## Running the Fusion 360 script
1. Open Fusion 360, create a new empty design, set units to mm.
2. Press **Shift+S** (Scripts and Add-Ins) → *Scripts* tab → green **+** → point it at `RolyPolyCatToy_Fusion360.py`.
3. Select it and click **Run**. Two bodies appear: `Base` and `Cap`.
4. Edit parameters (`bodyDia`, `wallThk`, `socketDia`, etc.) any time; the model rebuilds.
5. Export each body: right-click → *Save As Mesh* → STL.

## Print settings (Creality K1 SE, PLA)
- **Orientation:** print **both halves opening-side down** (rounded dome up). The dome self-supports and the feather socket prints as a clean vertical hole. **No supports needed.**
- Layer height 0.2 mm · walls/perimeters ≥ 4 (≈ solid 3 mm wall) · infill 15–20% · brim helps the rounded parts stick.
- Nozzle ~210–220 °C, bed ~55–60 °C (tune to your filament).

## Assembly & weighting
1. Print Base and Cap.
2. Drop **steel BBs** (4.5 mm airsoft BBs work well) into the Base. Filling the bottom ~15–20 mm (~70–140 g) is plenty — see physics below. A dab of glue over the top layer of BBs stops the rattle if you'd rather have it silent.
3. Press the Cap on (the skirt laps over the Base rim; 0.2 mm press fit). Add a drop of glue here if a determined cat pries at it.
4. Push a feather into the top socket. Swap when chewed.

## Verified physics (self-righting)
Solid-wall plastic mass ≈ **61 g** (shell CG at z ≈ 35 mm). Adding BBs:

| Fill height | Steel added | System CG | Margin below sphere center (40 mm) |
|---|---|---|---|
| 15 mm | ~73 g | 22.5 mm | 17.5 mm ✅ |
| 20 mm | ~140 g | 20.9 mm | 19.1 mm ✅ |
| 25 mm | ~220 g | 21.4 mm | 18.6 mm ✅ |

The CG stays well below the sphere center across the whole practical fill range, so self-righting is robust. More BBs = snappier righting; less = lighter toy. Even a modest fill works.

## Safety notes
Smooth surfaces, no sharp edges. Weights are fully sealed inside once capped/glued — keep the cap secure so a chewing cat can't reach the BBs. The feather is the only intended removable part; supervise heavy chewers.
