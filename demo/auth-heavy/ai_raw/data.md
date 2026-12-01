# Demo nhóm auth-heavy của W3 data: File CSV (bản AI)

- Bước: `data`
- Thời gian tạo: 2026-12-01 15:30 (UTC+7)
- Công cụ: Claude Code, model Claude Opus 5.5 (`claude-opus-5-5`), skill `performance-testing`
- Căn cứ: `demo/auth-heavy/01_workload.md` (mục 1, 3, 5, 8, 11); `design/02_review.md` mục Dữ liệu (W3); `data/gen_data.py` (W3); SRS FR-01; `eshop-sut/backend/database.js:89-93` (tài khoản seed); `.gitattributes`; `git config core.autocrlf`
- Đã sửa trước khi giao: Không

## Quyết định của sinh viên trước khi viết

| Câu | Chọn | Nội dung |
|---|---|---|
| 1 | A | Email tạo sẵn trong CSV, assertion so với biến CSV |
| 2 | B | 20.000 dòng |
| 3 | A | Script riêng `demo/auth-heavy/data/gen_data.py`, sinh `demo/auth-heavy/data/users.csv`, email `dau000001@example.test` |
| 4 | A | Tên tiếng Việt có dấu như W3 |

## Giả định

- GĐ-01: Restart backend trước mỗi lần chạy, kể cả chạy thử, theo quyết định CH-data-01 của W3 (`design/02_review.md` mục Dữ liệu). CSV luôn bắt đầu từ `dau000001`; không restart thì email lặp với lần trước, login trả tài khoản cũ và fail ở assertion `user.id` (đặc điểm 2 của `01_workload.md`). Plan không ghép tiền tố lúc chạy vào email.
- GĐ-02: JMeter đọc CSV theo UTF-8 (`fileEncoding` = `UTF-8`) và gửi body bằng UTF-8 (`contentEncoding` ở HTTP Request Defaults), như plan Load W3 đã chạy thử với tên có dấu (`design/02_review.md` mục Load, lần 3: Assertion `name` qua 8/8).

## Câu hỏi cho sinh viên

- CH-data-01: Kiểu xuống dòng của CSV khi lên git. Máy này có `core.autocrlf` = `true`; `.gitattributes` chỉ có `data/*.csv text eol=lf`, không phủ `demo/auth-heavy/data/`. Không thêm thì bản checkout trên Windows đổi sang CRLF, MD5 ghi trong bản review không còn khớp file lấy từ repo (JMeter vẫn đọc được CRLF). Phương án: a. Thêm dòng `demo/auth-heavy/data/*.csv text eol=lf` vào `.gitattributes`, commit riêng; b. Không thêm, ghi MD5 là của file vừa sinh. Đề xuất: a, như W3 (CH-data-02 của W3).

## 1. Schema

Một file `demo/auth-heavy/data/users.csv`, một dòng cho một vòng (một khách mới).

| Cột | Kiểu | Ràng buộc | Dùng ở |
|---|---|---|---|
| `name` | Chuỗi | Họ + đệm + tên tiếng Việt có dấu, bắt buộc (FR-01: Phải có Họ Tên); không có dấu phẩy, ngoặc kép | Body `POST /api/register`; assertion `GET /api/users/me` (`$.name`) |
| `email` | Chuỗi | `dau000001@example.test` tới `dau020000@example.test`; duy nhất; định dạng `user@domain` (FR-01); tên miền thử `example.test`; không trùng `admin@eshop.com`, `test@eshop.com` (seed) | Body `POST /api/register`, `POST /api/login`; assertion login (`$.user.email`) và `me` (`$.email`) |
| `password` | Chuỗi | 12 ký tự, có chữ hoa, chữ thường, chữ số và ký tự đặc biệt trong `@$!%*?&` (FR-01); không có `{`, nên không bao giờ có chuỗi `${` | Body `POST /api/register`, `POST /api/login` |

- Không có cột địa chỉ: Workflow demo không có checkout (`01_workload.md` mục 1).
- Bộ ký tự của mật khẩu chép từ W3, không có `I`, `O`, `l`, `0`, `1`. FR-01 không cấm các ký tự này; bỏ đi không làm mật khẩu sai FR-01.

