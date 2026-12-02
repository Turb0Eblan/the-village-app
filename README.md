# The Village – network & distributed generation app

Start: double-click `Start The Village.command` (first start installs numpy + matplotlib
into `~/.venvs/village-dg`), or run `python main.py` in an environment with numpy and matplotlib.

## Calculation method (top bar)
**Method** switches between two ways of sizing the same network:
- **App calculation** (default):
  - lines and transformers are sized on the hourly load curves (peak with a 1.25 margin), and a substation also takes the largest of curve peak, ks(N) and the team rule;
  - the harmonic filter is sized by the app: q = 30, tuned at 0.96 h, smallest total Q that passes every limit.
- **Team calculation** follows the team report:
  - design powers: village transformers at contracts x 0.45 x 1.1, line currents at contracts x 0.45 and cos phi 0.95, ski resort at P_peak / 0.95 (team answer of 2 Dec; the draft used 0.9 -> 155.2 kVA);
  - L0 resistance is taken hot (x 1.24);
  - the team filter of Table 5 (branches tuned on h, reactor q 130-190) is checked in the app's network model.

  This reproduces the team tables: L0 64.0 A / 1.59 %, F1-F4 12.5 / 15.5 / 19.1 / 12.7 A, ski line 4.25 A (4.48 A with the draft's 0.9), Q4 5.74 kA, TR-SKI 160 kVA in 2010.
  The team filter passes every current limit and the THDi (13.1 % against 13.89 %), but the power factor after it is 0.94-0.945, below the 0.95 target (1 problem from 2015 on).

Both methods use the IEC 61000-3-12 limits interpolated linearly between R_sce rows, as the standard permits
(Parameters -> Ski resort -> harm_interp). At the ski bus R_sce = 42.8 gives I5 11.68 %, I7 7.73 %, I11 3.66 %, I13 2.30 %,
THD 13.89 %, and the app's filter is 90 kvar (105 kvar with the R_sce >= 33 row).

Losses and the economics use the hourly curves in both methods. Runs made with the team method are labelled "team" on the Compare page.
The parameters are in Parameters -> Calculation method and the table `filter_team`.

## Screens
- **Map**: real map of Autrans (Google map / terrain / satellite, OpenStreetMap, OpenTopoMap) or a
  schematic view. Overview shows source, village, ski resort, eco-district and the MV lines.
  **Team LV network** (checkbox in the Map bar): in the village view the map shows the team's LV study
  (`data/lv_coordinates.txt`, from coordinates.txt): 22 transformers of 160 kVA and 533 subscribers, each
  linked to its transformer and coloured by it, plus the 20 kV feeders F1-F4 from the main board at T12. Click a transformer
  for its loading, short-circuit currents, voltage drop, LV cable and feeder breaker.
- **Village network calculation** follows this layout (parameter `geo.vil_layout` = team; "single" gives
  back the old 1 x T1 + feeder F1 model):
  each transformer gets the village curve in proportion to its contracted kVA (EV curve on T06), and is
  sized on max(curve peak, contracts x (a + b/sqrt N), contracts x 0.45 x 1.1 as in the team report);
  the 20 kV cables are the team's feeders F1-F4 from the main board at T12 with their segment lengths
  (Parameters -> mv_feeders; `geo.mv_routes` = prim gives the shortest tree instead); one cable
  section is chosen for all feeders (current, thermal short-circuit, voltage drop, capitalised cost);
  for every transformer: Isc at MV and LV (c = 1.05 at 400 V), drop to the LV bus, LV cable
  H1 XDV-AS 3x95+50 (team bulk choice) on 4 feeders (Silec k_V drop to
  the load centre = mean cable length, Ik1 at the farthest subscriber, breaker sensitivity) and the
  feeder breaker. Tabs *Village transformers (team study)*, *Village MV feeders* and *Village MV cable choice*.
  The view list also has **Single line diagram**: the team CAD drawing VIL-E-SLD-000 rev 01
  (`data/single_line_diagram.pdf`) with zoom (pinch, wheel, Cmd + scroll, +/-), two-finger scroll or drag
  to move, Fit and Open PDF. Pinch also zooms the real map (needs pyobjc on macOS, installed by the launcher).
  Replace the PDF to update it; the PNG next to it is re-rendered if PyMuPDF is installed,
  otherwise render it again at 300 dpi.
  Click a block: the map zooms in and shows where the substation, transformers, loads, plants,
  lifts and the LV feeder (houses along one road) are. The side panel shows the selected
  equipment; "Open details" opens the single-line diagram, typeset formulas and tables.
  Positions come from the team Google My Map and can be edited in Parameters -> sites / routes.
  Tiles are kept in `data/map_tiles.sqlite`, so places already seen also work offline.
- **Year** (top), as in the team report: 2010 base (village + ski on the grid) → 2015 new chairlift
  (lift 2 with LS motor, ATV66 drive and filter) → 2020 EV charging stations → 2025 eco-district
  (isolated and connected by L2 compared) with partial RES in the village (default) → 2030 Full RES: village,
  ski and eco-district on one off-grid renewable microgrid (compared with the team's HOMER FullRES).
  L1 to the ski resort is underground (team choice).
  2025 has four cases: **2025** (a, partial RES, eco-district isolated vs connected, the cheaper wins),
  **2025-iso** (b, eco-district as an isolated microgrid, team HOMER ECO3 base case),
  **2025-grid** (c, eco-district connected by L2 and selling its surplus, team HOMER ECO3+grid) and
  **2025-nz** (d, net-zero village: export >= import over the year, like the team HOMER PartialRES run).
- **Parameters**: every input and catalogue (transformers, conductors, ATV66, tariffs, flows…),
  with its source. Double-click to edit, then press **Calculate**.
- **Setup**: what exists in the chosen year (lift VFD, chargers, RES, eco-district mode…).
- **Compare**: all runs side by side, a chart, and the team's HOMER results next to the app's.
- **Report**: full calculation log for a run, all tables, CSV export.

## What is calculated
- Load curves rebuilt from the team files (lift and EV powers are parameters).
- Equipment models: Minera transformers, SM6/SF1 and Compact NSX / Masterpact breakers,
  Leroy-Somer LS motors, ATV66 drives, Silec MV and LV cables.
- LV feeder example (one road of the village, as asked in class): diversity, Silec voltage drop,
  minimum fault current at the last house vs breaker setting, house branch breaker.
- Transformer sizing, conductor choice for L1/L2 (ampacity, ΔU, short-circuit thermal limit,
  capitalised cost over 20 yr at 8 %), Isc at Q0…Q6 (IEC 60909), breakers.
- Lift 2: motor + ATV66 choice, IEC 61000-3-12 limits, passive filter sized step by step,
  THDv, impedance scan.
- Hourly energy model (PV, river/stream hydro with penstock losses, wind, biogas, battery, grid),
  EDF option + subscription choice, NPC / LCOE / renewable fraction, search over sizes,
  eco-district isolated vs grid and break-even distance.

Code: `village/params.py` (inputs), `network.py`, `energy.py`, `engine.py`, `ui_*.py` (interface).
Data: `data/` (8760 h load curves in kW and weather).

## Dashboard, best values, harmonics (lecture DG7)
- **Dashboard** (top bar): key figures of a run as tiles and six charts: monthly supply mix, average January/July day, NPC breakdown, network margins (% of each limit), and NPC and renewable share across runs.
- **Best values:**
  - Compare page: the best run per quantity is green with a ★, the worst is red.
  - Option tables: the best NPC, LCOE, cost, renewable share, CO2 or THD value is marked with ★. Failed options are ignored.
- **Lift 2 harmonics** follow the 3 steps of lecture DG7:
  1. **Line choke.** Sized by matching impedances with the ATV66 test case: X_ch = X_lab + X_ch,mfr − X_net, with the test at 400 V / 22 kA and 0.15 mH. Results are checked against IEC 61000-3-12 for the R_sce and against EN 50160 for V_h.
  2. **Oversized transformer.** Up to `ski.harm_tr_max` × Sn.
  3. **Tuned filters.** One per non-compliant harmonic:
     - C comes from the reactive power to compensate. Q is first split equally (as in the lecture); if that cannot pass, it is split by the excess harmonic current.
     - L = 1/(C ω_h²), and R comes from the quality factor q.
  - THD = sqrt(Σ I_h²) / I_1.
  - Tables: "Harmonic compliance steps", "Harmonic filter design", "Filter sizing iterations".

## LV feeder on real streets
The LV feeder F1 follows the real streets (La Côte, Le Cornet), and its 24 houses are the real buildings closest to the road. Both come from OpenStreetMap (© OpenStreetMap contributors, ODbL) and are stored in Parameters → routes / lvf_houses.

The voltage drop uses the real distance of each house along the street. When the best system uses the largest size in a search list, the optimiser now tests 1.5× and 2× that size itself, and only warns if a larger size really is cheaper.

## Folders

- `village/` - the application code
- `data/` - files the app reads (load curves, `lv_coordinates.txt` = team LV layout, map tiles cache)
- `sources/` - team HOMER results and study notes used as references (see `sources/README.md`)

## Authors
Distributed Generation project, Ense3, group A:
- Artur Nam ([@Turb0Eblan](https://github.com/Turb0Eblan)), the Village App
- Thinh Tran ([@tltthinh](https://github.com/tltthinh))
- Minh Tuan
- Bao Duy
- Hùng Trần
- Nguyen Anh Huy

The team's studies (LV layout, MV feeders, protection, motors and filter, HOMER runs, single-line diagram VIL-E-SLD-000)
are in `sources/` and are used by the app with the team's agreement.
