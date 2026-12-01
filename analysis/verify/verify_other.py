"""Tính lại các số ngoài bảng theo label của analysis/ai_raw/analysis.md, viết mới, không dùng script của AI.

- .jtl: Hàm load, pct của summarize_jtl.py (percentile "weibull"); TX nhận theo responseMessage.
- t = (timeStamp - min timeStamp của mọi dòng) / 1000 (bộ lọc AI ghi ở GĐ-01).
- monitor.csv: Đọc thẳng file; căn theo cột time so với min timeStamp của .jtl (giờ máy UTC+7).

Chạy: python -I -X utf8 verify_other.py <thư mục scripts của skill>
"""
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, sys.argv[1])
import summarize_jtl as sj  # noqa: E402

R = {
    "Load": "results/Load/23120061_Load_20261130.jtl",
    "Stress": "results/Stress/23120061_Stress_20261130.jtl",
    "Spike": "results/Spike/23120061_Spike_20261201.jtl",
    "Soak": "results/Soak/23120061_Load_20261130.jtl",
    "Failed": "results/Stress_failed_run1/23120061_Stress_20261130.jtl",
}
MON = {k: v.rsplit("/", 1)[0] + "/monitor.csv" for k, v in R.items()}


def p95(e):
    return round(sj.pct(np.asarray(e), 95), 1)


def get(run):
    df = sj.load(R[run])
    t0 = df["timeStamp"].min()
    df["t"] = (df["timeStamp"] - t0) / 1000.0
    return df, df[~df["is_tx"]], df[df["is_tx"]], t0


def win(req, a, b):
    return req[(req["t"] >= a) & (req["t"] < b)]


