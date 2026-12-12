# Enclosures

Parametric snap-together enclosures for the lab's dev boards, with a low-poly raven inlay.
Board outlines, mounting holes, connectors and LEDs come from the manufacturers' production files
(Gerber, drill, pick-and-place), not from calipers.

![Panel close-up](../docs/img/panel_closeup.png)

## What to print

Each board folder in [`models/`](models/) has one STL per part and a ready plate for the
Bambu Lab A1 (`*_plate_A1.3mf`, every part already in print orientation, no supports). The
FRDM-IMX8MPLUS enclosure is too big for one plate, so it has one per print:
`*_plate_A1_1_base`, `_2_frame`, `_3_panel` (panel + button pins) and `_4_raven`.

| Part | File | Print orientation |
|---|---|---|
| 1. Base | `*_1_base.stl` | bottom on the bed |
| 2. Frame (lid) | `*_2_frame.stl` | upside down |
| 3. Panel | `*_3_panel.stl` | face on the bed (same texture as the frame) |
| 4. Raven inlay *(optional)* | `*_4_raven.stl` | face up, any colour |
| 5. Button caps (Nordic DKs), button pins (FRDM-IMX8MPLUS) | `*_5_caps.stl` | cap / pin tip on the bed |
| 6. Transport lid *(optional)* | `*_6_lid.stl` | top on the bed |

Mixed plates in [`plates/`](plates/):

| Plate | Contents |
|---|---|
| `ravens_A1.3mf` | all six ravens, each named after the enclosure it fits |
| `nrf5340_caps_A1.3mf` | the four long snap caps for the nRF5340 gateway |
| `stm_petg_reprint_A1.3mf` | NUCLEO base + frame + panel, F3 panel, gateway caps (one PETG night) |
| `lids_A1.3mf` | transport lids: nRF52840 DK, nRF5340 gateway, F3 Discovery, Nucleo |
| `lids_nrf54_ppk2_A1.3mf` | transport lids: nRF54L15 DK, PPK II |
| `lids_all_A1.3mf` | all six transport lids on one plate (~140 cm³, 4 mm from the bed edges: no brim) |
| `lid_fit_test_A1.3mf` | nRF52840 DK lid rim without the top, to check the grip before printing the lids |
| `nrf54_ppk2_A1.3mf` | nRF54L15 DK + PPK II enclosures complete (base, frame, panel, caps) |
| `ravens_nrf54_ppk2_A1.3mf` | the nRF54L15 and PPK II ravens |
| `ravens_new_A1.3mf` | ravens for the nRF54L15 DK, PPK II and FRDM-IMX8MPLUS (one colour, e.g. gold) |

**Each enclosure has its own raven size.** Ravens from one enclosure won't fit another.

| Enclosure | Raven width |
|---|---|
| nRF52840 DK, nRF5340 DK gateway | 28 mm (same file fits both) |
| nRF54L15 DK | 25 mm |
| STM32F3DISCOVERY | 32 mm |
| NUCLEO-F446RE, Power Profiler Kit II | 26 mm (same size, separate files) |
| FRDM-IMX8MPLUS | 28 mm, no hex ring (own file) |

An empty pocket also looks good: it leaves an embossed raven silhouette, so the inlay is optional.

## Material

| | Base, frame, panel | Raven | Button caps |
|---|---|---|---|
| PLA | ✅ easiest | ✅ | ✅ |
| PETG | ✅ snaps are more forgiving | ✅ | ✅ recommended |
| PETG-CF | ✅ **hardened steel nozzle only**, stiffer snaps | ✅ | ❌ the snap halves crack |

The A1 ships with a 0.4 mm stainless steel nozzle. Bambu Lab advises against printing carbon- or
glass-filled filaments with it, because it wears out quickly.

## Print settings (Bambu Lab A1, Textured PEI)

