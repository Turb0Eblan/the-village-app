"""Dashboard page: key figures of one run as tiles plus six small charts
(energy mix, typical days, NPC breakdown, network margins, trends)."""
import tkinter as tk
from tkinter import ttk
import numpy as np

from .ui_common import Plot, direction
from .ui_map import node_status
from .ui_nodes import monthly, MONTHS
from .params import YEARS

# light dashboard surface (explicit colours, readable in macOS dark mode too)
SURF, CARD, LINE = "#f4f3ef", "#fcfcfb", "#e3e2de"
INK, INK2, MUTED = "#0b0b0b", "#52514e", "#7b7a75"
GOOD, WARN, BAD = "#2e7d32", "#b26a00", "#c62828"
# energy sources (validated categorical order: yellow, blue, aqua, violet) + neutral grid
C_PV, C_HY, C_BIO, C_BAT, C_GRID = "#eda100", "#2a78d6", "#1baf7a", "#6250d6", "#9a9994"
C_MAIN, C_DIM = "#2a78d6", "#c9c8c3"


def _money(v):
    v = float(v)
    if abs(v) >= 1e6:
        return f"{v / 1e6:.2f} M\u20ac"
    if abs(v) >= 1e3:
        return f"{v / 1e3:.0f} k\u20ac"
    return f"{v:.0f} \u20ac"


class Tile(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, background=CARD, highlightbackground=LINE, highlightthickness=1,
                         padx=10, pady=6)
        self.t = tk.Label(self, background=CARD, foreground=INK2, font=("Helvetica", 11), anchor="w")
        self.v = tk.Label(self, background=CARD, foreground=INK, font=("Helvetica", 17, "bold"), anchor="w")
        self.s = tk.Label(self, background=CARD, foreground=MUTED, font=("Helvetica", 10), anchor="w",
                          justify="left", wraplength=180)
        self.bind("<Configure>", lambda e: self.s.configure(wraplength=max(120, e.width - 24)))
        self.t.pack(fill="x")
        self.v.pack(fill="x")
        self.s.pack(fill="x")

    def set(self, title, value, sub="", color=INK):
        self.t.configure(text=title)
        self.v.configure(text=value, foreground=color)
        self.s.configure(text=sub)


