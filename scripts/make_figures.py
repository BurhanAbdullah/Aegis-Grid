"""Regenerate every manuscript figure (600 dpi PNG + vector PDF) and its source CSV
from the committed run directories. No number is typed in by hand: each panel
reads results/raw/<EXP>/run_*/ (the run used is printed and written to
figures/FIGURE_SOURCES.csv)."""
import glob, json, os, sys
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OUT = os.environ.get("FIGURES_OUT", os.path.join(ROOT, "figures"))
# simple, print-safe colours: blue, red, green, orange (plus grey and black)
C = ["#1f5fbf", "#d62728", "#2ca02c", "#ff8c00", "#7b3fbf", "#000000", "#555555", "#8c564b"]
INK, MUTED = "#000000", "#444444"
# every figure is drawn on a canvas K times the printed column size, so that all text is
# Times New Roman 20 pt in the figure file (about 8 pt once scaled to the text width)
K, FS = 2.5, 20
plt.rcParams.update({"font.family": ["Times New Roman", "STIXGeneral"], "mathtext.fontset": "stix", "font.size": FS,
                     "axes.titlesize": FS, "axes.labelsize": FS, "xtick.labelsize": FS, "ytick.labelsize": FS,
                     "legend.fontsize": FS, "axes.edgecolor": INK, "axes.labelcolor": INK, "axes.linewidth": 0.8 * K,
                     "xtick.color": INK, "ytick.color": INK, "xtick.major.size": 3.5 * K, "ytick.major.size": 3.5 * K,
                     "xtick.minor.size": 2 * K, "ytick.minor.size": 2 * K, "xtick.major.width": 0.8 * K,
                     "ytick.major.width": 0.8 * K, "xtick.minor.width": 0.6 * K, "ytick.minor.width": 0.6 * K,
                     "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": "#e3e3e3",
                     "grid.linewidth": 0.6 * K, "lines.linewidth": 1.6 * K, "lines.markersize": 4 * K,
                     "legend.frameon": False, "savefig.dpi": 600, "figure.dpi": 100, "pdf.fonttype": 42})
SOURCES = []


def run(exp, prefer=None):
    def usable(d):
        p = os.path.join(d, "status.json")
        if not os.path.exists(p):
            return False                                   # run in progress
        st = json.load(open(p))
        return st["status"] == "COMPLETED" and "SUPERSEDED" not in st.get("note", "")
    runs = sorted(d for d in glob.glob(os.path.join(ROOT, "results", "raw", exp, "run_*")) if usable(d))
    if prefer:
        runs = [r for r in runs if prefer in r] or runs
    if not runs:
        raise SystemExit(f"no completed run for {exp}")
    return runs[-1]


def save(fig, name, df, src):
    os.makedirs(OUT, exist_ok=True)
    fig.savefig(os.path.join(OUT, name + ".png"), dpi=600, bbox_inches="tight")
    fig.savefig(os.path.join(OUT, name + ".pdf"), bbox_inches="tight")
    df.to_csv(os.path.join(OUT, name + ".csv"), index=False)
    plt.close(fig)
    for s in src:
        SOURCES.append({"figure": name, "source_run": os.path.relpath(s, ROOT)})
    print(name, "<-", [os.path.relpath(s, ROOT) for s in src])


