# W3 Khách mới đăng ký rồi mua data: File CSV (bản AI)

- Bước: `data`
- Thời gian tạo: 2026-11-30 13:29 (UTC+7)
- Công cụ: Claude Code, model Claude Opus 5.5 (`claude-opus-5-5`), skill `performance-testing`
- Căn cứ: `design/01_workload.md` (mục 1, 5, 8, 11); quyết định của sinh viên cho bước `data` (1a, 2a, 3b, 4a); SRS FR-01, FR-06; `eshop-sut/api_specification.md` mục 1.1, 4.2, 4.3; `eshop-sut/backend/database.js:98-102` (5 sản phẩm seed); slide `EN.Performance & Stress Testing AI-First (Redesigned).pdf` trang 18 ("Realistic data & skew")
- Đã sửa trước khi giao: Script lỗi `UnicodeEncodeError` ở lệnh `print` đầu tiên (console Windows dùng cp1252, không in được tiếng Việt); thêm `sys.stdout.reconfigure(encoding="utf-8")`. Hai file CSV đã ghi xong trước dòng lỗi; xóa và sinh lại sau khi sửa.

## Quyết định sinh viên đã chốt trước khi viết

| Câu | Chọn | Nội dung |
|---|---|---|
| 1 | a | Hai file: `users.csv` (`recycle` = False, `stopThread` = True) và `products.csv` (`recycle` = True) |
| 2 | a | `users.csv` 50.000 dòng, sinh bằng script Python thư viện chuẩn, seed cố định |
| 3 | b | Phân bố sản phẩm lệch: Id 1 đến 5 theo 35, 25, 15, 15, 10% |
| 4 | a | `name` tiếng Việt có dấu; `shipping_address` có dấu phẩy, bọc ngoặc kép |

## Giả định

- GĐ-01: Trước mỗi lần chạy chính thức restart backend (`01_workload.md` GĐ-04). Mỗi lần chạy JMeter đọc lại `users.csv` từ dòng đầu, nên email không trùng với tài khoản còn trong DB.
- GĐ-02: Hai CSV Data Set đặt ở cấp Test Plan với `shareMode.all`: Mọi thread của mọi thread group (Stress 6 nhóm, Spike 2 nhóm) dùng chung một con trỏ, mỗi vòng đọc một dòng của mỗi file. Chưa chạy thử với nhiều thread group.
- GĐ-03: JMeter đọc đúng tiếng Việt UTF-8 và trường bọc ngoặc kép có dấu phẩy khi `quotedData` = `true`, và gửi đúng UTF-8 trong body JSON khi HTTP Request Defaults đặt `contentEncoding` = UTF-8. Chưa chạy thử.

## Câu hỏi cho sinh viên

- CH-data-01: Chạy thử ở bước `review` mà không restart backend sẽ đăng ký lại các email `w3u000001`, ... đã có trong DB, và login trả tài khoản cũ (fail ở assertion `user.id`). Phương án: a. Restart backend trước mỗi lần chạy thử, như lần chạy chính thức; b. Plan ghép tiền tố từ `-Jrun_tag` vào email. Đề xuất: a, vì restart mất vài giây và plan giữ đơn giản; b làm email trong `.jtl` khác email trong CSV.
- CH-data-02: Repo đang đặt `core.autocrlf` = `true`. Sau khi clone lại trên Windows, hai file CSV sẽ thành CRLF. Phương án: a. Thêm `.gitattributes` với dòng `data/*.csv text eol=lf` (commit `[setup]` riêng); b. Để nguyên, vì JMeter đọc được CRLF (chưa chạy thử). Đề xuất: a, để file người chấm nhận giống file đã chạy.
- CH-data-03: Script bắt buộc `view_id` khác `buy_id` trong mỗi dòng. Phương án: a. Giữ khác nhau (khách xem 2 sản phẩm khác nhau, đúng ý "xem 2 sản phẩm" ở `01_workload.md`); b. Cho trùng (khách xem lại đúng sản phẩm định mua). Đề xuất: a.

