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
  standoffs – the board's own pillars: at, length, hex (across flats), boss_h, pocket -> printed
              bosses with a locating pocket, M3 hole and a counterbore for the screw from below;
              'below' then follows from them
  vents     – like ports, but only above the base/frame split (intake slots, flat-cable slots)
  holes     – (x, y, d) small round holes in the panel (LED, fan screws)
  btn       – per-board button overrides, e.g. style='pin' for switches too close for caps
  parts     – (x0, y0, z0, x1, y1, z1, name) component envelopes (z rel. PCB top) for verify.py
  feet      – (x, y) positions of the stick-on feet (board coords), default near the corners

Sources: the manufacturers' production files (Gerber, drill, pick-and-place):
  nRF52840 DK PCA10056 3.0.3, nRF5340 DK PCA10095 2.0.0, nRF7002 EK PCA63556 1.0.0,
  STM32F3DISCOVERY MB1035E, NUCLEO-F446RE MB1136C, nRF54L15 DK PCA10156 1.0.0, PPK2 PCA63100 1.0.1,
  FRDM-IMX8MPLUS 95022 B1 (Gerber, IPC-356, STEP, BOM).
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


# --- FRDM-IMX8MPLUS (NXP 95022 B1), 120 x 130 mm, R4.5 corners. Data: STEP-95022 (component envelopes),
# IPC-356 + drill file (refdes / holes), BOM-95022_B1 (heights of parts without a 3D model).
# All I/O on the S edge, USB-C PD power on N, microSD on E, vertical MIPI FPCs along W.
IMX_GRILLE_C = (43.45, 56.3)              # heatsink centre = 40 mm fan centre
IMX_FAN = 16.0                            # 40 mm fan: 32 mm hole spacing


def _grille(cx, cy, r=18.0, w=2.2, pitch=4.3, n=4):
    """Round grille from straight slots (fits the 40 mm fan opening)."""
    out = []
    for k in range(-n, n + 1):
        u = k * pitch
        half = (r * r - (abs(u) + w / 2) ** 2) ** 0.5 - 0.5 if r > abs(u) + w / 2 else 0
        if half >= 4.0:
            out.append((cx + u - w / 2, cy - half, cx + u + w / 2, cy + half))
    return out


