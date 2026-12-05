"""
Board definitions. Dimensions in mm, PCB seen from the top:
  x along pcb[0], y along pcb[1], (0,0) = bottom-left corner of the PCB outline. Sides: W (x=0), E (x=L), S (y=0), N (y=W).

  below     – clearance under the PCB (battery holder, header pins sticking out underneath)
  above     – clearance from the PCB top to the underside of the panel (tallest top-side part)
  screws    – PCB mounting holes -> posts with a pilot hole (M3 self-tapping / M2.5 screw)
  supports  – (x, y) extra support posts without a screw
  tabs      – (side, pos, width[, reach]) frame tabs that clamp the PCB edge
  ports     – wall cut-outs: side, pos (centre along the side), w, z0/z1 (relative to the PCB top)
  windows   – okna w panelu (x0, y0, x1, y1)
  buttons   – (x, y, dx, dy[, switch height]) button caps; dx/dy offsets the shaft
  emblem    – (x, y, width) of the raven; ring – 'hex' frame or None; logo – raven variant
  win_ch    – chamfer of the window edges on the panel face (default 0.8)
  ribs      – (x0, y0, x1, y1, depth) stiffening ribs under narrow panel strips
  floor_vents – (x0, y0, x1, y1) slots through the base floor; panel vents are just narrow windows
  label / label_at – text engraved under the floor, and where (board coords, default centre)

Sources: the manufacturers' production files (Gerber, drill, pick-and-place):
  nRF52840 DK PCA10056 3.0.3, nRF5340 DK PCA10095 2.0.0, nRF7002 EK PCA63556 1.0.0,
  STM32F3DISCOVERY MB1035E, NUCLEO-F446RE MB1136C.
"""

# --- shared by the Nordic DKs (PCA10056 and PCA10095 have the same outline and holes) ---
NORDIC_PCB = (136.525, 63.5)     # 5.375" x 2.5" (antenna tab on the right)
NORDIC_HOLES = [(13.97, 7.62), (15.24, 55.88), (66.04, 12.7), (66.04, 40.64),
                (90.17, 55.88), (96.52, 7.62), (128.27, 46.355)]
# left edge: J6 Li-Po (y 12.8), P21 ext. supply (19.3), J2 USB J-Link (31.75),
# P22 nRF current measurement (43.0), P23 VDD_HV (51.2) -> one port bay
NORDIC_W_BAY = dict(side='W', pos=32.5, w=46.0, z0=-2.5, z1=6.5)
NORDIC_POWER = dict(side='S', pos=6.0, w=11.0, z0=-1.0, z1=5.5)      # SW8 Power (lever on the bottom edge)
NORDIC_WINDOW = (13.0, 3.0, 99.5, 60.5)                                 # Arduino, P24, switches, RESET

