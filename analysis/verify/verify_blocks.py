"""Đối chiếu từng ô số trong các khối bảng của analysis/ai_raw/analysis.md với giá trị tính lại.

Giá trị đúng dùng hàm của summarize_jtl.py (load, row: percentile cách "weibull" như HTML report, RPS cả lần chạy
= n / (kết thúc muộn nhất - bắt đầu sớm nhất), TX nhận theo responseMessage). Cửa sổ thời gian [a, b) tính theo
t0 = timeStamp nhỏ nhất của mọi dòng (bộ lọc AI ghi ở GĐ-01); RPS của cửa sổ = n / (b - a) như AI ghi.

Chạy: python -I -X utf8 verify_blocks.py <thư mục scripts của skill> analysis/ai_raw/analysis.md
"""
import re
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, sys.argv[1])
import summarize_jtl as sj  # noqa: E402

MD = sys.argv[2]
RUNS = {
    "2.1": "results/Load/23120061_Load_20261130.jtl",
    "2.2": "results/Stress/23120061_Stress_20261130.jtl",
    "2.3": "results/Spike/23120061_Spike_20261201.jtl",
    "2.4": "results/Soak/23120061_Load_20261130.jtl",
    "2.5": "results/Stress_failed_run1/23120061_Stress_20261130.jtl",
    "3.1": "results/Load/23120061_Load_20261130.jtl",
    "3.2": "results/Stress/23120061_Stress_20261130.jtl",
    "3.3": "results/Spike/23120061_Spike_20261201.jtl",
    "3.4": "results/Soak/23120061_Load_20261130.jtl",
}
COLS = ["n", "err%", "avg", "p50", "p90", "p95", "p99", "max", "rps"]
CACHE = {}


def data(path):
    if path not in CACHE:
        df = sj.load(path)
        df["t"] = (df["timeStamp"] - df["timeStamp"].min()) / 1000.0
        CACHE[path] = df
    return CACHE[path]


def truth_row(g, window):
    r = sj.row("", g)
    v = {"n": r["Mẫu"], "err%": r["Error %"], "avg": r["Avg"], "p50": r["p50"], "p90": r["p90"],
         "p95": r["p95"], "p99": r["p99"], "max": r["Max"], "rps": r["RPS"]}
    if window:
        v["rps"] = len(g) / (window[1] - window[0])
    return v


def close(ai, true, col):
    """Khớp khi bằng nhau sau khi làm tròn tới số chữ số AI in (n, max: số nguyên; rps, err%: 2; còn lại: 1)."""
    if col in ("n", "max"):
        return round(true) == round(ai)
    return abs(round(true, 2 if col in ("rps", "err%") else 1) - ai) <= 0.0051


def blocks(md):
    """Trả (mục, dòng tiêu đề ###, các dòng bảng) cho mọi khối ```text có bảng theo label."""
    sec, out, inblock, cur = None, [], False, []
    for line in open(md, encoding="utf-8").read().splitlines():
        m = re.match(r"^### (\d\.\d) ", line)
        if m and not inblock:
            sec = m.group(1)
        if line.startswith("```text"):
            inblock, cur = True, []
            continue
        if inblock and line.startswith("```"):
            inblock = False
            out.append((sec, cur))
            continue
        if inblock:
            cur.append(line)
    return out


def check_label_tables(md):
    total = bad = 0
    issues = []
    for sec, lines in blocks(md):
        path = RUNS.get(sec)
        head, rows = None, []
        groups = []
        for l in lines + ["### end"]:
            if l.startswith("### "):
                if head and rows:
                    groups.append((head, rows))
                head, rows = l, []
            elif re.match(r"^(GET|POST|TOTAL) ", l) and " | " not in l:
                rows.append(l)
        for head, rows in groups:
            df = data(path)
            req = df[~df["is_tx"]]
            m = re.search(r"\[(\d+), (\d+)\)", head)
            window = (float(m.group(1)), float(m.group(2))) if m else None
            if window:
                req = req[(req["t"] >= window[0]) & (req["t"] < window[1])]
            for l in rows:
                parts = re.split(r"\s{2,}", l.strip())
                label, nums = parts[0], [float(x) for x in parts[1:]]
                g = req if label == "TOTAL" else req[req["label"] == label]
                tv = truth_row(g, window)
                for col, ai in zip(COLS, nums):
                    total += 1
                    if not close(ai, tv[col], col):
                        bad += 1
                        issues.append((sec, head.strip("# ")[:45], label, col, ai, round(tv[col], 2)))
    return total, bad, issues


if __name__ == "__main__":
    total, bad, issues = check_label_tables(MD)
    print(f"Ô số trong bảng theo label: {total}; khác giá trị tính lại: {bad}")
    df = pd.DataFrame(issues, columns=["mục", "khối", "label", "cột", "AI", "tính lại"])
    df["lệch %"] = (100 * (df["AI"] - df["tính lại"]) / df["tính lại"]).round(2)
    pd.set_option("display.width", 250)
    df["cột"].value_counts().to_frame("số ô lệch").pipe(print)
    print(df.to_string(index=False))