class SystemScheme(tk.Canvas):
    """Compact single-line diagram of the whole system for the dashboard:
    63/20 kV source -> L0 -> village (T1, plants) -> L1 -> ski (T2, lift drive,
    filter) and L2 -> eco-district (or an isolated microgrid). Click a block
    to open its detail window."""
    F_T = ("Helvetica", 10, "bold")
    F_S = ("Helvetica", 9)
    F_XS = ("Helvetica", 8)

    def __init__(self, parent, page):
        super().__init__(parent, background=CARD, highlightbackground=LINE, highlightthickness=1,
                         width=520, height=268)
        self.page = page
        self.run = None
        self.bind("<Configure>", lambda e: self.draw(self.run))

    # --- symbols
    def _bus(self, x1, x2, y, w=4):
        self.create_line(x1, y, x2, y, width=w, fill=INK, capstyle="round")

    def _tr(self, x, y, tag, col=INK):           # vertical two-winding transformer, centre (x, y)
        r = 6
        self.create_oval(x - r, y - 2 * r + 2, x + r, y + 2, outline=col, width=1.4, fill=CARD, tags=tag)
        self.create_oval(x - r, y - 2, x + r, y + 2 * r - 2, outline=col, width=1.4, fill=CARD, tags=tag)

    def _sym(self, x, y, letter, tag, fill=CARD):  # circle with a letter (G, M)
        self.create_oval(x - 8, y - 8, x + 8, y + 8, outline=INK, width=1.4, fill=fill, tags=tag)
        self.create_text(x, y, text=letter, font=("Helvetica", 8, "bold"), fill=INK, tags=tag)

    def _load(self, x, y, tag):
        self.create_line(x, y, x, y + 12, arrow="last", width=1.4, fill=INK, tags=tag)

    def _cap(self, x, y, tag):
        self.create_line(x - 7, y, x + 7, y, width=2, fill=INK, tags=tag)
        self.create_line(x - 7, y + 4, x + 7, y + 4, width=2, fill=INK, tags=tag)

    def _txt(self, x, y, text, tag="", font=None, col=INK2, anchor="n"):
        self.create_text(x, y, text=text, font=font or self.F_XS, fill=col, anchor=anchor, tags=tag,
                         justify="center" if anchor in ("n", "s") else "left")

    def _line(self, pts, ln, run, label, lab_xy, anchor="s"):
        st = node_status(run, ln)
        col = BAD if st == "FAIL" else C_MAIN
        ug = ln in run["net"] and run["net"][ln].get("type") == "UG"
        self.create_line(*pts, width=2.5, fill=col, dash=(5, 3) if ug else (), tags=ln)
        self._txt(*lab_xy, label, ln, self.F_XS, INK2, anchor)

    def _title(self, x, y, text, node, run, anchor="sw"):
        st = node_status(run, node)
        mark = "✓" if st != "FAIL" else "✗"
        self.create_text(x, y, text=f"{text}  {mark}", font=self.F_T, anchor=anchor,
                         fill=BAD if st == "FAIL" else INK, tags=node)

    # --- drawing
    def draw(self, run):
        self.run = run
        self.delete("all")
        W, H = max(self.winfo_width(), 500), max(self.winfo_height(), 200)
        if not run:
            self.create_text(W / 2, H / 2, text="System scheme - press Calculate", fill=MUTED, font=self.F_S)
            return
        p, net, k, S = run["params"], run["net"], run["kpi"], run["setup"]
        X = lambda f: f * W
        y_mv, y_lv, y_eco = 0.21 * H, 0.54 * H, 0.89 * H

        # source 63/20 kV
        xs = X(0.07)
        self.create_line(xs, y_mv - 26, xs, y_mv - 14, width=1.4, fill=INK, tags="source")
        self._txt(xs, y_mv - 28, "63 kV", "source", self.F_XS, INK2, "s")
        self._tr(xs, y_mv - 4, "source")
        self._bus(X(0.035), X(0.105), y_mv + 10)
        self._title(X(0.02), y_mv + 26, "Source", "source", run, "nw")
        if S.get("off_grid"):
            self._txt(X(0.02), y_mv + 42, "EDF open", "source", self.F_XS, BAD, "nw")
        else:
            self._txt(X(0.02), y_mv + 42, f"Isc {net['isc']['Q0']:.1f} kA", "source", self.F_XS, INK2, "nw")

        # L0
        self._line((X(0.105), y_mv + 10, X(0.17), y_mv + 10, X(0.17), y_mv, X(0.22), y_mv), "L0", run,
                   f"L0 {p['geo.L0_len']:g} km", (X(0.16), y_mv - 4))
        if S.get("off_grid"):            # Full RES: the EDF connection is open
            xo = X(0.135)
            self.create_line(xo - 6, y_mv + 4, xo + 6, y_mv + 16, width=2, fill=BAD, tags="L0")
            self.create_line(xo - 6, y_mv + 16, xo + 6, y_mv + 4, width=2, fill=BAD, tags="L0")

        # village MV bus with T1 and plants
        x1, x2 = X(0.22), X(0.52)
        self._bus(x1, x2, y_mv)
        self._title(x1, y_mv - 6, "Village 20 kV", "village", run)
        xt = X(0.27)
        self.create_line(xt, y_mv, xt, y_lv - 34, fill=INK, width=1.4, tags="village")
        self._tr(xt, y_lv - 24, "village")
        self.create_line(xt, y_lv - 14, xt, y_lv, fill=INK, width=1.4, tags="village")
        self._bus(X(0.23), X(0.33), y_lv, 3)
        self._txt(xt - 10, y_lv - 30, (f"T1-T{net['trv']['count']}\n{net['trv']['count']} x {net['trv']['row']['Sn_kVA']} kVA"
                  if net.get("vil_team") else f"T1\n{k['Village transformers'].replace('1 x ', '')}"),
                  "village", self.F_XS, INK2, "ne")
        self._load(X(0.25), y_lv, "village")
        self._txt(X(0.25), y_lv + 14, f"{k['Village peak (kW)']:.0f} kW", "village")
        if S.get("ev_village"):
            self.create_line(X(0.31), y_lv, X(0.31), y_lv + 8, fill=INK, width=1.4, tags="village")
            self.create_rectangle(X(0.31) - 9, y_lv + 8, X(0.31) + 9, y_lv + 20, outline=INK, fill="#e2efda", tags="village")
            self._txt(X(0.31), y_lv + 9, "EV", "village", ("Helvetica", 7, "bold"), INK)
        c = run["ev"]["best"]["case"]
        plants = []
        if c.get("pv"):
            plants.append(("PV", f"{c['pv'] / 1000:.0f} MWp" if c["pv"] >= 10000 else f"{c['pv']:.0f} kWp", C_PV))
        if c.get("hydro"):
            plants.append(("G", f"hydro {run['ev']['hydro']['Pr']:.0f} kW", C_HY))
        if c.get("bio"):
            plants.append(("G", f"biogas {c['bio']:.0f} kW", C_BIO))
        if c.get("bat"):
            plants.append(("B", f"bat {c['bat'] / 1000:.0f} MWh" if c["bat"] >= 10000 else f"bat {c['bat']:.0f} kWh", C_BAT))
        plants = plants[:4]
        # plants sit between the village transformer and L2 (x = 0.505), spaced to fit
        step = min(0.05, 0.10 / max(len(plants) - 1, 1))
        for j, (sym, lab, colr) in enumerate(plants):
            xp = X(0.35 + step * j)
            dy = 26 if j % 2 else 0         # stagger labels: no overlap on a narrow scheme
            self.create_line(xp, y_mv, xp, y_lv - 34, fill=INK, width=1.4, tags="village")
            self._tr(xp, y_lv - 24, "village")
            self.create_line(xp, y_lv - 14, xp, y_lv - 6, fill=INK, width=1.4, tags="village")
            self.create_oval(xp - 9, y_lv - 6, xp + 9, y_lv + 12, outline=INK, width=1.4, fill=colr, tags="village")
            self._txt(xp, y_lv - 2, sym if sym != "PV" else "PV", "village", ("Helvetica", 7, "bold"), INK)
            self._txt(xp, y_lv + 15 + dy, lab.replace(" ", "\n", 1), "village")
        if not plants:
            self._txt(X(0.41), y_lv - 10, "no local\ngeneration", "village", self.F_XS, MUTED)

        # L1 and ski resort
        self._line((x2, y_mv, X(0.66), y_mv), "L1", run, f"L1 {net['L1']['name']}, {p['geo.L1_len']:g} km",
                   (X(0.59), y_mv - 4))
        s1, s2 = X(0.66), X(0.97)
        self._bus(s1, s2, y_mv)
        self._title(X(0.80), y_mv - 6, "Ski 20 kV", "ski", run)
        xt2 = X(0.72)
        self.create_line(xt2, y_mv, xt2, y_lv - 34, fill=INK, width=1.4, tags="ski")
        self._tr(xt2, y_lv - 24, "ski")
        self.create_line(xt2, y_lv - 14, xt2, y_lv, fill=INK, width=1.4, tags="ski")
        self._txt(xt2 + 10, y_lv - 30, f"T2\n{k['T2 ski']}", "ski", self.F_XS, INK2, "nw")
        self._bus(X(0.67), X(0.97), y_lv, 3)
        h = net.get("harm")
        xm = X(0.79)
        if h:
            self.create_line(xm, y_lv, xm, y_lv + 6, fill=INK, width=1.4, tags="ski")
            self.create_rectangle(xm - 12, y_lv + 6, xm + 12, y_lv + 18, outline=INK, fill=CARD, tags="ski")
            self._txt(xm, y_lv + 7, "VFD", "ski", ("Helvetica", 7, "bold"), INK)
            self.create_line(xm, y_lv + 18, xm, y_lv + 22, fill=INK, width=1.4, tags="ski")
            self._sym(xm, y_lv + 30, "M", "ski")
            self._txt(xm, y_lv + 40, f"lift 2\n{h['motor']['P_kW']} kW", "ski")
            if h["Q_filter"]:
                xf = X(0.87)
                self.create_line(xf, y_lv, xf, y_lv + 10, fill=INK, width=1.4, tags="ski")
                self._cap(xf, y_lv + 10, "ski")
                self._txt(xf, y_lv + 18, f"filter\n{h['Q_filter']:.0f} kvar", "ski")
        else:
            self.create_line(xm, y_lv, xm, y_lv + 22, fill=INK, width=1.4, tags="ski")
            self._sym(xm, y_lv + 30, "M", "ski")
            self._txt(xm, y_lv + 40, "lift 2\nslip-ring", "ski")
        self.create_line(X(0.69), y_lv, X(0.69), y_lv + 8, fill=INK, width=1.4, tags="ski")
        self._sym(X(0.69), y_lv + 16, "M", "ski")
        self._txt(X(0.69), y_lv + 26, "lift 1", "ski")
        self._load(X(0.94), y_lv, "ski")
        self._txt(X(0.94), y_lv + 14, f"{k['Ski peak (kW)']:.0f} kW", "ski")

        # eco-district
        e = run.get("eco")
        if S.get("eco") and e:
            from .ui_map import eco_variant
            v = eco_variant(run)
            b = e[v]["best"]
            lab = "in Full RES" if e.get("merged") else b["label"].replace(" + ", ", ")
            if v == "grid" and "L2" in net:
                xl = X(0.505)
                self._line((xl, y_mv, xl, y_eco, X(0.56), y_eco), "L2", run,
                           f"L2 {p['geo.L2_len']:g} km", (xl - 4, y_eco - 4), "se")
                self._bus(X(0.56), X(0.70), y_eco)
                tr = net["eco_conn"]["tr"]["row"]["Sn_kVA"]
                xe = X(0.72)
                self.create_line(X(0.70), y_eco, xe, y_eco, fill=INK, width=1.4, tags="eco")
                self.create_oval(xe, y_eco - 6, xe + 12, y_eco + 6, outline=INK, width=1.4, fill=CARD, tags="eco")
                self.create_oval(xe + 8, y_eco - 6, xe + 20, y_eco + 6, outline=INK, width=1.4, fill=CARD, tags="eco")
                self._title(X(0.56), y_eco - 6, "Eco 20 kV", "eco", run)
                self._txt(xe + 26, y_eco - 14, f"T3 {tr} kVA\n{lab}", "eco", self.F_XS, INK2, "nw")
            else:
                self.create_rectangle(X(0.50), y_eco - 24, X(0.98), y_eco + 20, outline=INK2, dash=(4, 3),
                                      fill=CARD, tags="eco")
                self._title(X(0.515), y_eco - 4, "Eco-district (isolated microgrid)", "eco", run, "sw")
                self._txt(X(0.515), y_eco - 1, lab, "eco", self.F_XS, INK2, "nw")
        else:
            self._txt(X(0.56), y_eco, "eco-district: not built in this year", "", self.F_XS, MUTED, "w")
        self._txt(X(0.02), H - 6, "click a block for details", "", ("Helvetica", 8), MUTED, "sw")
        for n in ("source", "village", "ski", "eco", "L0", "L1", "L2"):
            self.tag_bind(n, "<Button-1>", lambda ev, n=n: self.page.open(n))
            self.tag_bind(n, "<Enter>", lambda ev: self.configure(cursor="hand2"))
            self.tag_bind(n, "<Leave>", lambda ev: self.configure(cursor=""))