def fig_reliability():
    r = run("EXP-003"); d = pd.read_csv(os.path.join(r, "delivery_montecarlo.csv"))
    fig, ax = plt.subplots(1, 2, figsize=(7.0 * K, 2.6 * K), sharey=True)
    b = d[d.model == "bernoulli"]
    for i, (k, n) in enumerate([(5, 5), (10, 10), (20, 20), (5, 7), (10, 15), (20, 28)]):
        s = b[(b.k == k) & (b.n == n)].sort_values("mean_loss")
        ax[0].errorbar(s.mean_loss * 100, s.p_delivery, yerr=[s.p_delivery - s.ci95_lo, s.ci95_hi - s.p_delivery],
                       color=C[i % 3], ls="-" if k == n else "--", marker="o" if k == n else "s", ms=3 * K, capsize=0,
                       label=f"k={k}, n={n}", elinewidth=0.8 * K)
    ax[0].set_xlabel("Packet loss rate (%)"); ax[0].set_ylabel("P(message delivered)")
    ax[0].set_title("(a) Independent (Bernoulli) loss", fontsize=FS, loc="left")
    g = d[(d.model == "gilbert") & (d.mean_burst == 5)]
    for i, (k, n) in enumerate([(5, 5), (10, 10), (20, 20), (5, 7), (10, 15), (20, 28)]):
        s = g[(g.k == k) & (g.n == n)].sort_values("mean_loss")
        ax[1].errorbar(s.mean_loss * 100, s.p_delivery, yerr=[s.p_delivery - s.ci95_lo, s.ci95_hi - s.p_delivery],
                       color=C[i % 3], ls="-" if k == n else "--", marker="o" if k == n else "s", ms=3 * K, capsize=0)
    ax[1].set_xlabel("Mean packet loss rate (%)")
    ax[1].set_title("(b) Gilbert burst loss, mean burst 5 packets", fontsize=FS, loc="left")
    # annotate the 10 % operating point quoted in the text (k = n = 5 versus RS(5, 7))
    p55 = b[(b.k == 5) & (b.n == 5) & np.isclose(b.mean_loss, 0.10)].p_delivery.iloc[0]
    p57 = b[(b.k == 5) & (b.n == 7) & np.isclose(b.mean_loss, 0.10)].p_delivery.iloc[0]
    ax[0].axvline(10, color=MUTED, ls=":", lw=0.8 * K)
    ax[0].annotate(f"{p55:.3f}", (10, p55), xytext=(6 * K, -2 * K), textcoords="offset points", fontsize=FS, color=INK)
    ax[0].annotate(f"{p57:.3f}", (10, p57), xytext=(-24 * K, -12 * K), textcoords="offset points", fontsize=FS, color=INK)
    fig.text(0.5, -0.13, "solid lines: k = n, every fragment is needed;  dashed lines: RS(k, n) erasure code, any k of the n fragments suffice",
             ha="center", fontsize=FS, color=MUTED)
    fig.tight_layout()
    h, l = ax[0].get_legend_handles_labels()
    l = [x.replace("k=5, n=5", "k = n = 5").replace("k=10, n=10", "k = n = 10").replace("k=20, n=20", "k = n = 20")
          .replace("k=5, n=7", "RS(5, 7)").replace("k=10, n=15", "RS(10, 15)").replace("k=20, n=28", "RS(20, 28)") for x in l]
    fig.legend(h, l, loc="upper center", ncol=6, fontsize=FS, bbox_to_anchor=(0.5, 0.0))
    save(fig, "Fig5_delivery_vs_loss", pd.concat([b, g]), [r])


def fig_partial_capture():
    r = run("EXP-004"); d = pd.read_csv(os.path.join(r, "partial_capture.csv"))
    d["label"] = d.apply(lambda x: ("Legacy XOR, " if x.scheme.startswith("legacy") else "AONT + RS, ")
                         + (f"N = {x.n}" if x.scheme.startswith("legacy") else (f"k = n = {x.k}" if x.k == x.n else f"RS({x.k}, {x.n})")), axis=1)
    fig, ax = plt.subplots(figsize=(3.5 * K, 2.6 * K))
    y = np.arange(len(d))
    legacy = [s.startswith("legacy") for s in d.scheme]
    v = d.mean_fraction_bytes_recovered * 100
    ax.barh(y, v, color=[C[1] if g else C[0] for g in legacy], height=0.62, zorder=2)
    for yi, val in zip(y, v):
        ax.text(val + 1.5, yi, f"{val:.1f} %" if val >= 1 else f"{val:.2f} %", va="center", fontsize=FS, color=INK)
    ax.set_title("random guessing recovers 0.39 % of bytes", fontsize=FS, color=MUTED, loc="right")
    ax.set_yticks(y); ax.set_yticklabels(d.label, fontsize=FS); ax.invert_yaxis()
    ax.grid(axis="y", visible=False); ax.set_xlim(0, 112)
    ax.set_xlabel("Plaintext bytes recovered from all fragments but one (%)", fontsize=FS)
    fig.tight_layout(); save(fig, "Fig6_partial_capture", d.drop(columns="label"), [r])


