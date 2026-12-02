# Team source files

Results of the team studies that the app compares against or takes parameters from (published with the team's agreement).
The app does not read these files at run time: their numbers are typed into
`village/params.py` (parameters and `HOMER_REF`), and each parameter names its source.

| file | what it is | used for |
|---|---|---|
| `eco_district/BE_eco_district_results.md` | eco-district study notes (costs, hydro, break-even) | eco-district costs, tariffs, break-even distance |
| `eco_district/ECO_results.csv`, `ECO2_results.csv`, `ECO2_results_summary_001.csv` | HOMER, isolated eco-district | `HOMER_REF` 2025 |
| `eco_district/ECO+grid_results.csv`, `ECO3+grid_results.homer_summary_001.csv`, `report_eco3.docx` | HOMER, eco-district + grid | `HOMER_REF` 2025 |
| `eco_district/ECO3_grid_turpe/` (ECO.csv, optimizedcase_*.csv, ECO3+grid_report.docx) | HOMER, eco-district run of 1 Dec 2026: PV 315 kW + hydro 21.1 kW + grid by the 8 km L2 (100 250 EUR/km), TURPE time-of-use purchase, sale 0.06 EUR/kWh; NPC 967 181, LCOE 0.0893; isolated base case NPC 1 263 334 | `HOMER_REF` 2025 |
| `full_res/FullRES_report.docx`, `FullRES.csv`, `FullRES_final.homer` | HOMER, Full RES 2030 (village + ski + eco off-grid) | `HOMER_REF` 2030 |
| `full_res/RUN_4_Grid_adjust_summary_001.csv` | earlier Full RES run (grid adjusted) | cross-check |
| `partial_res/Partial_final_schedulerate.homer`, `partialdetails_detailed_results_001_00001.csv`, `partialdetails_detailed_timeseries_001_00001.csv`, `partialRES.docx` | HOMER, partial RES 2025 (village + ski + eco on the grid, TURPE 7 HV-B scheduled rates) | `HOMER_REF` 2025 |
| `network/autrans_transformers.xlsx` | transformer placement: 22 x 160 kVA, 533 loads, cable lengths, positions | same data as `data/lv_coordinates.txt` (checked: identical) |
| `network/autrans_cable_sizing.xlsx` | LV cable sizing per load and per transformer feeder | comparison with the app's LV check |
| `team_report/VIL-E-SLD-000_v2-2.pdf` | team single-line diagram rev 01 (27 Nov 2026), drawn by Hùng Trần, checked by Thinh Tran | `data/single_line_diagram.pdf`, filter table `filter_team` |
| `team_report/main.pdf` | team report draft (30 Nov): MV feeders F1-F4, design power, protection, motors, filter | feeder table `mv_feeders`, ks 0.45 x 1.1, RM6, NSX250F, LV cable 3x95+50, L1 underground |

The village LV layout (22 x 160 kVA transformers, 533 connections) is in
`data/lv_coordinates.txt`, which the app does read.