class DashboardPage:
    def __init__(self, parent, app):
        self.app = app
        self.frame = tk.Frame(parent, background=SURF)
        bar = tk.Frame(self.frame, background=SURF)
        bar.pack(fill="x", padx=10, pady=(8, 4))
        self.title = tk.Label(bar, text="Dashboard", background=SURF, foreground=INK,
                              font=("Helvetica", 16, "bold"))
        self.title.pack(side="left")
        self.run_var = tk.StringVar()
        self.run_cb = ttk.Combobox(bar, textvariable=self.run_var, width=24, state="readonly")
        self.run_cb.pack(side="right")
        self.run_cb.bind("<<ComboboxSelected>>", lambda e: self.draw())
        tk.Label(bar, text="run:", background=SURF, foreground=INK2).pack(side="right", padx=4)
        top = tk.Frame(self.frame, background=SURF)
        top.pack(fill="x", padx=10)
        self.scheme = SystemScheme(top, self)
        self.scheme.grid(row=0, column=0, rowspan=2, sticky="nsew", padx=4, pady=4)
        self.tiles = []
        for k in range(8):
            t = Tile(top)
            t.grid(row=k // 4, column=1 + k % 4, sticky="nsew", padx=4, pady=4)
            top.columnconfigure(1 + k % 4, weight=1, uniform="t")
            self.tiles.append(t)
        top.rowconfigure(0, weight=1)
        top.rowconfigure(1, weight=1)
        self.plot = Plot(self.frame, 12, 6.2, toolbar=False)
        self.plot.pack(fill="both", expand=True, padx=10, pady=(4, 10))
        self.plot.fig.set_facecolor(SURF)

    # ------------------------------------------------------------------
    def refresh(self):
        runs = self.app.runs
        labels = [f"{r['label']}  ({r['time']})" for r in runs]
        self.run_cb["values"] = labels
        cur = self.app.current
        if cur in runs:
            self.run_var.set(labels[runs.index(cur)])
        elif labels:
            self.run_var.set(labels[-1])
        self.draw()

    def run(self):
        runs = self.app.runs
        vals = list(self.run_cb["values"])
        if self.run_var.get() in vals:
            return runs[vals.index(self.run_var.get())]
        return self.app.current

    def open(self, node):
        from .ui_nodes import NodeWindow
        if self.run():
            NodeWindow(self.app, node)

    def draw(self):
        r = self.run()
        self.scheme.draw(r)
        fig = self.plot.fig
        fig.clear()
        if not r:
            self.title.configure(text="Dashboard  -  press Calculate")
            for t in self.tiles:
                t.set("", "-")
            self.plot.draw()
            return
        y = r["setup"]["year"]
        self.title.configure(text=f"Dashboard  -  {r['label']}   {YEARS.get(y, {}).get('title', '')}")
        self.fill_tiles(r)
        axs = fig.subplots(2, 3)
        self.ch_monthly(axs[0][0], r)
        self.ch_days(axs[0][1], r)
        self.ch_npc(axs[0][2], r)
        self.ch_margins(axs[1][0], r)
        self.ch_trend(axs[1][1], "Village NPC (EUR)", "Village NPC by run", 1e6, "M EUR")
        self.ch_trend(axs[1][2], "Village renewable (%)", "Renewable share by run", 1, "%")
        for ax in fig.axes:
            ax.set_facecolor(CARD)
            ax.tick_params(colors=INK2, labelsize=8)
            for sp in ax.spines.values():
                sp.set_color(LINE)
            ax.grid(True, axis="y", color=LINE, linewidth=0.6)
            ax.set_axisbelow(True)
        fig.tight_layout(pad=1.2, h_pad=2.8, w_pad=1.6)
        self.plot.canvas.draw_idle()

    # ------------------------------------------------------------------ tiles
    def fill_tiles(self, r):
        k, b, ev = r["kpi"], r["ev"]["best"], r["ev"]
        save = ev["base"]["NPC"] - b["NPC"]
        self.tiles[0].set("Full RES system NPC" if r["setup"].get("off_grid") else "Village + ski system NPC", _money(b["NPC"]),
                          f"{'saves' if save >= 0 else 'costs'} {_money(abs(save))} vs grid only\n{b['label']}")
        off = bool(r["setup"].get("off_grid"))
        self.tiles[1].set("Cost of energy (LCOE)", f"{b['LCOE']:.3f} \u20ac/kWh",
                          f"off-grid, unmet {b['unmet_pct']:.2f} %, curtailed {b['curt'] / 1e6:.1f} GWh" if off else
                          f"EDF {b['tariff']['option']}, subscription {b['P_sub']:.0f} kW")
        nz = b["exp"] >= b["imp"]
        self.tiles[2].set("Renewable share", f"{b['REN']:.1f} %",
                          ("\u2713 net-zero: export \u2265 import over the year" if nz else "\u2717 net-zero not met")
                          if r["setup"].get("net_zero") else f"renewables {b['E_ren'] / 1e3:,.0f} MWh/yr",
                          GOOD if b["REN"] >= 50 else INK)
        self.tiles[3].set("CO2 from grid import", f"{b['co2']:.0f} t/yr",
                          f"import {b['imp'] / 1e3:,.0f} MWh, export {b['exp'] / 1e3:,.0f} MWh")
        self.tiles[4].set("Peak village / ski", f"{k['Village peak (kW)']:.0f} / {k['Ski peak (kW)']:.0f} kW",
                          f"{'TR' if r['net'].get('vil_team') else 'T1'} {k['Village transformers']}, T2 {k['T2 ski']}")
        net = r["net"]
        self.tiles[5].set("Voltage drop vil. / ski", f"{net['dU_village']:.1f} / {net['dU_ski']:.1f} %",
                          f"limit {r['params']['geo.dU_tot_max']:.0f} %, L1 {net['L1']['name']}",
                          GOOD if max(net["dU_village"], net["dU_ski"]) <= r["params"]["geo.dU_tot_max"] else BAD)
        eco = r.get("eco")
        if eco and eco.get("merged"):
            self.tiles[6].set("Eco-district", "in Full RES",
                              f"{eco['share'] * 100:.1f} % of the load, fed by L2\nshare of NPC {_money(eco['grid']['best']['NPC'])}")
        elif eco and eco.get("decision"):
            d = eco["decision"]
            best = eco["grid" if d == "grid" else "iso"]["best"]
            self.tiles[6].set("Eco-district", "grid (L2)" if d == "grid" else "stand-alone",
                              f"NPC {_money(best['NPC'])}, break-even {eco.get('breakeven_km', 0):.1f} km\n{best['label']}")
        elif eco and "iso" in eco:
            self.tiles[6].set("Eco-district", "stand-alone", f"NPC {_money(eco['iso']['best']['NPC'])}")
        else:
            self.tiles[6].set("Eco-district", "not built", "from 2025")
        fails = [x for x in r["fails"] if x["status"] == "FAIL"]
        warns = [x for x in r["fails"] if x["status"] != "FAIL"]
        nf = len(fails)
        sub = ("fails: " + ", ".join(x["title"] for x in fails[:2]) + ("..." if nf > 2 else "")) if nf else (
            "\u26a0 " + "; ".join(x["title"] for x in warns[:2]) if warns else "all limits respected")
        self.tiles[7].set("Design checks", ("\u2717 " if nf else "\u26a0 " if warns else "\u2713 ")
                          + f"{r['n_checks'] - nf} / {r['n_checks']} pass", sub,
                          BAD if nf else WARN if warns else GOOD)

    # ------------------------------------------------------------------ charts
    def _parts(self, r):
        ev = r["ev"]
        b, res, load = ev["best"], ev["res"], ev["load"]
        c, d = b["case"], b["d"]
        pv = c.get("pv", 0) * res["pv"]
        hy = res["hydro"].get(c.get("hydro"))
        hyd = hy["hourly"] if hy else np.zeros_like(load)
        gen = b["gen"]
        used = np.minimum(gen, load)
        with np.errstate(divide="ignore", invalid="ignore"):
            fpv = np.where(gen > 0, pv / gen, 0)
        return load, [("PV", used * fpv, C_PV), ("hydro", used * (1 - fpv), C_HY),
                      ("biogas", d["bio"], C_BIO), ("battery", d["dis"], C_BAT), ("grid import", d["imp"], C_GRID)], pv, hyd

    def ch_monthly(self, ax, r):
        load, parts, _, _ = self._parts(r)
        x = np.arange(12)
        bottom = np.zeros(12)
        for nm, v, col in parts:
            m = monthly(v) / 1e3
            if m.sum() <= 0:
                continue
            ax.bar(x, m, bottom=bottom, color=col, width=0.72, label=nm, edgecolor=CARD, linewidth=1)
            bottom += m
        ax.plot(x, monthly(load) / 1e3, "_", color=INK, markersize=14, markeredgewidth=2, label="load")
        ax.set_xticks(x, MONTHS)
        ax.set_ylabel("MWh", color=INK2, fontsize=8)
        ax.set_title("Monthly supply of the load", fontsize=10, color=INK, loc="left")
        ax.legend(fontsize=7, ncol=5, frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.1))

    def ch_days(self, ax, r):
        load, parts, pv, hyd = self._parts(r)
        ren = pv + hyd
        L = load.reshape(365, 24)
        R = ren.reshape(365, 24)
        h = np.arange(24)
        for (a, z), ls, nm in (((0, 31), "-", "Jan"), ((181, 212), "--", "Jul")):
            ax.plot(h, L[a:z].mean(0), ls, color=INK, lw=1.6, label=f"load {nm}")
            ax.plot(h, R[a:z].mean(0), ls, color=C_MAIN, lw=1.6, label=f"PV + hydro {nm}")
        ax.set_xlim(0, 23)
        ax.set_xticks([0, 6, 12, 18, 23])
        ax.set_ylabel("kW", color=INK2, fontsize=8)
        ax.set_title("Average day: load vs local generation", fontsize=10, color=INK, loc="left")
        ax.legend(fontsize=7, ncol=4, frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.1))

    def ch_npc(self, ax, r):
        comps = r["ev"]["best"]["comps"]
        items = sorted(((k, v[0]) for k, v in comps.items()), key=lambda kv: kv[1])
        names = [k for k, _ in items]
        vals = [v / 1e6 for _, v in items]
        ax.barh(names, vals, color=C_MAIN, height=0.6)
        for i, v in enumerate(vals):
            ax.text(v, i, f"  {v:.2f}", va="center", fontsize=8, color=INK)
        ax.set_xlabel("M EUR over the project life", color=INK2, fontsize=8)
        ax.set_title("NPC breakdown of the chosen system", fontsize=10, color=INK, loc="left")
        ax.grid(False)
        ax.set_xlim(0, max(vals + [0.01]) * 1.25)

    def ch_margins(self, ax, r):
        p, net = r["params"], r["net"]
        rows = [("dU village", net["dU_village"], p["geo.dU_tot_max"], "%"),
                ("dU ski", net["dU_ski"], p["geo.dU_tot_max"], "%"),
                ("T1 loading" if not net.get("vil_team") else "worst TR loading", net["trv"]["loading"] * 100,
                 p["geo.tr_max_load"], "%"),
                ("T2 loading", net["ski_trs"][0][1]["loading"] * 100, p["geo.tr_max_load"], "%"),
                ("L1 current", net["L1"]["I_des"], net["L1"]["Imax"], "A"),
                ("LV feeder dU" if not net.get("vil_team") else "LV dU (worst)", net["feeder"]["cable"]["dU"],
                 p["lvf.dU_max"], "%")]
        h = net.get("harm")
        if h:
            rows.append(("THDv ski", h["thd_v1"], 8.0, "%"))
        rows = rows[::-1]
        pct = [v / lim * 100 for _, v, lim, _ in rows]
        cols = [GOOD if q <= 80 else WARN if q <= 100 else BAD for q in pct]
        ax.barh([n for n, *_ in rows], pct, color=cols, height=0.6)
        for i, ((n, v, lim, u), q) in enumerate(zip(rows, pct)):
            mark = "✓" if q <= 100 else "✗"
            ax.text(q, i, f"  {mark} {v:.1f} / {lim:g} {u}", va="center", fontsize=7.5, color=INK)
        ax.axvline(100, color=BAD, lw=1, ls="--")
        ax.set_xlim(0, max(pct + [100]) * 1.55)
        ax.set_xlabel("% of the limit (green < 80 %, amber < 100 %)", color=INK2, fontsize=8)
        ax.set_title("Network margins", fontsize=10, color=INK, loc="left")
        ax.grid(False)

    def ch_trend(self, ax, key, title, scale, unit):
        runs = [x for x in self.app.runs if isinstance(x["kpi"].get(key), (int, float))]
        ax.set_title(title, fontsize=10, color=INK, loc="left")
        if not runs:
            return
        vals = [x["kpi"][key] / scale for x in runs]
        d = direction(key)
        b = (max if d > 0 else min)(vals) if len(set(vals)) > 1 else None
        cur = self.run()
        cols = [C_MAIN if (b is None or v == b) else C_DIM for v in vals]
        labels = [x["label"].replace("  ", "\n", 1).replace(y, y[2:]) if "-" in (y := x["setup"]["year"])
                  else x["label"].replace("  ", "\n", 1) for x in runs]          # 2025-grid -> 25-grid
        bars = ax.bar(range(len(vals)), vals, color=cols, width=0.62)
        for i, (x, v) in enumerate(zip(runs, vals)):
            ax.text(i, v, ("★ " if v == b else "") + (f"{v:.2f}" if scale > 1 else f"{v:.1f}"),
                    ha="center", va="bottom", fontsize=7.5, color=INK,
                    fontweight="bold" if x is cur else "normal")
            if x is cur:
                bars[i].set_edgecolor(INK)
                bars[i].set_linewidth(1.2)
        ax.set_xticks(range(len(vals)), labels, fontsize=7)
        ax.set_ylabel(unit, color=INK2, fontsize=8)
        ax.set_ylim(0, max(vals) * 1.2 if max(vals) > 0 else 1)
        ax.set_xlim(-0.6, max(len(vals), 4) - 0.4)