def fig_protocols():
    r = run("EXP-009", prefer=os.environ.get("EXP009_RUN")); d = pd.read_csv(os.path.join(r, "summary.csv"))
    fig, ax = plt.subplots(1, 2, figsize=(7.0 * K, 4.6 * K), sharey=True)
    y = np.arange(len(d))
    col = [C[0] if c.startswith("AGP") else (C[2] if c.startswith("IEC") else C[1]) for c in d.configuration]
    for a in ax:
        a.set_axisbelow(True)
    hs = d.handshake_wall_ms_median
    ax[0].barh(y, hs.fillna(0), color=col, height=0.6)
    ax[0].errorbar(d.handshake_wall_ms_p99, y, fmt="|", color=INK, ms=6 * K)
    for yi, (m, b, q) in enumerate(zip(hs, d.handshake_bytes_total, d.handshake_wall_ms_p99)):
        # label to the right of the 99th-percentile tick so the two never overlap
        ax[0].text(max(m if pd.notna(m) else 0, q if pd.notna(q) else 0) + 0.3, yi, f"{b / 1e3:.1f} kB" if pd.notna(b) else "no handshake (pre-shared key)",
                   va="center", fontsize=FS, color=MUTED)
    ax[0].set_yticks(y); ax[0].set_yticklabels([c.replace(", ", "\n", 1) for c in d.configuration], fontsize=FS)
    ax[0].invert_yaxis(); ax[0].set_xlabel("Time (ms)"); ax[0].set_xlim(0, 1.3 * np.nanmax(d.handshake_wall_ms_p99))
    ax[0].set_title("(a) handshake time; label = bytes", loc="left", fontsize=FS)
    ax[1].barh(y, d.oneway_us_median, color=col, height=0.6)
    ax[1].errorbar(d.oneway_us_p99, y, fmt="|", color=INK, ms=6 * K)
    ax[1].set_xlabel("Time (µs)")
    ax[1].set_title("(b) one-way latency, 96-byte message", loc="left", fontsize=FS)
    from matplotlib.patches import Patch
    from matplotlib.lines import Line2D
    fig.legend([Patch(color=C[1]), Patch(color=C[0]), Patch(color=C[2]), Patch(color="#bbbbbb"),
                Line2D([], [], marker="|", ls="", color=INK, ms=7 * K)],
               ["TLS 1.3", "AGP/1 (this paper)", "HMAC (IEC 62351-6 style)", "bar = median", "99th percentile"],
               loc="upper center", ncol=5, fontsize=FS, bbox_to_anchor=(0.6, 0.0))
    fig.tight_layout(); save(fig, "Fig11_protocol_baselines", d, [r])


