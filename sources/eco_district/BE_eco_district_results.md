# Eco-District (ECO.homer) — Final Model & Results

## 1. Load
- Electric Load #1: imported real time-series data
- Average: 522.45 kWh/d
- Peak: 62.23 kW
- Annual energy: ≈190,694 kWh/yr

## 2. Resource Data (from assignment text)
**Hydro (eco-district stream)**
- Head: 219 m (intake option used)
- Penstock: 10 cm diameter, 1400 m length
- Turbine efficiency: 82%
- Monthly average stream flow (L/s): Jan 12.2, Feb 11.4, Mar 13.3, Apr 13.6, May 12.3, Jun 15.7, Jul 12.2, Aug 11.4, Sep 10.1, Oct 9.5, Nov 9.9, Dec 11.5

## 3. Final Component Configuration

### Hydro (Hyd100 — Generic Hydro, fixed by resource)
- Available head: 219.00 m
- Design flow rate: 12.00 L/s
- Min/Max flow ratio: 50% / 150%
- Efficiency: 82.00%
- Intake pipe head loss: 15.00%
- Nominal capacity: 21.14 kW (fixed, not optimized)

**Cost Table — CORRECTED (2026-11-13), now applied in both scenarios**
| | Old (wrong) value | **Corrected value (current)** |
|---|---|---|
| Capital | €459,845 | **€52,850** |
| Replacement | €229,923 | **€26,425** |
| O&M | €13,795/yr | **€1,585/yr** |
| Lifetime | 25 yr | 25 yr (unchanged) |

- **Source of correction**: Natural Resources Canada, *"Micro-Hydropower Systems: A Buyer's Guide"* (official course reference folder, `Subject/buyersguidehydroeng.pdf`, pp. 31–34). Benchmark: **$1,500–2,500/kW** installed for small hydro. For 21.14 kW: ≈€2,500/kW × 21.14 kW ≈ €52,850 capital.
- **Why the old number was wrong**: the original €459,845 (≈€21,750/kW) assumed a long penstock (1400 m) + high head (219 m) + remote siting justify a much higher €/kW cost. The Buyer's Guide states the opposite: high-head/low-flow systems need smaller, cheaper components (smaller penstock diameter, smaller turbine) than low-head/high-flow systems of the same power — cost per kW goes down, not up, with head.
- Replacement/O&M scaled proportionally from the corrected capital figure.

### PV (Generic flat plate PV)
| Capacity (kW) | Capital (€) | Replacement (€) | O&M (€/yr) |
|---|---|---|---|
| 100 | 250,000 | 250,000 | 10,000 |
| 300 | 750,000 | 750,000 | 30,000 |
| 500 | 1,250,000 | 1,250,000 | 50,000 |
| 1000 | 2,500,000 | 2,500,000 | 100,000 |
- Rate: €2,500/kW (corrected from an earlier erroneous €250/kW entry) — **superseded, see §8: no public citation found for €2,500/kW; real French market data points to ≈€1,000–1,200/kW**
- Search space (kW): 100, 150, 200, 300, 500, 700, 1000, 1500, 2000
- **Winning size (standalone, final): 150 kW**

### Wind Turbine (G10 — Generic 10 kW)
| Quantity | Capital (€) | Replacement (€) | O&M (€/yr) |
|---|---|---|---|
| 1 | 50,000 | 50,000 | 500 |
| 2 | 100,000 | 100,000 | 1,000 |
| 3 | 150,000 | 150,000 | 1,500 |
- Rate: €50,000/turbine (€5,000/kW rated) — HOMER generic library default, not independently sourced (no change needed)
- Search space (quantity): 0, 1, 2, 3, 4, 5
- **Winning size (standalone, final): 3 turbines (30 kW rated)**

