"""Tóm tắt file kết quả JMeter (.jtl dạng CSV có dòng tiêu đề) thành bảng Markdown.

Đây là nguồn "giá trị đúng" khi kiểm bản phân tích của AI: Mọi con số tính thẳng từ từng dòng của .jtl.

Cách tính, chọn để khớp HTML report (dashboard) của JMeter 5.x:
- Percentile: Cách "LEGACY" của Apache Commons Math (vị trí p(n+1)/100, nội suy tuyến tính), tức numpy method="weibull".
- RPS: Số mẫu / (thời điểm kết thúc muộn nhất - thời điểm bắt đầu sớm nhất). JMeter 5.6.3 mặc định ghi timeStamp là
  lúc bắt đầu (sampleresult.timestamp.start=true), nên kết thúc = timeStamp + elapsed.
- Error %: Tỉ lệ dòng có success = false (gồm cả mã lỗi HTTP và assertion fail).
- Mẫu cha của Transaction Controller (responseMessage "Number of samples in transaction") tách riêng, không cộng vào
  dòng Tổng, vì mỗi request con đã có dòng riêng. Thêm --include-transactions để cộng vào.

Chạy:
  python summarize_jtl.py results/Load/x.jtl
  python summarize_jtl.py x.jtl --exclude-thread "^setUp" --timeline 60
  python summarize_jtl.py x.jtl --compare-stats results/Load/html/statistics.json   # đối chiếu với HTML report
"""
import argparse
import json
import re
import sys
from datetime import datetime

import numpy as np
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")

TX_MSG = re.compile(r"^Number of samples in transaction")
PCTS = [50, 90, 95, 99]


def pct(values, p):
    if len(values) == 0:
        return float("nan")
    return float(np.percentile(values, p, method="weibull"))


def load(path):
    try:
        df = pd.read_csv(path, dtype={"responseCode": str, "failureMessage": str, "responseMessage": str},
                         keep_default_na=False, low_memory=False)
    except pd.errors.EmptyDataError:
        sys.exit(f"{path}: File rỗng")
    need = {"timeStamp", "elapsed", "label", "success"}
    if not need.issubset(df.columns):
        sys.exit(f"{path}: Thiếu cột {sorted(need - set(df.columns))}. Cần .jtl dạng CSV có dòng tiêu đề "
                 "(jmeter.save.saveservice.output_format=csv, print_field_names=true)")
    df["success"] = df["success"].astype(str).str.lower().eq("true")
    df["end"] = df["timeStamp"] + df["elapsed"]
    df["is_tx"] = df.get("responseMessage", pd.Series([""] * len(df))).astype(str).str.match(TX_MSG)
    df["group"] = df.get("threadName", pd.Series([""] * len(df))).astype(str).str.replace(r"\s+\d+-\d+$", "", regex=True)
    return df


def row(name, g):
    span = (g["end"].max() - g["timeStamp"].min()) / 1000 if len(g) else 0
    e = g["elapsed"].to_numpy()
    return {
        "Label": name, "Mẫu": len(g), "Lỗi": int((~g["success"]).sum()),
        "Error %": 100 * (~g["success"]).mean() if len(g) else float("nan"),
        "Avg": e.mean() if len(e) else float("nan"), "Min": e.min() if len(e) else float("nan"),
        **{f"p{p}": pct(e, p) for p in PCTS},
        "Max": e.max() if len(e) else float("nan"),
        "RPS": len(g) / span if span > 0 else float("nan"),
    }


def fmt(v, digits=1):
    if isinstance(v, str):
        return v
    if v is None or (isinstance(v, float) and np.isnan(v)):
        return ""
    if isinstance(v, (int, np.integer)):
        return str(v)
    return f"{v:.{digits}f}"


def table(rows, cols, digits=None):
    digits = digits or {}
    out = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    for r in rows:
        out.append("| " + " | ".join(fmt(r[c], digits.get(c, 1)) for c in cols) + " |")
    return "\n".join(out)


def ts(ms):
    return datetime.fromtimestamp(ms / 1000).strftime("%Y-%m-%d %H:%M:%S")


