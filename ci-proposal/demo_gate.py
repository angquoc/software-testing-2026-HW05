"""Chạy thử quy tắc của p95_gate.py trên các .jtl đã có của HW05, in số liệu cho ci_proposal.md mục 5.

1. Báo động giả: Pha giữ của Load (100 thread) và Soak (960 thread) cắt thành cửa sổ 60 giây, coi mỗi cửa sổ là một
   lần chạy của cùng một bản build. Mỗi cửa sổ lần lượt làm "lần chạy mới", các cửa sổ còn lại làm baseline.
   Mã không đổi nên mọi lần cắm cờ ở đây đều là báo động giả. "Sau khi chạy lại" đếm các cặp cửa sổ liền nhau cùng
   bị cắm cờ (lần đầu và lần chạy lại đều REGRESS).
2. Độ nhạy: Cộng thêm d ms vào elapsed của mọi dòng POST /api/login trong một cửa sổ; baseline là các cửa sổ gốc.
3. Cổng cứng: Cả lần chạy Spike so với baseline Load.

Chạy từ thư mục gốc dự án:  python -I ci-proposal/demo_gate.py
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from p95_gate import evaluate, read  # noqa: E402

LOAD = "results/Load/23120061_Load_20261130.jtl"
SOAK = "results/Soak/23120061_Load_20261130.jtl"
SPIKE = "results/Spike/23120061_Spike_20261201.jtl"
RULES = [
    ("Chỉ tương đối: 1,2 × B", dict(abs_ms=0, mad_k=0)),
    ("Hai mức: max(1,2 × B, B + 5 ms)", dict(abs_ms=5, mad_k=0)),
    ("Ba vế (mặc định): thêm B + 3 × MAD", dict(abs_ms=5, mad_k=3)),
]


def windows(path, start, end, step=60):
    return [(f"{a}:{a + step}", read(f"{path}@{a}:{a + step}")) for a in range(start, end, step)]


def false_alarms(path, start, end, slo):
    wins = windows(path, start, end)
    print(f"\n### `{path}`, {len(wins)} cửa sổ 60 giây (giây {start} tới {end}), SLO {slo} ms\n")
    print(f"| Quy tắc | Cửa sổ bị cắm cờ (trên {len(wins)}) | Sau khi chạy lại (trên {len(wins) - 1} cặp) | Lần cắm cờ theo label |")
    print("|---|---|---|---|")
    for name, kw in RULES:
        flags, labels = [], 0
        for i, (_, df) in enumerate(wins):
            code, _, _, regress, _ = evaluate(df, [w for j, (_, w) in enumerate(wins) if j != i], slo_ms=slo, **kw)
            flags.append(code == 1)
            labels += len(regress)
        confirmed = sum(flags[i] and flags[i + 1] for i in range(len(flags) - 1))
        print(f"| {name} | {sum(flags)} | {confirmed} | {labels} |")


def sensitivity(path, start, end, cur_win, slo, deltas):
    wins = windows(path, start, end)
    cur = read(f"{path}@{cur_win}")
    print(f"\n### `{path}`, lần chạy mới là cửa sổ {cur_win} có cộng thêm d ms, baseline {len(wins)} cửa sổ gốc, SLO {slo} ms\n")
    print("| d (ms) | p95 `POST /api/login` lần mới | Ngưỡng hồi quy | Kết quả |")
    print("|---|---|---|---|")
    for d in deltas:
        m = cur.copy()
        m.loc[m["label"] == "POST /api/login", "elapsed"] += d
        code, rows, _, _, _ = evaluate(m, [w for _, w in wins], slo_ms=slo)
        _, _, _, limit, p95, verdict = next(r for r in rows if r[0] == "POST /api/login")
        print(f"| +{d} | {p95:.1f} | {limit:.1f} | {verdict} |")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    print("## 1. Báo động giả trên cùng một bản build")
    false_alarms(LOAD, 120, 420, 20)
    false_alarms(SOAK, 120, 720, 100)

    print("\n## 2. Độ nhạy: Cộng thêm d ms vào `POST /api/login`")
    sensitivity(LOAD, 120, 420, "300:360", 20, (3, 5, 8, 15))
    sensitivity(SOAK, 120, 720, "420:480", 100, (5, 10, 20, 40))

    print("\n## 3. Cổng cứng: Cả lần chạy Spike so với baseline Load\n")
    code, _, fails, _, _ = evaluate(read(SPIKE), [read(f"{LOAD}@120:420")])
    print(f"Kết quả: {['PASS', 'REGRESS', 'FAIL'][code]}")
    for f in fails[:3]:
        print(f"- {f}")
    print(f"- ... ({len(fails)} lý do)")


if __name__ == "__main__":
    main()