## 2. Số dòng và cách dùng

- 20.000 dòng (câu 2), không kể dòng tiêu đề.
- Cận trên khi chạy bình thường: 100 × 240 / 5,5 ≈ 4.360 vòng (`01_workload.md` mục 8). 20.000 dòng gấp khoảng 4,6 lần.
- Ước tính số dòng dùng ở lần chạy chính thức: Khoảng 3.820 (số vòng bắt đầu, `01_workload.md` mục 5).
- Trường hợp backend chết giữa chừng: Thread lặp ngay không qua think-time (`startnextloop`) và đốt hàng nghìn dòng mỗi giây (`lessons.md`, 01/12/2026). Số dòng nào cũng hết; lần chạy đó phải chạy lại.

Cấu hình CSV Data Set cho bước `plan`:

| Thuộc tính | Giá trị | Vì sao |
|---|---|---|
| `filename` | `../data/users.csv` | Tính từ `demo/auth-heavy/test-plans/` |
| `fileEncoding` | `UTF-8` | Tên có dấu |
| `variableNames` | Trống | Đọc tên biến từ dòng tiêu đề `name,email,password` |
| `ignoreFirstLine` | `false` | Dòng tiêu đề đã dùng làm tên biến |
| `delimiter` | `,` | |
| `quotedData` | `true` | Giữ như W3; file không có giá trị nào cần bọc ngoặc kép nên bật hay tắt đều đọc như nhau |
| `recycle` | `false` | Email không được lặp trong một lần chạy (`01_workload.md` mục 8) |
| `stopThread` | `true` | Hết dòng thì thread dừng thay vì gửi email cũ |
| `shareMode` | `shareMode.all` | Mọi thread dùng chung một con trỏ, mỗi vòng một dòng mới |
| Đặt ở | Cấp Test Plan | Plan chỉ có một thread group, không có pha hồi phục cần file riêng |

## 3. Script sinh dữ liệu

File lớn hơn 200 dòng nên chép script, không chép CSV.

File: `demo/auth-heavy/data/gen_data.py`

```python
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
```

Lệnh (từ thư mục gốc `HW05`):

```
python -I demo/auth-heavy/data/gen_data.py
```

Kết quả khi AI chạy (hai lần liên tiếp, cùng MD5):

```
users.csv: 20000 dòng; email duy nhất, không trùng email seed, mật khẩu đạt FR-01
```

- `demo/auth-heavy/data/users.csv`: 20.001 dòng kể cả tiêu đề, 1.066.595 byte, MD5 `5d1de266c024822142c9dc06694ed2f7`, UTF-8 không BOM, xuống dòng LF (0 ký tự CR).

Mẫu `demo/auth-heavy/data/users.csv` (4 dòng đầu và dòng cuối):

```csv
name,email,password
Huỳnh Anh Giang,dau000001@example.test,RH!8tV9w3KnM
Vũ Hữu Châu,dau000002@example.test,9Q%7X3tpwxmR
Hoàng Thu Dũng,dau000003@example.test,Yng$HNGze589
Lý Đức Uyên,dau020000@example.test,L$rncVL@D5us
```

## 4. Dữ liệu cần có trước khi chạy

- Không cần tài khoản có sẵn: Mỗi vòng tự đăng ký (`01_workload.md` mục 3). Không cần setUp Thread Group.
- Backend vừa restart (GĐ-01): DB chỉ có 2 tài khoản seed, không email nào trùng CSV.
- File `demo/auth-heavy/data/users.csv` đã sinh. File có commit cùng bản AI, nên không cần chạy script trước khi chạy plan.

## 5. Việc để bước sau

- `plan`: Cấu hình CSV Data Set như bảng ở mục 2.
- `review`: Chạy thử non-GUI từ thư mục gốc; `jmeter.log` không có `FileNotFoundException`; mẫu đầu dùng email `dau000001` (mục kiểm đã thêm ở bản review dữ liệu của W3); assertion `name` qua với tên có dấu.