## Nội dung

### 1. Schema từng file

`data/users.csv`: Một dòng cho một vòng (một khách mới).

| Cột | Kiểu | Ràng buộc và căn cứ | Dùng ở |
|---|---|---|---|
| `name` | Chuỗi UTF-8 | Bắt buộc (FR-01). Họ + đệm + tên tiếng Việt có dấu, dài nhất 18 ký tự | Bước 1 `POST /api/register` |
| `email` | Chuỗi | Định dạng `user@domain` (FR-01), duy nhất trong file: `w3u000001@example.test` tới `w3u050000@example.test`. Tên miền `.test` dành cho thử nghiệm, không phải địa chỉ thật | Bước 1, 2; assertion bước 2, 3 |
| `password` | Chuỗi | FR-01: 12 ký tự, có chữ hoa, chữ thường, chữ số, ký tự đặc biệt trong `@$!%*?&`. Không có chuỗi `${` (JMeter sẽ hiểu là biến) | Bước 1, 2 |
| `shipping_address` | Chuỗi UTF-8 | Có dấu phẩy nên bọc ngoặc kép. Dài nhất 58 ký tự. Số nhà ngẫu nhiên, tên đường có thật nhưng không gắn với người thật | Bước 7 `POST /api/checkout` |

`data/products.csv`: Một dòng cho một vòng, dùng lại khi hết file.

| Cột | Kiểu | Ràng buộc và căn cứ | Dùng ở |
|---|---|---|---|
| `view_id` | Số nguyên 1 đến 5 | Id có sẵn sau seed (`database.js:98-102`) | Bước 4 `GET /api/products/:id` |
| `buy_id` | Số nguyên 1 đến 5, khác `view_id` | Như trên. Id chẵn (2, 4) trả `price` dạng chuỗi: 40 trên 100 dòng | Bước 5, 6; assertion bước 4, 5 |
| `quantity` | Số nguyên 1 đến 3 | FR-06: Số nguyên dương, tối thiểu 1. Tổng lớn nhất 45.000.000 × 3 = 135.000.000, trong giới hạn số nguyên 32 bit | Bước 6 (body), bước 7 (`total_amount`) |

Phân bố thực tế trong `products.csv` (script in ra):

| Id | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| `view_id` | 35 | 25 | 15 | 15 | 10 |
| `buy_id` | 35 | 25 | 15 | 15 | 10 |

`quantity`: 1 có 30 dòng, 2 có 29 dòng, 3 có 41 dòng (ngẫu nhiên theo seed, không ép đều).

Lệch phân bố theo slide trang 18 ("hot keys, skew"): Sản phẩm 1 được xem và mua nhiều nhất. Với 5 sản phẩm và SQLite cache gần hết, phân bố lệch không đổi nhiều thời gian đọc; nó làm `.jtl` giống một shop thật hơn và giữ đủ id chẵn để kiểm cách xử lý `price` dạng chuỗi.

### 2. Số dòng và cách dùng

CSV Data Set (bước `plan` dựng theo bảng này):

| File | Đường dẫn trong plan | `variableNames` | `quotedData` | `recycle` | `stopThread` | `shareMode` | Đặt ở |
|---|---|---|---|---|---|---|---|
| `users.csv` | `../data/users.csv` | Trống (đọc từ dòng tiêu đề) | `true` | `false` | `true` | `shareMode.all` | Cấp Test Plan |
| `products.csv` | `../data/products.csv` | Trống | `true` | `true` | `false` | `shareMode.all` | Cấp Test Plan |

Đường dẫn tính từ thư mục `test-plans/`. Cả hai file dùng `fileEncoding` UTF-8.

Vì sao 50.000 dòng đủ (số vòng lấy từ `01_workload.md` mục 5, số mẫu / 8):