- **Fast and good enough:** `0.20mm Standard @BBL A1`, default walls.
- **Best surface (overnight):** import [`presets/Raven enclosure PETG 0.12 @BBL A1.json`](presets/)
  (*File → Import → Import Configs…*). It is `0.12mm High Quality @BBL A1` with
  4 walls, the Arachne wall generator, an aligned seam and ironing off. Printer and filament profiles
  stay your own system presets.
- **Ravens:** 0.08–0.12 mm layers, Arachne (thin beak), seam *Back* (keeps it off the beak),
  100 % infill (rectilinear).
- Wash the plate with warm water and dish soap before panels; IPA alone isn't enough on Textured PEI.
- Leave *auto brim* on: Bambu adds a brim to the tall caps so they don't tip over.
- Don't change *elephant foot compensation*; the clearances below already account for it.

## Assembly

1. **Board → base.** Lay the PCB on the posts; Nordic and Nucleo boards get screws in the mounting
   holes (six on the nRF54L15 DK; 2.5 mm pilot holes for M3 self-tapping or M2.5 screws). The PPK II
   takes four M2.5 self-tapping screws (2.1 mm pilot holes). The F3 Discovery has no
   mounting holes and simply rests on support posts.
2. **Panel → frame.** Push the panel into the frame **from below** until the wedges click on all
   sides.
3. **Button caps (Nordic).** Push each cap through its hole from the top until the barb clicks under
   the panel. Only the top ~10 mm of the shaft is split; on the gateway the split is a closed
   window under the cap head and the long lower shaft is solid, so it doesn't snap off.
   To remove a cap, squeeze the two halves from under the panel.

   ![Gateway cap](../docs/img/gateway_cap_section.png)
   **Pins (FRDM-IMX8MPLUS).** Before step 2, drop the three pins into their holes **from below**;
   the cone collar stops them from coming out of the top, the switch stops them from falling.
4. **Frame → base.** Press the lid onto the base; the detents on all four walls hold it.
   A thumbnail notch helps to open it again.
5. **Raven (optional).** Dry-fit first, then glue (below).

### Gluing the raven with cyanoacrylate gel

- Dry-fit: the alignment base should drop into the pocket without force (0.35 mm clearance per side).
- Put **3–5 small dots** of gel in the middle of the pocket, not along the edges. A bead at the edge
  squeezes out and leaves a white haze (CA "blooming") on dark PETG/PLA.
- Press for 20–30 s and wipe any squeeze-out with a dry toothpick right away, before it skins.
- Leave the lid open to air for an hour; trapped CA fumes cause the white haze.
- On PETG, lightly scuff the raven's alignment base with fine sandpaper for a stronger bond.
- Skip the activator spray: it fogs the surface.
- Haze already there: warm water and a soft toothbrush first; what stays goes away under a drop of
  plastic trim restorer (car care), rubbed in and wiped dry. No acetone, it eats PLA.
- Glues that never bloom: 5-minute epoxy (a dot at a time) or thin double-sided tape cut to the raven.

## Transport lid

A cap that pushes onto the top of the frame and protects the raven and the button caps in a bag.
It fits the frames you have already printed (their outer size has not changed), so nothing has to be reprinted.

![Transport lid](../docs/img/transport_lid.png)

- **Grip:** the skirt clears the frame wall by 0.3 mm per side; small vertical crush ribs
  (8–10 per lid) reach 0.2 mm into the wall and hold it.
- **Stop:** the lid rests on the bezel, so the ceiling never touches the raven or the caps
  (1 mm headroom). The caps aren't pressed during transport.
- **Ports:** the skirt ends 0.6 mm above the highest connector cut-out (5–8 mm deep), so it never
  catches on a connector.
- **Top:** a smooth raven without the branch and the legs, drawn as a 1.3 mm line 0.5 mm deep
  (over the real raven, eye as a dot), and the board name. `P['lid_raven']` picks another style:
  `plain` (the same raven sunk as a whole, like the letters), `outline`, `fill`, `fill_simple`
  (the panel raven).
