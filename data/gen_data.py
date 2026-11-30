"""Sinh dữ liệu CSV cho workflow W3 (khách mới đăng ký rồi mua).

Chạy từ thư mục gốc dự án:  python -I data/gen_data.py
Ghi ra cùng thư mục với script: users.csv, users_recovery.csv, users_spike.csv, products.csv (UTF-8 không BOM, xuống dòng LF).
Seed cố định nên chạy lại ra đúng các file như cũ.
"""
import csv
import random
import re
import sys
from collections import Counter
from pathlib import Path

SEED = 23120061
BASE_USER_ROWS = 50_000     # Số dòng của bản đầu; lần Load chính thức chạy trên đúng các dòng này
USER_ROWS = 200_000         # Stress: Khi backend từ chối kết nối, mỗi giây có thể dùng hết khoảng 1.500 dòng (02_review.md mục Stress)
RECOVERY_ROWS = 20_000      # users_recovery.csv riêng cho nhóm Recovery của plan Stress
SPIKE_ROWS = 150_000        # users_spike.csv cho nhóm đỉnh của plan Spike: 1.950 thread x 70 giây toàn lỗi kết nối dùng khoảng 100.000 dòng
PRODUCT_ROWS = 100
PRODUCT_WEIGHTS = {1: 35, 2: 25, 3: 15, 4: 15, 5: 10}   # % trên 100 dòng; id 1 đến 5 có sẵn sau seed
SPECIAL = "@$!%*?&"         # FR-01: Ký tự đặc biệt được phép
PASSWORD_RE = re.compile(r"^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[@$!%*?&])[A-Za-z\d@$!%*?&]{8,}$")

HO = ["Nguyễn", "Trần", "Lê", "Phạm", "Hoàng", "Huỳnh", "Phan", "Vũ", "Võ", "Đặng",
      "Bùi", "Đỗ", "Hồ", "Ngô", "Dương", "Lý"]
DEM = ["Văn", "Thị", "Minh", "Thanh", "Ngọc", "Quốc", "Hữu", "Thu", "Gia", "Bảo", "Anh", "Đức"]
TEN = ["An", "Bình", "Châu", "Dũng", "Giang", "Hà", "Hải", "Hiếu", "Hương", "Khánh", "Linh",
       "Long", "Mai", "Nam", "Ngân", "Phúc", "Quân", "Sơn", "Tâm", "Thảo", "Trang", "Trí",
       "Tuấn", "Uyên", "Việt", "Yến"]
DUONG = ["Lê Lợi", "Nguyễn Huệ", "Hai Bà Trưng", "Trần Hưng Đạo", "Lý Thường Kiệt",
         "Nguyễn Văn Cừ", "Điện Biên Phủ", "Võ Văn Tần", "Pasteur", "Cách Mạng Tháng Tám"]
QUAN = [("Quận 1", "TP.HCM"), ("Quận 3", "TP.HCM"), ("Quận 5", "TP.HCM"), ("Quận 10", "TP.HCM"),
        ("Quận Hoàn Kiếm", "Hà Nội"), ("Quận Ba Đình", "Hà Nội"), ("Quận Hải Châu", "Đà Nẵng")]


def make_password(rng):
    chars = [rng.choice("ABCDEFGHJKLMNPQRSTUVWXYZ"), rng.choice("abcdefghijkmnopqrstuvwxyz"),
             rng.choice("23456789"), rng.choice(SPECIAL)]
    pool = "ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz23456789" + SPECIAL
    chars += [rng.choice(pool) for _ in range(8)]
    rng.shuffle(chars)
    return "".join(chars)


def users(rng, first, last, prefix):
    rows = []
    for i in range(first, last + 1):
        name = f"{rng.choice(HO)} {rng.choice(DEM)} {rng.choice(TEN)}"
        quan, tp = rng.choice(QUAN)
        address = f"{rng.randint(1, 300)} {rng.choice(DUONG)}, Phường {rng.randint(1, 15)}, {quan}, {tp}"
        rows.append([name, f"{prefix}{i:06d}@example.test", make_password(rng), address])
    return rows


def products(rng):
    view = [pid for pid, n in PRODUCT_WEIGHTS.items() for _ in range(n)]
    buy = list(view)
    rng.shuffle(view)
    rng.shuffle(buy)
    # Mỗi vòng xem 2 sản phẩm khác nhau: Đổi chỗ trong cột buy tới khi không dòng nào trùng view.
    for i in range(len(view)):
        if buy[i] == view[i]:
            for j in range(len(view)):
                if buy[j] != view[i] and buy[i] != view[j]:
                    buy[i], buy[j] = buy[j], buy[i]
                    break
    return [[v, b, rng.randint(1, 3)] for v, b in zip(view, buy)]


def write(path, header, rows):
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


def main():
    sys.stdout.reconfigure(encoding="utf-8")   # Console Windows mặc định cp1252, không in được tiếng Việt
    rng = random.Random(SEED)
    out = Path(__file__).resolve().parent
    # Thứ tự sinh giữ như bản đầu (50.000 user rồi tới sản phẩm) để 50.000 dòng đầu của users.csv
    # và products.csv không đổi; dòng thêm và users_recovery.csv sinh sau.
    u = users(rng, 1, BASE_USER_ROWS, "w3u")
    p = products(rng)
    u += users(rng, BASE_USER_ROWS + 1, USER_ROWS, "w3u")
    ur = users(rng, 1, RECOVERY_ROWS, "w3r")
    us = users(rng, 1, SPIKE_ROWS, "w3s")

    assert len({r[1] for r in u + ur + us}) == len(u) + len(ur) + len(us), "email trùng"
    assert all(PASSWORD_RE.match(r[2]) for r in u + ur + us), "mật khẩu không đạt FR-01"
    assert all(r[0] != r[1] for r in p), "view_id trùng buy_id"
    assert all(1 <= r[0] <= 5 and 1 <= r[1] <= 5 for r in p), "id ngoài 1..5"

    header = ["name", "email", "password", "shipping_address"]
    write(out / "users.csv", header, u)
    write(out / "users_recovery.csv", header, ur)
    write(out / "users_spike.csv", header, us)
    write(out / "products.csv", ["view_id", "buy_id", "quantity"], p)

    print(f"users.csv: {len(u)} dòng; users_recovery.csv: {len(ur)} dòng; users_spike.csv: {len(us)} dòng; "
          "email duy nhất, mật khẩu đạt FR-01")
    print(f"products.csv: {len(p)} dòng, view_id khác buy_id")
    print("  view_id:", dict(sorted(Counter(r[0] for r in p).items())))
    print("  buy_id:", dict(sorted(Counter(r[1] for r in p).items())))
    print("  quantity:", dict(sorted(Counter(r[2] for r in p).items())))


if __name__ == "__main__":
    main()