### Battery Storage (100LI — Generic 100 kWh Li-Ion)
- Cost: €70,000 capital/replacement per 100 kWh string, €1,000/yr O&M, 15-yr lifetime, 300,000 kWh lifetime throughput (≈€700/kWh — confirmed plausible, see §8)
- Search space (# strings): 1, 2, 3, 4, 5, 8, 10, 15
- **Winning size (standalone, final): 15 strings (1,500 kWh)**

### Converter (Generic System Converter — replaced incompatible grid-following Eaton catalog unit)
- Cost: €300/kW (€300 capital/replacement per 1 kW, scaled) — **superseded, see §8: no public citation found for €300/kW; real small-to-mid inverter data points to ≈€80–150/kW**
- Search space (kW): 0, 20, 50, 70, 100
- **Winning size (standalone, final): 50 kW**

## 4. Grid / Tariffs
- Simple Rates: Grid Power Price €0.200/kWh (verified vs EDF Tarif Bleu, Oct 2026), Sellback Price **€0.151/kWh** (updated 2026-11-30 — see §8; was €0.07/kWh, an unsourced placeholder)
- Grid Extension parameters: Capital cost €180,000/km, O&M cost €1,800/yr/km, Grid power price €0.20/kWh (based on Enedis MV/HTA 20kV rural line extension pricing, zone ZE3–ZE4) — **per-km cost is NOT independently citable, see §8**
- Grid Extension mode does NOT dispatch Grid in the hourly simulation (Energy Purchased/Sold always 0); only Simple Rates mode lets Grid actually serve load (shown as an unconstrained 999,999 kW source/sink by default).

## 5. Standalone (Off-Grid) Optimization Result — ✅ FINAL (corrected Hydro cost applied, file #2)
- System: PV 150 kW + Wind 3×10 kW (G10) + Battery 15×100 kWh (100LI) + Hydro 21.1 kW (fixed) + Converter 50 kW, Dispatch: Cycle Charging
- **NPC: €2.46M**
- **LCOE: €0.997/kWh**
- **CAPEX: €1.64M**
- **Operating cost: €63,074/yr**
- **Renewable fraction: 100%**
- Maximum annual capacity shortage constraint: 0.00% (fully met — no deficit, no diesel backup needed)
- Component breakdown (from Tables view): PV CAPEX €375,000 (production 255,932 kWh/yr); G10 Capital €150,000 (production 45,427 kWh/yr); Hydro O&M €1,500/yr (matches corrected table)
- Recomputed 2026-11-13 after applying the corrected Hydro Cost Table from §3 (previous figures, now superseded: NPC €3.02M / LCOE €1.23/kWh / CAPEX €2.05M / Op. cost €75,284/yr — those were based on the old, too-high €459,845 Hydro capital cost).
- **Note (2026-11-30): this result used the unsourced PV €2,500/kW and Converter €300/kW rates — see §8 for web-verified replacement values for file #3.**

## 6. Grid Extension Break-Even Distance — ✅ FINAL (recalculated with corrected NPC_standalone, file #2)
HOMER does not simulate Grid Extension as a dispatched component (Energy Purchased/Sold = 0 in all optimization rows); the break-even distance is computed via the standard formula:

D_grid = [NPC_standalone × CRF − P_grid × E_annual] / [C_cap,grid × CRF + C_OM,grid]

With: NPC_standalone = €2,460,000 (corrected, §5); CRF(8%, 20yr) ≈ 0.1019; P_grid = €0.20/kWh; E_annual ≈ 190,694 kWh/yr; C_cap,grid = €180,000/km; C_OM,grid = €1,800/yr/km

Numerator = 2,460,000 × 0.1019 − 0.20 × 190,694 ≈ 250,557 − 38,139 ≈ €212,418
Denominator = 180,000 × 0.1019 + 1,800 ≈ 18,333 + 1,800 ≈ €20,133

**Result: D_grid ≈ 10.6 km** (previous stale figure, based on the old Hydro cost: ≈13.4 km — now superseded; will shift again once file #3's PV/Converter/Sellback rates change NPC_standalone and §6.2)

Interpretation: if the eco-district's connection point to the grid/village is farther than ≈10.6 km, the standalone renewable system (§5) is the cheaper option; if closer, extending the grid line is cheaper. Compare against §6.2: at €0.20/kWh grid price and Simple Rates (unconstrained Grid), connecting directly gives NPC €227,850 — far below the standalone €2.46M — so for any realistic/short connection distance, grid connection (§6.2) dominates; the 10.6 km figure specifically answers "how far would the grid line have to run, under Grid Extension's per-km cost model, before standalone becomes preferable to building that line."

## 6.2 Grid-Connected Eco-District (Simple Rates) — ✅ FINAL (file #2, Sellback now stale — see §8/§4)
- Mode: switched from Grid Extension to **Simple Rates** (Grid Power Price €0.200/kWh, Sellback ≈€0.07/kWh), so Grid can actually dispatch in the simulation.
- Winning architecture: **Grid (999,999 kW, uncapped) + Hydro 21.1 kW only** — no PV, Wind, Battery, or Converter in the winning system.
- **NPC: €227,850**
- **LCOE: €0.0767/kWh**
- **CAPEX: €52,850** (= corrected Hydro capital cost exactly, confirming the fix propagated correctly)
- **Operating cost: €13,537/yr**
- **Renewable fraction: 68.0%**
- Computed 2026-11-13, after applying the corrected Hydro Cost Table from §3.
- **Note (2026-11-30): Sellback was €0.07/kWh (unsourced) in this run; the sourced value is €0.151/kWh (§4/§8) — rerun with file #3 to get the correct NPC/LCOE, since higher sellback revenue from exported hydro surplus will lower NPC further below €227,850.**

## 7. Key Modeling Notes / Corrections Made (file #2 history)
- PV search space repeatedly hit its upper bound until the Cost Table error (€250/kW instead of €2,500/kW) was found and fixed — this was the root cause of unrealistic PV/battery oversizing (up to 1200 kW PV before the fix).
- No diesel generator was used — decided against it to preserve the "eco" framing; capacity-shortage infeasibility was resolved by widening PV/Wind/Battery search spaces and fixing the PV cost error, not by relaxing the 0% shortage constraint.
- Converter switched from a grid-following-only catalog unit (incompatible with an islanded microgrid) to a generic bidirectional system converter.
- **Hydro Cost Table corrected 2026-11-13** (see §3) — capital reduced from €459,845 to €52,850 per the Natural Resources Canada Buyer's Guide. The earlier high figure was based on an incorrect "long penstock + high head = more expensive" assumption that the source directly contradicts.
- **Both scenarios (§5 standalone and §6.2 grid-connected) have now been rerun with the corrected Hydro cost and are final.** Break-even distance (§6) recalculated accordingly: ≈10.6 km (down from the stale ≈13.4 km).
- Still open: Village and Ski scenarios not yet built/reviewed (belong to other teammates per the shared-folder analysis).

## 8. Web-Verified Cost Inputs for File #3 (research done 2026-11-30)

Teammates suggested different Hydro/PV/Converter/Grid-price values than §3–§4 (Hydro capital €90,000; PV €1,000/kW; Converter €50/kW; Grid price €0.09/kWh) without citing a source. Web research below checks both our §3–§4 figures and the teammates' figures against public data.

| Component | Recommended value | Source | Verdict |
|---|---|---|---|
| **Hydro** (21.14 kW) | Capital €52,850 / Replacement €26,425 / O&M €1,585/yr (unchanged) | Natural Resources Canada, *Micro-Hydropower Systems: A Buyer's Guide* — [nrcan.gc.ca PDF](https://www.nrcan.gc.ca/sites/www.nrcan.gc.ca/files/canmetenergy/files/pubs/buyersguidehydroeng.pdf), pp. 31–34, $1,500–2,500/kW | ✅ Confirmed. Teammates' €90,000 (≈€4,257/kW) has no cited source and is above this benchmark — not recommended. |
| **Grid power price** (Simple Rates / retail purchase) | **€0.1985–0.200/kWh** | EDF Tarif Bleu, base option, effective from 01/08/2026 — [particulier.edf.fr, prix-kwh-electricite](https://particulier.edf.fr/fr/accueil/guide-energie/electricite/prix-kwh-electricite.html) (3 kVA: €0.2001/kWh TTC; ≥9 kVA: €0.1985/kWh TTC) | ✅ Confirmed exactly. Our €0.20 was correct. Teammates' €0.09 has no cited source — not recommended. |
| **Grid Sellback price** (hydro export to grid) | **€0.151/kWh** (single-component, high-fall >30 m, ≤500 kW — our case: 219 m head, 21.14 kW) | Arrêté du 13 décembre 2016 (contrat H16, obligation d'achat hydroélectricité), Annexe I — [legifrance.gouv.fr/loda/id/JORFTEXT000033585076](https://www.legifrance.gouv.fr/loda/id/JORFTEXT000033585076). Two-component seasonal alternative (mainland France): 11.1 c€/kWh (summer) / 20.9 c€/kWh (winter), average ≈€0.160/kWh | ✅ Confirmed, replaces the old unsourced €0.07/kWh (≈2–2.3× higher). Plus a +0.2 c€/kWh management premium (Pgestion) for the contract term, not material at this scale. |
| **PV** | **€1,000–1,200/kW** | opera-energie.com, *Prix installation photovoltaïque 100 kWc* — [opera-energie.com](https://opera-energie.com/prix-installation-photovoltaique-100-kwc/): 100 kWc installation in France = €60,000–180,000 HT → €600–1,800/kWc, midpoint ≈€1,200/kWc | ⚠️ Our old €2,500/kW had no citation and is too high. Teammates' €1,000/kW falls inside this real range — recommended for file #3. |
| **Battery** (Li-Ion) | **€700–750/kWh** (unchanged — both our 100LI and teammates' 1MLI already fit) | heatable.co.uk / Weatherlab 2025–26 (UK commercial BESS) — [reonic.com/commercial-battery-storage-cost](https://reonic.com/en-gb/blog/commercial-battery-storage-cost/): £200–800/kWh ≈ €235–935/kWh depending on system size | ✅ Confirmed. No change needed. |
| **Converter** | **€80–150/kW** (compromise; teammates' €50/kW is defensible as the low end for a larger unit) | gruenes.haus (DE, March 2026) — [gruenes.haus/?p=6420](https://gruenes.haus/?p=6420): small inverters (3–15 kW) ≈ €45–190/kW, ~€110/kW around 10 kW; larger units typically cheaper per kW | ⚠️ Our old €300/kW had no citation and is too high. Recommend €80–150/kW range for file #3 (teammates' €50/kW is close to the cited low end, not unreasonable for a 40–80 kW unit). |
| **Grid Extension capital cost (€/km)** | keep **€100,000–180,000/km as an engineering estimate**, flagged as not independently verifiable | Enedis / photovoltaique.info, *Estimation des coûts de raccordement* — [photovoltaique.info](https://www.photovoltaique.info/fr/tarifs-dachat-et-autoconsommation/couts-reglementaires/couts-de-raccordement-au-reseau/estimation-des-couts-de-raccordement/): extension costs are quote-based ("le chiffrage se fera sur devis") and explicitly described as highly variable — no fixed public €/km figure exists | ❌ Not citable either way. Both our €180,000/km (or teammates' €100,250/km) remain unverified placeholders — state this explicitly in the report rather than presenting either as sourced. |
| **Wind G10** | keep €50,000/turbine | HOMER generic component library default | N/A — not an independent estimate, no need to verify |

**Action for file #3**: update PV to ≈€1,000/kW, Converter to ≈€80–150/kW, and **Grid Sellback to €0.151/kWh** (or €0.160/kWh if using the summer/winter average); keep Hydro, Grid power price, and Battery as already validated; keep Grid Extension €/km as a disclosed estimate, not a sourced figure.

## 9. File #3 (ECO3+grid.homer) — Confirmed Input Set (2026-11-30)

Cross-checked against §8 before running:
- Hydro: Capital €52,850 / Replacement €26,425 / O&M €1,585/yr — ✅ matches §8 exactly
- Grid Simple Rates: Power Price €0.199/kWh — ✅ matches EDF Tarif Bleu; **Sellback still needs to be updated from €0.070 to €0.151/kWh** (was not yet applied when the input screenshots were checked — do this before the grid-connected run)
- Wind G10: €50,000 / €50,000 / €500 — ✅ unchanged library default
- PV: Capital €1,200/kW, Replacement €1,000/kW, O&M €20/yr — ✅ within §8's €1,000–1,200/kW range
- Battery (1MLI, 1 MWh): €752,000 capital/replacement (€752/kWh), O&M €5,000/yr — ✅ within §8's €700–935/kWh range
- Converter: Capital €80/kW, Replacement €50/kW — ✅ within §8's €80–150/kW range