- **Print** top down, no supports, PETG preferred (the ribs give a little instead of cracking).
- **Fit test first:** `plates/lid_fit_test_A1.3mf` is the nRF52840 DK lid without its top. It should
  need a firm push and hold the enclosure when lifted. Too loose or too tight → change `lid_interf`
  in `P` (±0.1 mm) and rebuild.

## FRDM-IMX8MPLUS (Yocto board)

![FRDM-IMX8MPLUS enclosure](models/imx8mp_frdm/FRDM-IMX8MPLUS_preview.png)

Built from NXP's design files (95022 B1): STEP model for the connector faces and part heights,
IPC-356 netlist and drill file for positions and holes, BOM for parts without a 3D model.
`verify.py` checks the enclosure against envelopes of 50 parts (connectors, heatsink, headers,
electrolytics, M.2 SSD, the Key-E card underneath), not just the PCB slab.

- **Mounting:** per NXP's assembly drawing the board ships on four 11 mm M3 brass pillars. They
  stand in shallow pockets on printed bosses; **4× M3×6 screws** from underneath go up into the
  pillars (heads sit in counterbores). A board without pillars needs `screws` + `below` instead of
  `standoffs` in `boards.py`.
- **I/O wall (front, S):** USB-C (USB 3.0), USB-C debug UART, audio, HDMI, USB-A 3.0, 2× RJ45.
  The USB-A and both RJ45 share one opening, so no thin strips. **Back (N):** USB-C PD power
  (12–20 V, charger ≥ 45 W). **Right (E):** microSD with a fingertip recess for push-push.
- **Panel:** grille over the heatsink with holes for a **40 mm 5 V fan** (32 mm spacing, M3 screws;
  plug it into J29, 2-pin 2.0 mm), slots over the M.2 2280 SSD, windows for the GPIO + CAN headers,
  the boot DIP switch and the power slider, a hole for the RGB LED, and pins for ON/OFF, RESET and
  USER (5.4 mm apart, too close for caps).
- **Air:** in through slots in the right and back walls and the I/O openings, out through the panel;
  floor slots under the M.2 Key-E card. Flat cables from the vertical MIPI CSI/DSI connectors leave
  through three slots in the left wall.
- **Transport lid:** the skirt has a notch over the RJ45s (they reach almost to the panel).
- **Print:** four plates. The base is 126 × 136 × 23 mm and the panel 120 × 130 mm: let the plate
  cool before taking the panel off, so it stays flat. The pins are thin and tall: print them with
  the caps or next to the panel, brim on.

## Feet

Four hexagonal recesses under every base, 9.1 mm across flats and 0.8 mm deep: stick-on
**Ø8 mm** pads, 2–3 mm thick. Felt slides (protects furniture); silicone / rubber bumpers keep the
enclosure in place when cables are plugged in.

## Clearances

| Joint | Clearance |
|---|---|
| PCB ↔ wall | 0.5 mm per side |
| Base ↔ frame rabbet | 0.15 mm, detents on every wall |
| Panel ↔ frame | 0.25 mm |
| Raven ↔ pocket | 0.15 mm (pocket) + 0.2 mm (narrower raven base) per side |
| Button cap shaft ↔ hole | 5.0 mm in 5.6 mm, barb 0.2 mm |
| Transport lid ↔ frame | 0.3 mm per side, crush ribs 0.2 mm interference |
| Button pin ↔ hole (FRDM-IMX8MPLUS) | 3.4 mm in 4.0 mm, collar 4.8 mm 0.4 mm under the panel |

All parameters are in the `P` dictionary at the top of [`generator/enclosure.py`](generator/enclosure.py).

## Generator