def timeline(run, width):
    df, req, tx, _ = get(run)
    b = req.assign(bin=(req["t"] // width * width).astype(int))
    rows = []
    for k, g in b.groupby("bin"):
        rows.append({"bin": k, "n": len(g), "threads": int(g["allThreads"].max()),
                     "err": round(100 * (~g["success"]).mean(), 2), "avg": round(g["elapsed"].mean(), 1),
                     "p95": p95(g["elapsed"]), "max": int(g["elapsed"].max()), "rps": round(len(g) / width, 1)})
    print(f"\n## Theo thời gian {run}, {width} giây")
    print(pd.DataFrame(rows).to_string(index=False))


def errors(run):
    df, req, tx, _ = get(run)
    bad = req[~req["success"]]
    print(f"\n## Lỗi {run}: {len(bad)} dòng; t đầu {bad['t'].min():.2f}, t cuối {bad['t'].max():.2f}" if len(bad) else f"\n## Lỗi {run}: 0")
    if len(bad):
        k = bad["label"] + " | " + bad["responseMessage"].str.slice(0, 60)
        print(k.value_counts().to_string())
        print("Connect: min", bad["Connect"].min(), "max", bad["Connect"].max(), "mean", round(bad["Connect"].mean(), 1),
              "; elapsed: min", bad["elapsed"].min(), "median", bad["elapsed"].median(), "max", bad["elapsed"].max())
        print("Theo nhóm:", bad.groupby("group").size().to_dict())
        print("Theo nhóm và label:", bad.groupby(["group", "label"]).size().to_dict())
        pt = bad.groupby("threadName").size()
        print("Thread có lỗi:", len(pt), "; trung vị", pt.median(), "; max", pt.max())
        s = bad["t"].astype(int).value_counts().sort_index()
        print("Lỗi mỗi giây:", s.to_dict())
    print("TX:", len(tx), "; lỗi", int((~tx["success"]).sum()), "; theo nhóm", tx.groupby("group")["success"].agg(["size", "sum"]).to_dict())
    conn = req.groupby("label")["Connect"].apply(lambda c: round(100 * (c > 0).mean(), 1)).to_dict()
    print("% dòng Connect > 0:", conn)
    reg = req[req["label"] == "POST /api/register"]
    print("register: dòng", len(reg), "; thành công", int(reg["success"].sum()))
    print("Nhóm có mẫu:", req.groupby("group").size().to_dict())


def windows(run, specs):
    df, req, tx, _ = get(run)
    regok = req[(req["label"] == "POST /api/register") & req["success"]]["t"].sort_values().to_numpy()
    print(f"\n## Cửa sổ {run}")
    for a, b in specs:
        w = win(req, a, b)
        lg = w[w["label"] == "POST /api/login"]
        wr = w["label"].isin(["POST /api/register", "POST /api/login", "POST /api/checkout"]).sum()
        per = {g: (len(x), p95(x["elapsed"]), round(100 * (~x["success"]).mean(), 2)) for g, x in w.groupby("group")}
        print(f"[{a},{b}) thr {w['allThreads'].max()} n {len(w)} rps {len(w)/(b-a):.1f} ghi/s {wr/(b-a):.1f}"
              f" login/s {len(lg)/(b-a):.1f} tk {int((regok < a).sum()) + 2} p95 {p95(w['elapsed'])}"
              f" login_p95 {p95(lg['elapsed']) if len(lg) else None} err {100*(~w['success']).mean():.2f}% nhóm {per}")
        lab = {l: (round(g['elapsed'].mean(), 1), p95(g['elapsed'])) for l, g in w.groupby('label')}
        print("   avg, p95 theo label:", lab)


def monitor(run, specs):
    _, _, _, t0 = get(run)
    t0 = pd.to_datetime(t0, unit="ms") + pd.Timedelta(hours=7)
    m = pd.read_csv(MON[run])
    m["t"] = (pd.to_datetime(m["time"]) - t0).dt.total_seconds()
    print(f"\n## monitor {run}: {len(m)} mẫu; rss đầu {m['rss_mb'].iloc[0]} max {m['rss_mb'].max()} ở t {m.loc[m['rss_mb'].idxmax(), 't']:.0f}"
          f" cuối {m['rss_mb'].iloc[-1]}; cpu1 max {m['cpu_pct_one_core'].max()}; sys_cpu max {m['sys_cpu_pct'].max()}"
          f" ở t {m.loc[m['sys_cpu_pct'].idxmax(), 't']:.0f}; handles max {m['handles'].max()}")
    for a, b in specs:
        w = m[(m["t"] >= a) & (m["t"] < b)]
        sl = np.polyfit(w["t"] / 60, w["rss_mb"], 1)[0] if len(w) > 2 else float("nan")
        print(f"[{a},{b}) {len(w)} mẫu cpu1 avg {w['cpu_pct_one_core'].mean():.2f} max {w['cpu_pct_one_core'].max()}"
              f" rss min {w['rss_mb'].min()} max {w['rss_mb'].max()} xu hướng {sl:.2f} MB/phút; đầu {w['rss_mb'].iloc[0]} cuối {w['rss_mb'].iloc[-1]}")
    low = m[m["rss_mb"] == m.loc[m["t"].between(400, 500), "rss_mb"].min()]
    print("rss nhỏ nhất trong [400, 500):", low[["t", "rss_mb"]].to_dict("records")[:2])


def phases(run, specs):
    _, req, _, _ = get(run)
    print(f"\n## Dòng TOTAL theo cửa sổ {run} (n, err%, avg, p50, p90, p95, p99, max, rps cửa sổ)")
    for a, b in specs:
        w = win(req, a, b)
        r = sj.row("", w)
        print(f"[{a},{b})", r["Mẫu"], round(r["Error %"], 2), round(r["Avg"], 1),
              *[round(r[f"p{p}"], 1) for p in (50, 90, 95, 99)], r["Max"], round(len(w) / (b - a), 2))


def extras():
    print("\n## responseCode theo lần chạy")
    for run in R:
        _, req, _, _ = get(run)
        print(run, req["responseCode"].value_counts().to_dict())
    _, req, _, _ = get("Failed")
    b = req[(~req["success"]) & (req["label"] == "POST /api/register")]
    print("\n## Lần hỏng: Đăng ký lỗi", len(b), "; t sớm nhất", round(b["t"].min(), 2), "; trong [574, 582):", int(b["t"].between(574, 582, inclusive="left").sum()))
    _, req, _, _ = get("Spike")
    reg = req[req["label"] == "POST /api/register"]
    print("\n## Spike: % dòng đăng ký có Connect > 0: thành công", round(100 * (reg[reg["success"]]["Connect"] > 0).mean(), 1),
          "; lỗi", round(100 * (reg[~reg["success"]]["Connect"] > 0).mean(), 1))
    ok = req[req["success"] & (req["Connect"] > 0)]
    s = ok["t"].astype(int).value_counts().sort_index()
    print("Dòng thành công có Connect > 0 theo giây, 176 tới 252:", {int(k): int(v) for k, v in s.items() if 176 <= k <= 252})


if __name__ == "__main__":
    phases("Stress", [(30, 120), (150, 240), (270, 360), (390, 480), (510, 600), (645, 735)])
    phases("Spike", [(60, 180), (180, 250), (250, 280), (280, 310), (310, 480)])
    extras()
    for run, w in [("Load", 30), ("Stress", 30), ("Spike", 10), ("Soak", 60)]:
        timeline(run, w)
    for run in R:
        errors(run)
    windows("Load", [(120, 420)])
    windows("Stress", [(30, 120), (150, 240), (270, 360), (360, 390), (390, 420), (420, 450), (450, 480), (510, 600), (645, 735)])
    windows("Spike", [(60, 180), (180, 200), (200, 220), (220, 235), (230, 240), (235, 243), (243, 252), (250, 280), (280, 310), (310, 480), (440, 480)])
    windows("Soak", [(120, 240), (240, 360), (360, 480), (480, 600), (600, 720), (120, 420), (420, 720)])
    windows("Failed", [(390, 480), (510, 570), (570, 600)])
    monitor("Load", [(120, 420)])
    monitor("Stress", [(390, 480), (510, 600), (645, 735)])
    monitor("Spike", [(180, 250)])
    monitor("Soak", [(120, 720), (120, 420), (420, 720)])
    monitor("Failed", [(510, 600)])