def compare_stats(rows, path):
    stats = json.load(open(path, encoding="utf-8"))
    keys = {"Mẫu": "sampleCount", "Error %": "errorPct", "Avg": "meanResTime", "p90": "pct1ResTime",
            "p95": "pct2ResTime", "p99": "pct3ResTime", "Max": "maxResTime", "RPS": "throughput"}
    print("\n## Đối chiếu với statistics.json của HTML report\n")
    print("Chỉ in chỗ lệch quá 0,5% (số mẫu lệch bất kỳ). HTML report mặc định tính p90, p95, p99 ở pct1, pct2, pct3.\n")
    by_label = {r["Label"]: r for r in rows}
    diffs = []
    for label, s in stats.items():
        mine = by_label.get("Tổng" if label == "Total" else label)
        if not mine:
            diffs.append(f"- `{label}`: Có trong statistics.json, không có trong bảng ở trên")
            continue
        for k, sk in keys.items():
            a, b = float(mine[k]), float(s.get(sk, float("nan")))
            tol = 0 if k == "Mẫu" else max(abs(b) * 0.005, 0.05)
            if not (np.isnan(a) and np.isnan(b)) and abs(a - b) > tol:
                diffs.append(f"- `{label}` {k}: Script {fmt(a, 2)}, HTML report {fmt(b, 2)}")
    print("\n".join(diffs) if diffs else "Khớp hết.")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jtl")
    ap.add_argument("--exclude-thread", help="Bỏ mẫu có threadName khớp regex (ví dụ ^setUp)")
    ap.add_argument("--exclude-label", help="Bỏ mẫu có label khớp regex")
    ap.add_argument("--include-transactions", action="store_true", help="Cộng mẫu cha của Transaction Controller vào Tổng")
    ap.add_argument("--timeline", type=int, default=60, help="Độ dài mỗi khoảng của bảng theo thời gian, giây (0 = bỏ)")
    ap.add_argument("--compare-stats", help="statistics.json trong thư mục HTML report để đối chiếu")
    a = ap.parse_args()

    df = load(a.jtl)
    print(f"# Tóm tắt `{a.jtl}`\n")
    print(f"- Tổng số dòng trong file: {len(df)}")
    print(f"- Thời gian (giờ máy): {ts(df['timeStamp'].min())} đến {ts(df['end'].max())}, "
          f"{(df['end'].max() - df['timeStamp'].min()) / 1000:.1f} giây")
    groups = df.groupby("group").size()
    print("- Theo thread group: " + ", ".join(f"`{k}` {v}" for k, v in groups.items()))
    if "allThreads" in df.columns:
        print(f"- Số thread đang chạy cao nhất (allThreads): {int(df['allThreads'].max())}")

    if a.exclude_thread:
        n = len(df)
        df = df[~df["threadName"].astype(str).str.contains(a.exclude_thread, regex=True)]
        print(f"- Đã bỏ {n - len(df)} dòng có threadName khớp `{a.exclude_thread}`")
    if a.exclude_label:
        n = len(df)
        df = df[~df["label"].astype(str).str.contains(a.exclude_label, regex=True)]
        print(f"- Đã bỏ {n - len(df)} dòng có label khớp `{a.exclude_label}`")
    tx = df[df["is_tx"]]
    base = df if a.include_transactions else df[~df["is_tx"]]
    if len(tx):
        state = "đã cộng" if a.include_transactions else "không cộng"
        print(f"- Mẫu cha của Transaction Controller: {len(tx)} dòng ({state} vào Tổng)")

    cols = ["Label", "Mẫu", "Lỗi", "Error %", "Avg", "Min", "p50", "p90", "p95", "p99", "Max", "RPS"]
    rows = [row(lbl, g) for lbl, g in base.groupby("label", sort=False)]
    rows.append(row("Tổng", base))
    print("\n## Theo label (thời gian phản hồi tính bằng ms)\n")
    print(table(rows, cols, {"Error %": 2, "RPS": 2, "Avg": 1}))
    tx_rows = []
    if len(tx) and not a.include_transactions:
        tx_rows = [row(lbl, g) for lbl, g in tx.groupby("label", sort=False)]
        print("\n## Transaction Controller (mẫu cha)\n")
        print(table(tx_rows, cols, {"Error %": 2, "RPS": 2}))

    err = base[~base["success"]]
    if len(err):
        print("\n## Lỗi theo label, mã phản hồi, thông báo\n")
        msg = err.get("failureMessage", pd.Series([""] * len(err))).astype(str).str.slice(0, 120)
        e = err.assign(msg=msg).groupby(["label", "responseCode", "msg"]).size().reset_index(name="n")
        e = e.sort_values("n", ascending=False).head(20)
        print(table([{"Label": r.label, "Mã": r.responseCode, "Thông báo": r.msg.replace("|", "/"), "Số dòng": r.n}
                     for r in e.itertuples()], ["Label", "Mã", "Thông báo", "Số dòng"]))

    if a.timeline > 0 and len(base):
        t0 = base["timeStamp"].min()
        b = base.assign(slot=((base["timeStamp"] - t0) // (a.timeline * 1000)).astype(int))
        trows = []
        for slot, g in b.groupby("slot"):
            r = row(f"{slot * a.timeline}s", g)
            r["RPS"] = len(g) / a.timeline
            r["Thread"] = int(g["allThreads"].max()) if "allThreads" in g.columns else ""
            trows.append(r)
        print(f"\n## Theo thời gian (mỗi khoảng {a.timeline} giây, tính từ mẫu đầu tiên)\n")
        print("RPS của mỗi khoảng = số mẫu bắt đầu trong khoảng / độ dài khoảng; khoảng cuối thường ngắn hơn nên RPS thấp hơn.\n")
        print(table(trows, ["Label", "Thread", "Mẫu", "Error %", "Avg", "p95", "Max", "RPS"], {"Error %": 2, "RPS": 2}))

    if a.compare_stats:
        compare_stats(rows + tx_rows, a.compare_stats)


if __name__ == "__main__":
    main()