| Kịch bản | Số vòng ước tính | Còn dư |
|---|---|---|
| Load | khoảng 2.000 | 48.000 |
| Stress | khoảng 20.000 | 30.000 |
| Spike | khoảng 3.000 | 47.000 |
| Soak ở 800 thread | khoảng 42.000 | 8.000 (khoảng 19%) |

Mỗi lần chạy restart backend và đọc lại từ dòng đầu (GĐ-01), nên chỉ cần đủ cho từng lần chạy, không cộng dồn. Nếu Soak cần trên khoảng 900 thread thì `01_workload.md` mục 5 đã chốt giảm thời gian giữ về 10 phút; số vòng khi đó vẫn dưới 50.000 tới khoảng 1.200 thread (0,44 × 1.200 × (60 + 600) / 8 khoảng 43.600). Vượt mức đó thì chạy lại script với `USER_ROWS` lớn hơn.

`products.csv` 100 dòng dùng lại theo vòng tròn; mỗi 100 vòng lặp lại đúng phân bố trên. Dữ liệu sản phẩm không cần duy nhất.

### 3. Script sinh dữ liệu

Lệnh (từ thư mục gốc dự án):

```
python -I data/gen_data.py
```

Kết quả khi chạy (2026-11-30 13:28):

```
users.csv: 50000 dòng, email duy nhất, mật khẩu đạt FR-01
products.csv: 100 dòng, view_id khác buy_id
  view_id: {1: 35, 2: 25, 3: 15, 4: 15, 5: 10}
  buy_id: {1: 35, 2: 25, 3: 15, 4: 15, 5: 10}
  quantity: {1: 30, 2: 29, 3: 41}
```

Đã kiểm sau khi sinh: Chạy hai lần cho cùng MD5 (`users.csv` `ca2ce007157cf4a666c2d2bbf8db63be`, `products.csv` `be19adb235018160ffa1fda57e62c9ba`); UTF-8 không BOM; xuống dòng LF (0 ký tự CR); `users.csv` 5.649.372 byte, 50.001 dòng kể cả tiêu đề; 50.000 dòng có trường bọc ngoặc kép (cột địa chỉ); không dòng nào chứa `${`.

Script tự kiểm và dừng nếu sai: Email trùng, mật khẩu không đạt FR-01, `view_id` trùng `buy_id`, id ngoài 1 đến 5.

File: `data/gen_data.py`

```python
"""Sinh dữ liệu CSV cho workflow W3 (khách mới đăng ký rồi mua).

Chạy từ thư mục gốc dự án:  python -I data/gen_data.py
Ghi ra cùng thư mục với script: users.csv, products.csv (UTF-8 không BOM, xuống dòng LF).
Seed cố định nên chạy lại ra đúng hai file như cũ.
"""
import csv
import random
import re
import sys
from collections import Counter
from pathlib import Path

SEED = 23120061
USER_ROWS = 50_000          # > 42.000 vòng của Soak 800 thread (01_workload.md mục 5, mục 8)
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


def users(rng):
    rows = []
    for i in range(1, USER_ROWS + 1):
        name = f"{rng.choice(HO)} {rng.choice(DEM)} {rng.choice(TEN)}"
        quan, tp = rng.choice(QUAN)
        address = f"{rng.randint(1, 300)} {rng.choice(DUONG)}, Phường {rng.randint(1, 15)}, {quan}, {tp}"
        rows.append([name, f"w3u{i:06d}@example.test", make_password(rng), address])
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
    u = users(rng)
    p = products(rng)

    assert len({r[1] for r in u}) == len(u), "email trùng"
    assert all(PASSWORD_RE.match(r[2]) for r in u), "mật khẩu không đạt FR-01"
    assert all(r[0] != r[1] for r in p), "view_id trùng buy_id"
    assert all(1 <= r[0] <= 5 and 1 <= r[1] <= 5 for r in p), "id ngoài 1..5"

    write(out / "users.csv", ["name", "email", "password", "shipping_address"], u)
    write(out / "products.csv", ["view_id", "buy_id", "quantity"], p)

    print(f"users.csv: {len(u)} dòng, email duy nhất, mật khẩu đạt FR-01")
    print(f"products.csv: {len(p)} dòng, view_id khác buy_id")
    print("  view_id:", dict(sorted(Counter(r[0] for r in p).items())))
    print("  buy_id:", dict(sorted(Counter(r[1] for r in p).items())))
    print("  quantity:", dict(sorted(Counter(r[2] for r in p).items())))


if __name__ == "__main__":
    main()
```