def fig_cap():
    r = run("EXP-007"); d = pd.read_csv(os.path.join(r, "summary.csv")); sw = pd.read_csv(os.path.join(r, "theta_sweep_cap.csv"))
    fams = ["A1_burst_jamming", "A2_iid_drop", "A3_delay_injection", "A4_slow_ramp", "A5_pulsed", "A6_injection_flood"]
    short = ["A1 burst", "A2 i.i.d.", "A3 delay", "A4 ramp", "A5 pulsed", "A6 inject"]
    var = ["CAP", "EWMA", "CUSUM", "Shewhart", "static_n=7", "static_n=10"]
    fig, ax = plt.subplots(1, 3, figsize=(7.0 * K, 2.5 * K))
    w = 0.13
    mk = ["o", "s", "^", "D", "x", "+"]
    col9 = [C[0], C[1], C[2], C[3], MUTED, INK]
    for i, v in enumerate(var):
        s = d[d.variant == v].set_index("family")
        ax[0].scatter(np.arange(6) + (i - 2.5) * w, [s.loc[f, "delivery_under_attack"] for f in fams], s=12 * K ** 2,
                      marker=mk[i], color=col9[i], label=v.replace("static_n=", "static n = "), zorder=3, linewidths=0.9 * K)
    ax[0].set_xticks(range(6)); ax[0].set_xticklabels(short, rotation=40, fontsize=FS); ax[0].set_ylim(0.75, 1.01)
    ax[0].set_ylabel("Delivery during attack"); ax[0].set_title("(a) delivery per attack family", loc="left", fontsize=FS)
    for i, v in enumerate(var[:4]):
        s = d[d.variant == v].set_index("family")
        ax[1].scatter([s.loc["benign", "false_onsets_per_1000"]], [s.loc["A4_slow_ramp", "delay_mean"]], color=col9[i], marker=mk[i], s=22 * K ** 2, zorder=3)
        ax[1].annotate(v, (s.loc["benign", "false_onsets_per_1000"], s.loc["A4_slow_ramp", "delay_mean"]), fontsize=FS,
                       xytext=(4 * K, 2 * K), textcoords="offset points")
    ax[1].set_xlabel("False adaptations per 1000 benign epochs"); ax[1].set_ylabel("Mean detection delay,\nslow ramp (epochs)")
    ax[1].set_title("(b) lower left is better", loc="left", fontsize=FS); ax[1].margins(x=0.25, y=0.2)
    ax[2].plot(sw.theta, sw.false_onsets_per_1000_benign, color=C[0], marker="o", ms=3 * K, label="false adaptations /1000")
    ax[2].set_xscale("log"); ax[2].set_xlabel("CAP threshold θ"); ax[2].set_ylabel("False adaptations per 1000\nbenign epochs")
    cal = pd.read_csv(os.path.join(r, "calibration.csv")).set_index("variant").loc["CAP", "theta"]
    ax[2].axvline(cal, color=MUTED, ls=":", lw=1 * K); ax[2].text(cal * 1.1, ax[2].get_ylim()[1] * 0.8, f"calibrated θ={cal:.2f}", fontsize=FS, color=MUTED)
    ax[2].set_title("(c) CAP threshold sweep", loc="left", fontsize=FS)
    fig.tight_layout()
    h, l = ax[0].get_legend_handles_labels(); fig.legend(h, l, loc="upper center", ncol=6, fontsize=FS, bbox_to_anchor=(0.5, 0.0))
    save(fig, "Fig9_cap_vs_baselines", d, [r])


