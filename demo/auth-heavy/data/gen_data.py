"""Sinh dữ liệu CSV cho demo nhóm auth-heavy của W3 (register, login, users/me).

Chạy từ thư mục gốc dự án:  python -I demo/auth-heavy/data/gen_data.py
Ghi ra cùng thư mục với script: users.csv (UTF-8 không BOM, xuống dòng LF).
Seed cố định nên chạy lại ra đúng file như cũ.
Cách sinh tên và mật khẩu chép từ data/gen_data.py (W3); không import để không phụ thuộc file của Task 1.
"""
import csv
import random
import re
import sys
from pathlib import Path

SEED = 23120061
USER_ROWS = 20_000          # Cận trên khi chạy bình thường khoảng 4.360 vòng (01_workload.md mục 8)
PREFIX = "dau"              # Khác w3u, w3r, w3s của W3
SEED_EMAILS = {"admin@eshop.com", "test@eshop.com"}   # eshop-sut/backend/database.js:91-92
SPECIAL = "@$!%*?&"         # FR-01: Ký tự đặc biệt được phép
PASSWORD_RE = re.compile(r"^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[@$!%*?&])[A-Za-z\d@$!%*?&]{8,}$")
EMAIL_RE = re.compile(r"^[a-z0-9]+@example\.test$")

HO = ["Nguyễn", "Trần", "Lê", "Phạm", "Hoàng", "Huỳnh", "Phan", "Vũ", "Võ", "Đặng",
      "Bùi", "Đỗ", "Hồ", "Ngô", "Dương", "Lý"]
DEM = ["Văn", "Thị", "Minh", "Thanh", "Ngọc", "Quốc", "Hữu", "Thu", "Gia", "Bảo", "Anh", "Đức"]
TEN = ["An", "Bình", "Châu", "Dũng", "Giang", "Hà", "Hải", "Hiếu", "Hương", "Khánh", "Linh",
       "Long", "Mai", "Nam", "Ngân", "Phúc", "Quân", "Sơn", "Tâm", "Thảo", "Trang", "Trí",
       "Tuấn", "Uyên", "Việt", "Yến"]


def make_password(rng):
    chars = [rng.choice("ABCDEFGHJKLMNPQRSTUVWXYZ"), rng.choice("abcdefghijkmnopqrstuvwxyz"),
             rng.choice("23456789"), rng.choice(SPECIAL)]
    pool = "ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz23456789" + SPECIAL
    chars += [rng.choice(pool) for _ in range(8)]
    rng.shuffle(chars)
    return "".join(chars)


def users(rng):
    rows = []
    for i in range(1, USER_ROWS + 1):
        name = f"{rng.choice(HO)} {rng.choice(DEM)} {rng.choice(TEN)}"
        rows.append([name, f"{PREFIX}{i:06d}@example.test", make_password(rng)])
    return rows


def main():
    sys.stdout.reconfigure(encoding="utf-8")   # Console Windows mặc định cp1252, không in được tiếng Việt
    rng = random.Random(SEED)
    out = Path(__file__).resolve().parent
    u = users(rng)

    emails = [r[1] for r in u]
    assert len(set(emails)) == len(u), "email trùng"
    assert not SEED_EMAILS & set(emails), "trùng email seed"
    assert all(EMAIL_RE.match(e) for e in emails), "email sai định dạng"
    assert all(PASSWORD_RE.match(r[2]) for r in u), "mật khẩu không đạt FR-01"
    assert all("," not in r[0] and '"' not in r[0] for r in u), "tên có dấu phẩy hoặc ngoặc kép"

    with open(out / "users.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["name", "email", "password"])
        w.writerows(u)

    print(f"users.csv: {len(u)} dòng; email duy nhất, không trùng email seed, mật khẩu đạt FR-01")


if __name__ == "__main__":
    main()