BOARDS = {
    # ------------------------------------------------------------ nRF52840 DK (PCA10056)
    'nrf52840dk': dict(
        file='nRF52840-DK', label='nRF52840 DK',
        pcb=NORDIC_PCB, below=6.5, above=11.0,
        screws=NORDIC_HOLES,
        tabs=[('S', 35.0, 8), ('S', 60.0, 8), ('S', 129.0, 6), ('N', 40.0, 8), ('N', 88.0, 8), ('N', 128.0, 6),
              ('E', 28.0, 8)],
        ports=[NORDIC_W_BAY, NORDIC_POWER,
               dict(side='S', pos=89.73, w=13, z0=-2.5, z1=6.0)],            # J3 nRF USB
        windows=[NORDIC_WINDOW, (108.5, 47.8, 120.5, 56.2)],                 # + LED1-4
        buttons=[(105.65, 13.83, 0, 0), (115.91, 13.83, 0, 0),              # BUTTON 1, 2
                 (105.65, 4.50, 0, 0.7), (115.91, 4.50, 0, 0.7)],          # BUTTON 3, 4
        emblem=(117.5, 31.5, 28.0), ring=None,
    ),
    # ------------------------------------------------------------ nRF5340 DK (PCA10095) + nRF7002 EK
    # the EK sits on the Arduino headers: DK sockets 8.5 + EK pins 2.5 + PCB 1.6 + EK sockets 8.5 = 21.1 mm
    'nrf5340dk_nrf7002ek': dict(
        file='nRF5340-DK_nRF7002-EK', label='nRF5340 DK + nRF7002 EK',
        pcb=NORDIC_PCB, below=6.5, above=23.5,
        screws=NORDIC_HOLES,
        tabs=[('S', 35.0, 8), ('S', 60.0, 8), ('S', 129.0, 6), ('N', 40.0, 8), ('N', 88.0, 8), ('N', 128.0, 6),
              ('E', 28.0, 8)],
        ports=[NORDIC_W_BAY, NORDIC_POWER,
               dict(side='N', pos=109.23, w=13, z0=-2.5, z1=6.0)],           # J3 nRF USB (top edge)
        windows=[NORDIC_WINDOW, (121.8, 51.0, 132.4, 59.6)],                 # + LED1-4
        buttons=[(110.58, 13.83, 0, 0), (120.84, 13.83, 0, 0),
                 (110.58, 4.50, 0, 0.7), (120.84, 4.50, 0, 0.7)],
        emblem=(117.0, 31.5, 28.0), ring=None,
    ),
    # ------------------------------------------------------------ nRF54L15 DK (PCA10156 v1.0.0, 400708)
    # 117.0 x 63.5 mm (4.6065" x 2.5"), six M3 holes. Top: USB-C debugger (W edge), power slide switch
    # SW4 (top-left, slider on top), RESET SW1, port headers P0-P2 (2x10, 2.54 mm) in the middle,
    # nRF54L15 + coax J1 on the right, BUTTON 0-3 (bottom right), LED0-3 (top right), NFC FPC J7 (N edge).
    # Bottom: only test pads and a few through-hole pins.
    'nrf54l15dk': dict(
        file='nRF54L15-DK', label='nRF54L15 DK',
        pcb=(117.0, 63.5), below=4.5, above=11.0,
        screws=[(8.004, 5.001), (12.603, 58.499), (44.005, 5.001), (44.005, 58.499),
                (106.004, 5.001), (113.104, 58.499)],
        supports=[(63.0, 31.75), (63.0, 44.45), (76.0, 12.0)],
        # tabs only where the panel is solid (no thin strips next to a window)
        tabs=[('W', 42.0, 8), ('E', 30.0, 8), ('N', 111.0, 6), ('S', 109.0, 6)],
        ports=[dict(side='W', pos=24.13, w=13, z0=-2.5, z1=6.0),            # J3 USB-C (debugger)
               dict(side='N', pos=87.13, w=10, z0=-0.3, z1=2.5)],           # J7 NFC antenna FPC
        windows=[(10.5, 2.4, 81.5, 61.0),          # P0-P2 + P30-P32, debugger, PMIC, P5, P6, P19 debug out
                 (2.5, 54.5, 6.8, 61.0),           # SW4 power slider (reach it with a pen)
                 (96.0, 54.0, 105.5, 61.0),        # LED0-3
                 (91.0, 44.0, 100.5, 49.2)],       # P4 VDD:nRF current measurement (PPK)
        win_ch=0.3,
        ribs=[(10.5, 0.8, 52.5, 2.2, 2.0), (70.5, 0.8, 81.5, 2.2, 2.0),
              (8.0, 61.4, 23.0, 62.8, 2.0), (34.0, 61.4, 81.5, 62.8, 2.0)],
        buttons=[(87.92, 14.06, 0, 0), (98.18, 14.06, 0, 0),                # BUTTON 0, 1
                 (87.92, 4.56, 0, 0.7), (98.18, 4.56, 0, 0.7),              # BUTTON 2, 3
                 (5.34, 14.10, 0.6, 0)],                                    # RESET
        emblem=(101.0, 31.5, 25.0), ring=None,
    ),
    # ------------------------------------------------------------ Power Profiler Kit II (PCA63100 v1.0.1, 400491)
    # 85.6 x 54.0 mm, four 3.0 mm plated holes (M2.5), nothing on the bottom. Every connector is on an
    # edge: J2 USB DATA/POWER, SW1 power slide, J1 USB POWER ONLY (N edge); P2 logic port 1x10 and P1 DUT
    # 1x4 right-angle headers (S edge, pins end at the board edge, the Dupont housings go through the
    # wall); P3 2x5 1.27 mm right-angle (W edge). Heat: U9 1 A LDO + U8 buck-boost + L3 (bottom right),
    # the measurement MOSFET bank around x 65. The PCB has a 19 x 18 mm cut-out in the middle: floor
    # slots below it and panel slots above it make a chimney.
    'ppk2': dict(
        file='PPK2', label='PPK II', label_at=(42.8, 9.5),
        pcb=(85.6, 53.98), below=3.0, above=8.5,         # >= 8.5: panel wedges must stay above the split
        screws=[(5.601, 5.601), (5.601, 48.379), (80.0, 5.601), (80.0, 48.379)], pilot_d=2.1,
        tabs=[('W', 15.0, 8), ('E', 33.0, 8), ('S', 50.0, 8), ('N', 75.0, 6)],
        ports=[dict(side='N', pos=22.80, w=12, z0=-2.5, z1=6.0),            # J2 micro USB (data + power)
               dict(side='N', pos=42.80, w=10, z0=-0.5, z1=4.5),            # SW1 power slider
               dict(side='N', pos=62.80, w=12, z0=-2.5, z1=6.0),            # J1 micro USB (power only)
               dict(side='S', pos=27.60, w=28, z0=-1.5, z1=5.0),            # P2 logic port D0-D7 GND VCC
               dict(side='S', pos=65.00, w=13, z0=-1.5, z1=5.0),            # P1 DUT: GND OUT IN GND
               dict(side='W', pos=33.99, w=15, z0=-1.0, z1=5.5)],           # P3 2x5 1.27 mm
        windows=[(39.5, 40.5, 46.0, 44.0),         # LD3 status LED (side-view RGB)
                 (40.5, 9.8, 47.0, 13.3)]          # LD4 LED
                + [(x, 16.0, x + 2.2, 37.0) for x in (36.5, 40.8, 45.1, 49.4)]          # over the PCB cut-out
                + [(x, 9.0, x + 2.2, 37.0) for x in (55.0, 59.3, 63.6, 67.9, 72.2, 76.5, 80.8)],  # MOSFETs, LDO, buck
        win_ch=0.3,
        floor_vents=[(x, 19.5, x + 2.2, 34.5) for x in (35.5, 39.8, 44.1, 48.4)],
        emblem=(19.0, 27.0, 26.0), ring=None,
    ),
    # ------------------------------------------------------------ STM32F3DISCOVERY (MB1035E)
    # 66 x 97 mm, no mounting holes. P1/P2 2x25 (x 5.1-10.1 and 55.9-60.9; y 1-64.5), pins down.
    'f3discovery': dict(
        file='STM32F3DISCOVERY', label='STM32F3 DISCOVERY',
        pcb=(66.0, 97.0), below=11.0, above=12.0,
        supports=[(1.8, 2.5), (64.2, 2.5), (33.0, 2.5), (2.0, 33.0), (64.0, 33.0), (2.0, 60.0), (64.0, 60.0),
                  (3.0, 94.0), (63.0, 94.0)], post_r=1.4,
        tabs=[('N', 14.0, 6), ('N', 44.75, 6), ('S', 33.0, 8), ('W', 80.0, 8), ('E', 80.0, 8)],
        ports=[dict(side='N', pos=33.00, w=13, z0=-2.0, z1=6.5),     # CN1 USB ST-LINK
               dict(side='N', pos=56.49, w=13, z0=-2.0, z1=6.5)],    # CN2 USB USER
        # P1/P2, B1 USER, B2 RESET, LED compass; between the headers the window starts higher (LD10 from y=3.96
        # stays visible) so the strip under the window is not cut through by the bottom tab notch
        windows=[(2.5, 3.6, 63.5, 65.5), (2.5, 2.0, 11.0, 6.0), (55.0, 2.0, 63.5, 6.0)],
        win_ch=0.3, ribs=[(11.5, 0.8, 54.5, 3.6, 2.0), (0.6, 2.0, 2.0, 65.0, 2.0), (64.0, 2.0, 65.4, 65.0, 2.0)],
        emblem=(33.0, 80.5, 32.0), ring=None,
    ),
    # ------------------------------------------------------------ NUCLEO-F446RE (MB1136C)
    # 69,96 x 82,47 mm. Morpho CN7/CN10 (x 2-7 i 63-68, y 3,8-52), przyciski B1/B2 y 53,3,
    # ST-LINK snap-off line at y ~57.5. Three mounting holes.
    'nucleo_f446re': dict(
        file='NUCLEO-F446RE', label='NUCLEO-F446RE',
        pcb=(69.96, 82.47), below=10.0, above=12.0,
        screws=[(43.87, 2.49), (10.85, 54.56), (59.11, 53.29)], screw_post_r=2.6,
        supports=[(1.5, 59.2), (66.5, 60.5)], post_r=1.1,
        tabs=[('N', 8.0, 6), ('N', 62.0, 6), ('S', 30.0, 8), ('S', 58.0, 6, 3.6), ('W', 66.0, 8), ('E', 66.0, 8)],
        ports=[dict(side='N', pos=47.04, w=13, z0=-2.0, z1=6.5)],    # CN1 USB mini-B ST-LINK
        # Arduino, morpho, B1/B2, LD2; between CN8 and CN9 the window starts higher (only silkscreen text below)
        windows=[(2.5, 4.0, 67.5, 57.0), (2.5, 2.5, 15.0, 6.5), (53.9, 2.5, 67.5, 6.5)],
        win_ch=0.3, ribs=[(15.5, 0.8, 53.5, 4.0, 2.0), (0.6, 2.5, 1.8, 56.5, 2.0), (68.3, 3.0, 69.3, 56.5, 2.0)],
        emblem=(35.0, 69.5, 26.0), ring=None,
    ),
}