def fig_traffic():
    r6 = run("EXP-006"); runs = [r6]
    R = pd.read_csv(os.path.join(r6, "classifier_test_results.csv")); R["source"] = "EXP-006"
    ov = pd.read_csv(os.path.join(r6, "bandwidth_overhead.csv"))
    try:
        r11 = run("EXP-011"); R11 = pd.read_csv(os.path.join(r11, "classifier_test_results.csv")); R11["source"] = "EXP-011"
        R11 = R11[R11.condition.str.endswith("decoupled") | (R11.condition == "shaped_2ms")]
        R11["condition"] = R11.condition.where(R11.condition != "shaped_2ms", "shaped_2ms (repeat)")
        R = pd.concat([R, R11]); runs.append(r11)
    except SystemExit:
        pass
    B = R[R.task == "binary"]
    conds = list(dict.fromkeys(B.condition))
    models = ["logreg", "knn", "random_forest", "hist_gbdt"]
    fig, ax = plt.subplots(1, 2, figsize=(7.0 * K, 2.7 * K), gridspec_kw={"width_ratios": [2.2, 1]})
    w = 0.2
    for i, m in enumerate(models):
        s = B[B.model == m].set_index("condition").reindex(conds)
        ax[0].errorbar(np.arange(len(conds)) + (i - 1.5) * w, s.roc_auc, yerr=[s.roc_auc - s.roc_auc_ci_lo, s.roc_auc_ci_hi - s.roc_auc],
                       fmt="o", ms=3.5 * K, color=C[i], label=m.replace("_", " "), elinewidth=1 * K)
    ax[0].axhline(0.5, color=MUTED, ls=":", lw=1 * K); ax[0].text(-0.4, 0.51, "chance", fontsize=FS, color=MUTED, ha="left")
    lab = {"unshaped": "unshaped", "padded": "padded", "shaped_2ms": "shaped\n2 ms", "shaped_1ms": "shaped\n1 ms",
           "shaped_2ms (repeat)": "shaped 2 ms\nrepeat*", "shaped_2ms_decoupled": "decoupled\n2 ms*", "shaped_1ms_decoupled": "decoupled\n1 ms*"}
    ax[0].set_xticks(range(len(conds))); ax[0].set_xticklabels([lab.get(c, c) for c in conds], fontsize=FS)
    if len(runs) > 1:
        ax[0].text(0.99, -0.22, "* EXP-011 (new sessions)", transform=ax[0].transAxes, ha="right", fontsize=FS, color=MUTED)
    ax[0].set_ylim(0.4, 1.02); ax[0].set_ylabel("Test ROC-AUC (steady vs active)\n95 % session-bootstrap CI")
    ax[0].legend(fontsize=FS, ncol=2, loc="upper right"); ax[0].set_title("(a)", loc="left", fontsize=FS); ax[1].set_axisbelow(True)
    o = ov.set_index("condition").reindex(["unshaped", "padded", "shaped_2ms", "shaped_1ms"])
    ax[1].bar(range(4), o.wire_bytes_per_s / 1e3, color=[C[1], C[1], C[0], C[0]], width=0.6)
    ax[1].set_xticks(range(4)); ax[1].set_xticklabels(["unshaped", "padded", "shaped\n2 ms", "shaped\n1 ms"], fontsize=FS)
    ax[1].set_ylabel("Wire throughput (kB/s)"); ax[1].set_title("(b)", loc="left", fontsize=FS)
    for i, v in enumerate(o.overhead_vs_unshaped):
        ax[1].text(i, o.wire_bytes_per_s.iloc[i] / 1e3 + 2, f"×{v:.2f}", ha="center", fontsize=FS)
    fig.tight_layout(); save(fig, "Fig7_traffic_attacker", R, runs)


def fig_latency():
    r = run("EXP-005"); m = pd.read_csv(os.path.join(r, "messages.csv.gz"))
    fig, ax = plt.subplots(1, 3, figsize=(7.0 * K, 2.4 * K), sharey=True)
    conds = ["unshaped", "padded", "shaped_2ms", "shaped_1ms"]
    for j, cl in enumerate(["event", "command", "telemetry"]):
        for i, c in enumerate(conds):
            x = np.sort(m[(m["class"] == cl) & (m.condition == c) & m.delivered].latency_ms.values)
            n = ((m["class"] == cl) & (m.condition == c)).sum()
            ax[j].step(x, np.arange(1, len(x) + 1) / n, where="post", color=C[i], label=c.replace("_", " "))
        dl = m[m["class"] == cl].deadline_ms.iloc[0]
        ax[j].axvline(dl, color=MUTED, ls=":", lw=1 * K); ax[j].set_xscale("log")
        ax[j].set_title(f"({'abc'[j]}) {cl}, deadline {dl:g} ms", loc="left", fontsize=FS)
        ax[j].set_xlabel("End-to-end latency (ms)")
    ax[0].set_ylabel("Fraction of messages\ndelivered by latency")
    fig.tight_layout(); h, l = ax[0].get_legend_handles_labels()
    fig.legend(h, l, loc="upper center", ncol=4, fontsize=FS, bbox_to_anchor=(0.5, 0.0))
    summ = m.groupby(["condition", "class"]).agg(delivered=("delivered", "mean"), p50=("latency_ms", "median"),
                                                 p99=("latency_ms", lambda x: x.quantile(.99))).reset_index()
    save(fig, "Fig8_latency_by_class", summ, [r])