Ba dòng đầu của `data/users.csv` (file đầy đủ do script sinh, không chép vào đây):

```csv
name,email,password,shipping_address
Huỳnh Anh Giang,w3u000001@example.test,4RKkBzw3*9Hx,"200 Lý Thường Kiệt, Phường 2, Quận 5, TP.HCM"
Đỗ Hữu Sơn,w3u000002@example.test,iZo9kpQ!fN3N,"142 Điện Biên Phủ, Phường 6, Quận Ba Đình, Hà Nội"
Dương Hữu Hiếu,w3u000003@example.test,TFP@s6!X83tY,"193 Hai Bà Trưng, Phường 9, Quận 5, TP.HCM"
```

File: `data/products.csv`

```csv
view_id,buy_id,quantity
1,4,3
4,2,2
2,1,3
3,1,3
5,1,2
2,1,2
3,1,2
2,1,3
1,2,1
4,1,1
3,1,1
1,2,2
1,3,2
3,2,1
2,1,1
4,2,2
1,2,3
1,2,2
1,3,2
5,4,1
2,1,3
1,4,2
1,3,3
2,1,2
2,1,3
4,2,3
3,5,3
2,4,2
3,1,1
2,1,3
2,1,3
5,2,3
2,1,2
4,2,3
1,4,2
1,2,1
1,4,1
1,2,1
2,3,1
1,4,2
2,1,1
1,3,2
5,1,2
2,5,2
1,3,3
5,1,3
2,4,3
1,3,3
4,1,3
1,5,3
1,2,1
3,1,3
2,1,1
3,4,3
2,3,1
5,2,2
1,5,3
4,1,3
2,3,3
1,5,1
1,2,1
3,1,3
3,1,1
1,2,1
5,1,1
1,3,2
4,1,2
2,4,1
1,2,3
1,2,3
1,3,3
1,2,3
1,5,3
1,2,1
1,5,1
3,1,2
2,3,1
5,2,1
2,1,3
3,1,1
4,2,3
4,2,2
1,5,2
1,3,3
2,4,3
5,4,3
4,1,1
5,1,2
3,1,2
4,5,2
2,4,3
2,5,1
3,1,1
4,1,3
2,3,3
4,3,3
1,2,1
1,4,2
4,2,3
3,4,2
```

### 4. Dữ liệu cần có trước khi chạy

- Backend vừa restart: Có đủ 5 sản phẩm id 1 đến 5 (seed), bảng `users` chỉ có 2 tài khoản seed, không có email `w3u...`.
- Không cần đăng ký trước tài khoản nào: Mỗi vòng tự đăng ký ở bước 1. Không cần setUp Thread Group.
- Hai file CSV nằm ở `data/`, plan ở `test-plans/`, chạy JMeter từ thư mục gốc dự án.

### 5. Việc để bước sau

- `plan`: Dựng CSV Data Set theo bảng mục 2; HTTP Request Defaults `contentEncoding` UTF-8.
- `review`: Kiểm `name` tiếng Việt và `shipping_address` có dấu phẩy lưu đúng (xem body của `GET /api/users/me` và `GET /api/orders/:id` trong lần chạy thử); kiểm cột `allThreads` không tụt do hết dòng.