IMX_PARTS = [
    # S edge I/O: body over the PCB, plus the face that sticks out past the PCB edge into the wall
    (9.60, 0.00, -1.23, 18.54, 7.77, 3.14, 'J3 USB-C USB3 DRP'), (9.60, -1.20, 0.00, 18.54, 0.00, 3.14, 'J3 face'),
    (24.35, 0.00, -1.23, 33.29, 7.77, 3.14, 'J19 USB-C debug'), (24.35, -1.20, 0.00, 33.29, 0.00, 3.14, 'J19 face'),
    (34.98, 0.00, -0.86, 43.33, 11.50, 4.56, 'J21 audio 3.5 mm'), (36.03, -2.50, -0.65, 42.28, 0.00, 4.35, 'J21 face'),
    (46.59, 0.00, -2.32, 61.62, 9.56, 6.13, 'J16 HDMI'), (46.61, -2.61, -0.01, 61.61, 0.00, 6.10, 'J16 face'),
    (66.15, 0.00, -0.54, 81.75, 14.63, 6.42, 'J4 USB-A 3.0'), (66.77, -1.90, -0.54, 81.12, 0.00, 6.41, 'J4 face'),
    (83.22, 0.00, -4.00, 99.54, 18.74, 13.20, 'J7 RJ45'), (83.35, -2.50, -0.15, 99.40, 0.00, 13.20, 'J7 face'),
    (101.52, 0.00, -4.05, 117.84, 18.74, 13.15, 'J5 RJ45 PoE'), (101.65, -2.50, -0.20, 117.70, 0.00, 13.15, 'J5 face'),
    # N / E edge
    (99.46, 122.23, -1.23, 108.40, 130.00, 3.14, 'J2 USB-C PD power'), (99.46, 130.00, 0.00, 108.40, 131.20, 3.14, 'J2 face'),
    (104.66, 58.70, -0.58, 119.79, 75.40, 2.00, 'J17 microSD'),
    (107.26, 60.60, 0.65, 122.26, 71.60, 1.85, 'microSD card'),
    (110.40, 117.20, 0.00, 119.40, 120.70, 5.50, 'SW3 power slider'),
    # tall parts on top
    (30.45, 37.57, 0.00, 56.45, 75.07, 11.70, 'heatsink 26x27.5x10 on 1.5 mm standoffs'),
    (1.00, 9.10, -2.40, 6.08, 59.90, 8.60, 'J18 GPIO 2x20'),
    (8.10, 47.20, -2.40, 13.18, 59.90, 8.60, 'J27 CAN/I2C 2x5'),
    (14.36, 93.50, 0.00, 22.03, 100.50, 5.30, 'J20 JTAG'),
    (7.40, 79.08, 0.00, 10.90, 83.28, 4.90, 'P2 RTC battery'),
    (9.50, 123.15, -1.40, 52.15, 128.90, 4.60, 'J8 LVDS'),
    (9.50, 112.48, -1.40, 52.15, 118.23, 4.60, 'J9 LVDS'),
    (54.30, 123.15, -1.40, 68.30, 128.90, 4.60, 'JP1'),
    (54.30, 112.63, -1.40, 68.30, 118.38, 4.60, 'JP2'),
    (69.90, 122.80, 0.00, 72.10, 129.00, 6.50, 'J10 + jumper'),
    (69.80, 115.90, 0.00, 76.00, 118.00, 6.50, 'J11 + jumper'),
    (71.80, 118.00, 0.00, 74.00, 120.10, 6.50, 'J12'),
    (71.80, 113.80, 0.00, 74.00, 115.90, 6.50, 'J28'),
    (89.70, 123.10, -1.50, 97.10, 129.10, 7.00, 'J1 aux DC'),
    (76.90, 20.80, 0.00, 81.70, 25.50, 9.00, 'J6 2x2 + jumper'),
    (21.70, 17.40, 0.00, 25.40, 25.50, 6.00, 'J22 speaker HY2.0'),
    (57.10, 78.60, 0.00, 62.10, 83.10, 6.00, 'J29 fan HY2.0'),
    (3.10, 62.68, 0.00, 5.10, 78.18, 4.20, 'J13 MIPI CSI1 FPC'),
    (3.10, 83.84, 0.00, 5.10, 99.34, 4.20, 'J14 MIPI CSI2 FPC'),
    (3.10, 105.00, 0.00, 5.10, 120.50, 4.20, 'J15 MIPI DSI FPC'),
    (26.80, 93.28, 0.00, 33.48, 101.63, 2.30, 'SW5 boot DIP'),
    (7.75, 85.40, 0.00, 11.90, 89.55, 2.50, 'SW6 ON/OFF'),
    (13.16, 85.40, 0.00, 17.30, 89.55, 2.50, 'SW7 RESET'),
    (18.56, 85.40, 0.00, 22.71, 89.55, 2.50, 'SW8 USER'),
    (24.60, 85.60, 0.00, 26.66, 89.00, 1.00, 'D16 RGB LED'),
] + [(x0, y0, 0.50, x0 + 7.03, y0 + 7.03, 7.70, 'electrolytic 6.3x7.7') for (x0, y0) in
     [(7.99, 104.19), (74.20, 121.49), (81.50, 121.49), (61.47, 104.16), (56.36, 89.11), (52.90, 104.42), (44.37, 80.66)]
] + [
    # M.2 Key-M socket + a 2280 NVMe on the 5 mm standoff, 8 mm standoffs BH7-10, Key-E 2230 underneath
    (84.83, 27.80, -0.65, 106.73, 36.20, 6.55, 'J23 M.2 Key-M socket'),
    (84.60, 30.00, 4.80, 106.60, 115.50, 9.50, 'M.2 2280 SSD (optional)'),
] + [(x - 3.1, y - 3.1, 0.0, x + 3.1, y + 3.1, 8.0, 'BH7-10 M2.5 standoff 8 mm') for (x, y) in
     [(74.5, 46.09), (74.5, 103.09), (116.5, 46.09), (116.5, 103.09)]
] + [
    (84.50, 44.50, -10.0, 106.50, 80.00, -1.6, 'J24 M.2 Key-E 2230 card (bottom)'),
    (66.15, 8.90, -5.20, 81.75, 13.50, -1.6, 'J4 legs (bottom)'),
]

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
    # ------------------------------------------------------------ FRDM-IMX8MPLUS (95022 B1)
    # Stands on its four 11 mm brass hex pillars (M3, shipped on the board) -> printed bosses with
    # M3x6 screws from below. 40 mm fan (5 V, J29) can sit on the grille over the heatsink.
    'imx8mp_frdm': dict(
        file='FRDM-IMX8MPLUS', label='FRDM-IMX8MPLUS',
        pcb=(120.0, 130.0), above=14.0,               # RJ45 13.2 mm, heatsink 11.7 mm
        standoffs=dict(at=[(4.5, 4.5), (4.5, 125.5), (115.5, 25.0), (115.5, 125.5)],
                       length=11.0, hex=5.0, boss_h=3.0, pocket=0.6),
        feet=[(18.0, 4.0), (105.0, 4.0), (18.0, 126.0), (95.0, 126.0)],
        tabs=[('W', 81.0, 5), ('W', 102.2, 5), ('E', 36.0, 8), ('E', 88.0, 8), ('N', 112.0, 6)],   # clear of BH7-10
        ports=[dict(side='S', pos=14.07, w=12.4, z0=-2.4, z1=4.3),       # J3 USB-C (USB 3.0 DRP)
               dict(side='S', pos=28.82, w=12.4, z0=-2.4, z1=4.3),       # J19 USB-C debug UART
               dict(side='S', pos=39.15, w=8.4, z0=-2.35, z1=6.05),      # J21 audio jack
               dict(side='S', pos=54.11, w=15.6, z0=-0.5, z1=6.6),       # J16 HDMI
               dict(side='S', pos=73.95, w=14.9, z0=-1.0, z1=6.9),       # J4 USB-A 3.0
               dict(side='S', pos=82.20, w=2.6, z0=-0.5, z1=6.9),        # (bridge: no thin wall strip)
               dict(side='S', pos=91.38, w=16.9, z0=-0.5, z1=13.6),      # J7 RJ45
               dict(side='S', pos=100.53, w=1.6, z0=-0.5, z1=13.6),      # (bridge)
               dict(side='S', pos=109.68, w=16.9, z0=-0.5, z1=13.6),     # J5 RJ45 (PoE)
               dict(side='N', pos=103.93, w=12.4, z0=-2.4, z1=4.3),      # J2 USB-C PD power (45-65 W)
               dict(side='E', pos=66.10, w=13.0, z0=-0.6, z1=3.6,        # J17 microSD (push-push)
                    recess=(22.0, -3.0, 6.5, 1.6))],
        vents=[dict(side='W', pos=y, w=14.0, z0=7.5, z1=10.0) for y in (70.43, 91.59, 112.75)]   # FPC cables
              + [dict(side='E', pos=y, w=2.4, z0=6.5, z1=10.5) for y in (8, 13, 18, 23, 28, 108, 113, 118, 123)]
              + [dict(side='N', pos=x, w=2.4, z0=6.5, z1=10.5) for x in (57, 62, 67, 72, 77, 82, 87)],
        windows=[(2.2, 8.6, 13.9, 60.4),               # J18 GPIO + J27 CAN/I2C headers
                 (26.3, 92.8, 34.0, 102.1),            # SW5 boot mode DIP
                 (110.0, 115.4, 117.8, 122.4)]         # SW3 power slider
                + _grille(*IMX_GRILLE_C)               # heatsink / 40 mm fan
                + [(x, y0, x + 2.2, y1) for x in (87.0, 91.3, 95.6, 99.9) for (y0, y1) in ((44.0, 74.0), (80.0, 110.0))],  # M.2
        win_ch=0.3,
        holes=[(25.63, 87.3, 2.8)]                     # D16 RGB LED
              + [(IMX_GRILLE_C[0] + sx * IMX_FAN, IMX_GRILLE_C[1] + sy * IMX_FAN, 3.6) for sx in (-1, 1) for sy in (-1, 1)],
        buttons=[(9.825, 87.475, 0, 0, 2.5), (15.23, 87.475, 0, 0, 2.5), (20.635, 87.475, 0, 0, 2.5)],  # ON/OFF RESET USER
        btn=dict(style='pin', btn_hole=4.0, btn_shaft=3.4, flange=4.8, pin_gap=0.4, proud=1.0),
        floor_vents=[(x, 50.0, x + 2.2, 78.0) for x in (87.0, 91.3, 95.6, 99.9, 104.2)],
        parts=IMX_PARTS, lid_notch=True,
        emblem=(100.0, 21.0, 28.0), ring=None,
    ),
}