def fig_agc():
    r = run("EXP-008"); t = pd.read_csv(os.path.join(r, "timeseries.csv.gz")); cfg = json.load(open(os.path.join(r, "config.json")))
    f0 = cfg["limits_ASSUMPTION"]["f_nominal_hz"]; band = cfg["limits_ASSUMPTION"]["steady_state_band_hz"]
    fig, ax = plt.subplots(1, 2, figsize=(7.0 * K, 3.3 * K), sharey=False)
    for i, sc in enumerate(["no_attack", "drop_60s", "drop_120s", "drop_240s"]):
        s = t[(t.scenario == sc) & (t.receiver == "secure_failsecure")]
        ax[0].plot(s.t_s, s.f_hz - f0, color=C[i], label=sc.replace("_", " "))
    a0 = cfg["attack_start_s"]
    try:                                                   # EXP-012: same 240 s outage with anti-windup
        r12 = run("EXP-012"); t12 = pd.read_csv(os.path.join(r12, "timeseries.csv.gz"))
        s = t12[(t12.scenario == "drop_240s") & (t12.receiver == "secure_failsecure")]
        ax[0].plot(s.t_s, s.f_hz - f0, color=C[3], ls="--", label="drop 240s, anti-windup (EXP-012)")
    except SystemExit:
        r12 = None
    ax[0].axvspan(a0, a0 + 240, color="#f3f2ee", zorder=0)
    for y in (-band, band):
        ax[0].axhline(y, color=MUTED, ls=":", lw=1 * K)
    ax[0].text(5, -band - 0.03, "±0.2 Hz band (assumed)", fontsize=FS, color=MUTED, ha="left", va="top")
    summ = pd.read_csv(os.path.join(r, "summary.csv"))
    fv = summ[(summ.scenario == "drop_240s") & (summ.receiver == "secure_failsecure")].first_ss_violation_after_attack_start_s
    if len(fv) and pd.notna(fv.iloc[0]):
        tv = a0 + float(fv.iloc[0])
        ax[0].plot([tv], [-band], marker="v", color=INK, ms=4 * K, zorder=4)
        ax[0].annotate(f"band left {float(fv.iloc[0]):g} s\nafter commands stopped", (tv, -band), xytext=(120, 0.42),
                       textcoords="data", fontsize=FS, color=INK, arrowprops=dict(arrowstyle="-", color=INK, lw=0.6 * K))
    ax[0].set_xlabel("Time (s)"); ax[0].set_ylabel("Frequency deviation (Hz)")
    ax[0].set_title("(a) AGC commands dropped; U_safe = hold", loc="left", fontsize=FS)
    ax[0].legend(fontsize=FS, loc="upper center", bbox_to_anchor=(0.5, -0.2), ncol=2)
    for i, (sc, rc, lab) in enumerate([("forge_60s", "insecure_accept_all", "forged, unauthenticated"),
                                       ("forge_60s", "secure_failsecure", "forged, AGP/1 fail-secure"),
                                       ("replay_60s", "insecure_accept_all", "replayed, unauthenticated"),
                                       ("delay_10s_60s", "insecure_accept_all", "10 s stale, unauthenticated")]):
        s = t[(t.scenario == sc) & (t.receiver == rc)]
        ax[1].plot(s.t_s, s.f_hz - f0, color=C[[1, 0, 2, 3][i]], label=lab)
    ax[1].axvspan(a0, a0 + 60, color="#f3f2ee", zorder=0)
    ax[1].text(415, -0.42, "shaded: attack 60–120 s", fontsize=FS, color=MUTED, ha="right")
    for y in (-band, band):
        ax[1].axhline(y, color=MUTED, ls=":", lw=1 * K)
    ax[1].set_xlabel("Time (s)"); ax[1].set_title("(b) forged / replayed / delayed commands", loc="left", fontsize=FS)
    ax[1].legend(fontsize=FS, loc="upper center", bbox_to_anchor=(0.5, -0.2), ncol=2)
    fig.tight_layout()
    save(fig, "Fig10_agc_ieee14", pd.read_csv(os.path.join(r, "summary.csv")), [r] + ([r12] if r12 else []))


if __name__ == "__main__":
    which = sys.argv[1:] or [n for n in dir() if n.startswith("fig_")]
    for n in which:
        globals()[n]()
    pd.DataFrame(SOURCES).to_csv(os.path.join(OUT, "FIGURE_SOURCES.csv"), index=False)