```bash
cd generator
pip install -r requirements.txt               # core: STL + 3MF
python build_all.py                           # all boards -> ../models (add --no-render on headless boxes)
python build_all.py nucleo_f446re             # one board
python plates.py                              # mixed plates and lid plates -> ../plates
python verify.py                              # collisions, lid grip + watertight STL (used by CI)
python check.py                               # collision report per part pair
python docs_images.py                         # docs/img/*.png from the current models (needs the render extras)
python emblem_variants.py                     # docs/img/emblem_variants.png
```

PNG previews need `pip install -r requirements-render.txt` (and `libosmesa6` +
`PYOPENGL_PLATFORM=osmesa` on a headless Linux box).

### Adding a board

1. Download the board's production files (Gerber, drill, pick-and-place) from the manufacturer into
   `hardware-files/` (git-ignored; point `RAVEN_HW_DIR` elsewhere if you keep them outside the repo).
2. Add an entry to [`generator/boards.py`](generator/boards.py): PCB outline, `below`/`above`
   clearances, mounting holes, ports, windows, tabs, buttons, raven position. The docstring at the top
   lists every key.
   For boards with a STEP model, also list component envelopes under `parts` (connector faces
   that stick out past the PCB edge as separate boxes), so `verify.py` checks against them.
3. `python overlay.py <board>` draws the enclosure features over the board's silkscreen. Check that
   windows, ports and tabs land where they should.
4. `python build_all.py <board> && python verify.py`, then print the panel first: it's the fastest
   part to check fit.
   `verify.py` also catches a lid that's too low: the panel wedges need `above` ≥ ~8.5 mm, or they
   reach into the base.

## Revision notes

| Version | Change |
|---|---|
| v3 | wedge latches hold the panel in the frame |
| v4 | larger base/frame detents |
| v5–v7 | snap-in button caps; softer barb |
| v6 | panel printed face-down, raven as a separate inlay (same texture as the frame) |
| v8 | raven alignment base 0.2 mm narrower per side (elephant foot on both parts) |
| v9 | gateway caps: split only in a short window under the head, solid long shaft |
| v10 | F3 / Nucleo panels: window raised between the headers, smaller window chamfer, 2 mm ribs under narrow strips (they used to fall apart on the bed). Fit the v9 frames and bases. |
| v11 | nRF54L15 DK (PCA10156): six M3 screws, tabs only beside solid panel areas, windows for the port headers, power slider, LED0-3 and the P4 current-measurement header (PPK), caps for BUTTON 0-3 and RESET |
| v12 | Power Profiler Kit II (PCA63100): every connector through the walls (2× micro USB, power slider, logic port P2, DUT P1, P3), LED windows, a vent grille over the 1 A LDO / buck-boost / MOSFETs and over the PCB cut-out, floor slots under it (chimney). Generator: `floor_vents`, `label_at`, `pilot_d` |
| v13 | Transport lids for all six enclosures: friction fit with crush ribs, rest on the bezel, engraved raven outline and board name. Fit every frame already printed. Fit-test rim plate. `verify.py` checks that every rib grips and the skirt stays above the ports |
| v14 | Plates: `nrf54_ppk2` (both newer enclosures complete), `ravens_nrf54_ppk2`. Feet documented (Ø8 mm pads) |
| v15 | NXP FRDM-IMX8MPLUS (Yocto target): stands on its own pillars, I/O wall, 40 mm fan grille, pin buttons, notched transport lid, one plate per print. Generator: `standoffs`, `vents`, `parts` (component envelopes in `verify.py`), port `recess`, pin buttons, `feet`, `lid_notch`, multi-plate output; `lids_all` plate |
| v16 | Transport lids: the engraved raven is now a smooth silhouette without the branch and the legs, sunk like the letters (the thin outline of the panel raven came out patchy on textured PEI). Other styles in `P['lid_raven']`. Only the lid files change |
| v17 | Transport lids: the smooth raven drawn as a 1.3 mm line (`plain_line`) instead of sunk as a whole – it looked better on the test strip. Only the lid files change |

![STM panels with ribs](../docs/img/stm_panels_ribs.png)
