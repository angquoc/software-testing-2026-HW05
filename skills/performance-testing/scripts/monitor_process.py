"""Ghi CPU và bộ nhớ của tiến trình backend theo thời gian ra CSV, chạy song song với JMeter.

Dùng để có số liệu cho trần bộ nhớ, xu hướng RAM khi soak. Ảnh Task Manager vẫn phải chụp riêng
(đề yêu cầu ảnh công cụ cùng resource monitor); file này bổ sung số liệu, không thay ảnh.

Chạy:
  python monitor_process.py --port 3000 --out results/Load/monitor.csv            (dừng bằng Ctrl+C)
  python monitor_process.py --pid 18624 --interval 5 --duration 900 --out results/Soak/monitor.csv
  python monitor_process.py --summary results/Soak/monitor.csv                     (tóm tắt file đã ghi)

Cột:
- cpu_pct: % CPU của tiến trình trên toàn máy (chia cho số luồng CPU logic, cùng thang với Task Manager).
- cpu_pct_one_core: % theo một lõi (có thể vượt 100).
- rss_mb: Working set. private_mb: Bộ nhớ riêng (Windows: Private Bytes; gần với cột Memory của Task Manager).
- sys_cpu_pct, sys_mem_pct: Toàn máy, để thấy máy có bị JMeter hay ứng dụng khác chiếm không.
"""
import argparse
import csv
import os
import sys
import time
from datetime import datetime

import psutil

sys.stdout.reconfigure(encoding="utf-8")

FIELDS = ["time", "elapsed_s", "pid", "cpu_pct", "cpu_pct_one_core", "rss_mb", "private_mb", "threads",
          "handles", "sys_cpu_pct", "sys_mem_pct"]


def find_pid(port):
    for c in psutil.net_connections(kind="tcp"):
        if c.laddr and c.laddr.port == port and c.status == psutil.CONN_LISTEN and c.pid:
            return c.pid
    sys.exit(f"Không có tiến trình nào đang lắng nghe cổng {port}")


def record(pid, interval, duration, out):
    p = psutil.Process(pid)
    ncpu = psutil.cpu_count(logical=True)
    print(f"Theo dõi PID {pid} ({p.name()}), mỗi {interval} giây, ghi vào {out}. Dừng bằng Ctrl+C.")
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    p.cpu_percent(None)
    psutil.cpu_percent(None)
    t0 = time.time()
    n = 0
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        try:
            while duration <= 0 or time.time() - t0 < duration:
                time.sleep(interval)
                with p.oneshot():
                    one = p.cpu_percent(None)
                    mem = p.memory_info()
                    w.writerow({
                        "time": datetime.now().isoformat(timespec="seconds"),
                        "elapsed_s": round(time.time() - t0, 1),
                        "pid": pid,
                        "cpu_pct": round(one / ncpu, 1),
                        "cpu_pct_one_core": round(one, 1),
                        "rss_mb": round(mem.rss / 1048576, 1),
                        "private_mb": round(getattr(mem, "private", mem.rss) / 1048576, 1),
                        "threads": p.num_threads(),
                        "handles": p.num_handles() if hasattr(p, "num_handles") else "",
                        "sys_cpu_pct": psutil.cpu_percent(None),
                        "sys_mem_pct": psutil.virtual_memory().percent,
                    })
                f.flush()
                n += 1
        except KeyboardInterrupt:
            pass
        except psutil.NoSuchProcess:
            print(f"Tiến trình {pid} đã dừng (backend crash hoặc bị tắt) sau {time.time() - t0:.0f} giây")
    print(f"Đã ghi {n} dòng")
    summary(out)


def summary(path):
    rows = list(csv.DictReader(open(path, encoding="utf-8")))
    if not rows:
        sys.exit(f"{path}: Chưa có dòng nào")
    num = lambda k: [float(r[k]) for r in rows if r[k] != ""]
    cpu, rss, prv, t = num("cpu_pct"), num("rss_mb"), num("private_mb"), num("elapsed_s")
    print(f"\n## Tóm tắt `{path}`\n")
    print(f"- {len(rows)} lần đo, từ {rows[0]['time']} đến {rows[-1]['time']} ({t[-1]:.0f} giây)")
    print(f"- CPU (% toàn máy): Trung bình {sum(cpu) / len(cpu):.1f}, cao nhất {max(cpu):.1f}")
    print(f"- Working set (MB): Đầu {rss[0]:.1f}, cuối {rss[-1]:.1f}, cao nhất {max(rss):.1f}")
    print(f"- Private (MB): Đầu {prv[0]:.1f}, cuối {prv[-1]:.1f}, cao nhất {max(prv):.1f}")
    if len(t) >= 3 and t[-1] > t[0]:
        k = max(1, len(rows) // 10)
        first, last = sum(prv[:k]) / k, sum(prv[-k:]) / k
        mins = (t[-1] - t[0]) / 60
        print(f"- Xu hướng Private: Trung bình 10% đầu {first:.1f} MB, 10% cuối {last:.1f} MB, "
              f"chênh {last - first:+.1f} MB trong {mins:.1f} phút ({(last - first) / mins:+.2f} MB/phút)")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--pid", type=int)
    g.add_argument("--port", type=int)
    g.add_argument("--summary", help="Tóm tắt một file CSV đã ghi")
    ap.add_argument("--interval", type=float, default=5)
    ap.add_argument("--duration", type=float, default=0, help="Giây; 0 = tới khi Ctrl+C")
    ap.add_argument("--out", help="File CSV đầu ra")
    a = ap.parse_args()
    if a.summary:
        return summary(a.summary)
    if not a.out:
        ap.error("Cần --out")
    record(a.pid or find_pid(a.port), a.interval, a.duration, a.out)


if __name__ == "__main__":
    main()
