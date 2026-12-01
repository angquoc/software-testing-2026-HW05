"""So một lần chạy JMeter (.jtl) với baseline, cắm cờ khi p95 tụt.

Hai loại kiểm:
1. Cổng cứng (FAIL, mã thoát 2): Có lỗi phía kết nối ("Non HTTP response"), error % vượt --max-error, hoặc p95 của
   một label vượt --slo-ms. Mặc định theo ngưỡng đã chốt ở Task 2 (analysis/04_analysis.md, NT-02, NT-03):
   p95 ≤ 20 ms mỗi label ở 100 thread, 0 lỗi kết nối, error ≤ 0,1%.
2. Hồi quy so với baseline (REGRESS, mã thoát 1): p95 của label vượt
       max(rel × B, B + abs, B + k × 1,4826 × MAD)
   trong đó B là trung vị p95 của label qua các lần chạy baseline, MAD là độ lệch tuyệt đối trung vị của các giá trị
   đó (cần ít nhất 3 lần baseline, ít hơn thì bỏ vế MAD). Vế MAD nới ngưỡng theo độ dao động thật của chính label đó
   trên máy này. Label có ít hơn --min-samples mẫu chỉ in ra, không cắm cờ. Workflow chạy lại một lần khi gặp
   REGRESS; lần chạy lại vẫn REGRESS mới chặn.

Percentile và cách đọc .jtl dùng chung với `summarize_jtl.py` của skill (numpy "weibull", khớp HTML report khi label
dưới 20.000 mẫu); dòng mẫu cha của Transaction Controller không tính.

Chạy:
  python p95_gate.py --current run.jtl --baseline b1.jtl b2.jtl b3.jtl b4.jtl b5.jtl
  python p95_gate.py --current x.jtl@300:420 --baseline x.jtl@120:180 x.jtl@180:240   # cửa sổ giây từ mẫu đầu
  python p95_gate.py ... --abs 0 --mad-k 0           # chỉ dùng mức tương đối, để so số lần báo động giả
Mã thoát: 0 PASS, 1 REGRESS, 2 FAIL.
"""
import argparse
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "skills", "performance-testing", "scripts"))
from summarize_jtl import load, pct  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")


def requests(df):
    """Bỏ dòng mẫu cha của Transaction Controller; thêm cột t (giây từ mẫu đầu)."""
    df = df[~df["is_tx"]].copy()
    df["t"] = (df["timeStamp"] - df["timeStamp"].min()) / 1000
    return df


def window(df, win):
    if not win:
        return df
    a, b = (float(x) for x in win.split(":"))
    return df[(df["t"] >= a) & (df["t"] < b)]


def read(spec, cache={}):
    """'file.jtl' hoặc 'file.jtl@a:b' (giây tính từ mẫu đầu của file, a ≤ t < b)."""
    path, _, win = spec.partition("@")
    if path not in cache:
        cache[path] = requests(load(path))
    return window(cache[path], win)


def p95_by_label(df):
    return {label: (len(g), pct(g["elapsed"].to_numpy(), 95)) for label, g in df.groupby("label")}


def evaluate(cur_df, base_dfs, rel=1.2, abs_ms=5.0, mad_k=3.0, slo_ms=20.0, max_error=0.1, min_samples=100):
    """Trả về (mã kết quả 0/1/2, các dòng bảng, các lý do FAIL, các label REGRESS)."""
    cur = p95_by_label(cur_df)
    bases = [p95_by_label(b) for b in base_dfs]
    fails, regress, rows = [], [], []
    conn = int(cur_df["responseCode"].astype(str).str.startswith("Non HTTP response").sum())
    err_pct = 100 * (~cur_df["success"]).mean() if len(cur_df) else 0.0
    if conn:
        fails.append(f"{conn} lỗi phía kết nối (Non HTTP response)")
    if err_pct > max_error:
        fails.append(f"Error {err_pct:.2f}% > {max_error}%")
    for label in sorted(cur):
        n, p95 = cur[label]
        vals = np.array([b[label][1] for b in bases if label in b])
        if len(vals):
            base = float(np.median(vals))
            spread = 1.4826 * float(np.median(np.abs(vals - base))) if len(vals) >= 3 else 0.0
            limit = max(rel * base, base + abs_ms, base + mad_k * spread)
        else:
            base = limit = float("nan")
        if p95 > slo_ms:
            verdict = f"FAIL (> SLO {slo_ms:g} ms)"
            fails.append(f"{label}: p95 {p95:.1f} > SLO {slo_ms:g} ms")
        elif n < min_samples:
            verdict = "Bỏ qua (ít mẫu)"
        elif len(vals) and p95 > limit:
            verdict = "REGRESS"
            regress.append(label)
        else:
            verdict = "PASS"
        rows.append((label, n, base, limit, p95, verdict))
    code = 2 if fails else 1 if regress else 0
    return code, rows, fails, regress, err_pct


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--current", required=True)
    ap.add_argument("--baseline", nargs="+", required=True)
    ap.add_argument("--rel", type=float, default=1.2)
    ap.add_argument("--abs", type=float, default=5.0, help="ms")
    ap.add_argument("--mad-k", type=float, default=3.0)
    ap.add_argument("--slo-ms", type=float, default=20.0)
    ap.add_argument("--max-error", type=float, default=0.1, help="%%")
    ap.add_argument("--min-samples", type=int, default=100)
    a = ap.parse_args()

    cur_df = read(a.current)
    code, rows, fails, regress, err_pct = evaluate(
        cur_df, [read(s) for s in a.baseline], a.rel, a.abs, a.mad_k, a.slo_ms, a.max_error, a.min_samples)

    print(f"Lần chạy: {a.current} ({len(cur_df)} mẫu, error {err_pct:.2f}%)")
    print(f"Baseline: {len(a.baseline)} lần; ngưỡng hồi quy max({a.rel} × B, B + {a.abs:g} ms, B + {a.mad_k:g} × MAD); "
          f"SLO {a.slo_ms:g} ms; tối thiểu {a.min_samples} mẫu\n")
    print("| Label | Mẫu | p95 baseline B (trung vị) | Ngưỡng hồi quy | p95 lần này | Kết quả |")
    print("|---|---|---|---|---|---|")
    for label, n, base, limit, p95, verdict in rows:
        print(f"| {label} | {n} | {base:.1f} | {limit:.1f} | {p95:.1f} | {verdict} |")
    print()
    if code == 2:
        print("Kết quả: FAIL")
        for f in fails:
            print(f"  - {f}")
    elif code == 1:
        print("Kết quả: REGRESS (chạy lại một lần để xác nhận)")
        for label in regress:
            print(f"  - {label}")
    else:
        print("Kết quả: PASS")
    sys.exit(code)


if __name__ == "__main__":
    main()
