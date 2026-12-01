"""Quyết định một commit của eshop-sut có cần chạy kiểm thử hiệu năng không, và chạy tầng nào.

Đọc `git diff -U0 <base> <head>` của repo eshop-sut, xếp từng thay đổi vào một tầng:
- Tầng 0 (bỏ qua): Chỉ đổi frontend, tài liệu, hoặc route backend không thuộc workflow W3. Nightly vẫn chạy smoke.
- Tầng 1 (smoke): Đổi route của W3 nhưng phần đổi không có câu lệnh DB.
- Tầng 2 (smoke + tải 960 thread): Đổi phần dùng chung của server.js (middleware, cấu hình server), database.js,
  package.json / package-lock.json, hoặc đổi route W3 có câu lệnh DB. Lý do: Điểm nghẽn đo được ở Stress nằm ở
  đường ghi SQLite (analysis/04_analysis.md, GT-01), nên thay đổi chạm DB phải chạy thêm ở mức vận hành 960 thread (NT-01, NT-02).
- Tầng 3 (đủ bộ Stress, Spike, Soak): Không quyết ở đây; chạy khi gắn tag phát hành hoặc chạy tay.

Route được xác định lại từ server.js của chính commit head (dòng `app.get("/api/...")`), nên số dòng không cần sửa
tay khi mã đổi.

Chạy:
  python decide.py --repo ../eshop-sut --base 2f9bf2b --head 85af3ba
  python decide.py --repo ../eshop-sut --base HEAD~1 --head HEAD --json
Mã thoát: 0 (bỏ qua), 10, 20 (tầng cần chạy), 3 (lỗi).
"""
import argparse
import json
import re
import subprocess
import sys

sys.stdout.reconfigure(encoding="utf-8")

W3 = {
    "POST /api/register", "POST /api/login", "GET /api/users/me", "GET /api/products/:id",
    "POST /api/cart", "POST /api/checkout", "GET /api/orders/:id",
}
SERVER = "backend/server.js"
DB_FILES = {"backend/database.js"}
DEP_FILES = {"backend/package.json", "backend/package-lock.json"}
ROUTE_RE = re.compile(r'^\s*app\.(get|post|put|delete|patch)\(\s*["\'](/api/[^"\']+)["\']')
DB_RE = re.compile(r"\bdb\.(run|get|all|each|exec|prepare|serialize)\b|\b(SELECT|INSERT|UPDATE|DELETE|PRAGMA)\b")
HUNK_RE = re.compile(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@")


def git(repo, *args):
    r = subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True, encoding="utf-8")
    if r.returncode != 0:
        sys.exit(f"git {' '.join(args)}: {r.stderr.strip()}")
    return r.stdout


def routes(source):
    """[(dòng bắt đầu, dòng kết thúc, 'METHOD /path')]; phần ngoài mọi route là phần dùng chung.

    Route kết thúc ở dòng `});` đầu tiên sát lề trái sau dòng khai báo (cách server.js của eshop-sut định dạng).
    """
    lines = source.splitlines()
    out = []
    for i, line in enumerate(lines, 1):
        if m := ROUTE_RE.match(line):
            end = next((j for j in range(i + 1, len(lines) + 1) if re.match(r"^\}\);?\s*$", lines[j - 1])), len(lines))
            out.append((i, end, f"{m.group(1).upper()} {m.group(2)}"))
    return out


def route_of(line, table):
    return next((name for start, end, name in table if start <= line <= end), None)


def hunks(diff_text):
    """{file: [(dòng đầu trong head, [dòng +/-])]} từ git diff -U0."""
    files, cur, body = {}, None, None
    for line in diff_text.splitlines():
        if line.startswith("+++ "):
            cur = line[6:] if line.startswith("+++ b/") else None
            files.setdefault(cur, [])
        elif line.startswith("--- ") and cur is None:
            pass
        elif (m := HUNK_RE.match(line)) and cur:
            body = []
            files[cur].append((int(m.group(1)), body))
        elif body is not None and line[:1] in "+-" and not line.startswith(("+++", "---")):
            body.append(line)
    return files


def decide(repo, base, head):
    changed = [f for f in git(repo, "diff", "--name-only", base, head).splitlines() if f]
    deleted = set(git(repo, "diff", "--name-only", "--diff-filter=D", base, head).splitlines())
    reasons, tier = [], 0
    server_src = git(repo, "show", f"{head}:{SERVER}") if SERVER in changed and SERVER not in deleted else ""
    table = routes(server_src) if server_src else []
    per_file = hunks(git(repo, "diff", "-U0", base, head, "--", SERVER)) if server_src else {}

    def bump(t, why):
        nonlocal tier
        tier = max(tier, t)
        reasons.append((t, why))

    for f in changed:
        if f in DB_FILES:
            bump(2, f"{f}: Đổi kết nối, schema hoặc PRAGMA của SQLite")
        elif f in DEP_FILES:
            bump(2, f"{f}: Đổi thư viện của backend")
        elif f == SERVER:
            if not server_src:
                bump(2, f"{f}: Bị xóa")
                continue
            for start, body in per_file.get(SERVER, []):
                name = route_of(start, table)
                has_db = any(DB_RE.search(l[1:]) for l in body)
                if name is None:
                    bump(2, f"{f}:{start}: Phần dùng chung (middleware, cấu hình, khởi động server)")
                elif name in W3:
                    bump(2 if has_db else 1, f"{f}:{start}: Route {name} của W3" + (", có câu lệnh DB" if has_db else ""))
                else:
                    bump(0, f"{f}:{start}: Route {name}, ngoài W3")
        elif f.startswith("backend/"):
            bump(2, f"{f}: File backend khác, chưa phân loại được nên chạy tầng cao")
        else:
            bump(0, f"{f}: Không thuộc backend")
    return {"base": base, "head": head, "tier": tier, "changed": changed,
            "reasons": [{"tier": t, "why": w} for t, w in reasons]}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--repo", required=True)
    ap.add_argument("--base", required=True)
    ap.add_argument("--head", required=True)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    res = decide(a.repo, a.base, a.head)
    if a.json:
        print(json.dumps(res, ensure_ascii=False, indent=2))
    else:
        print(f"Commit {a.base}..{a.head}: Tầng {res['tier']}")
        skipped = [r for r in res["reasons"] if r["tier"] == 0]
        for r in res["reasons"]:
            if r["tier"] > 0 or len(skipped) <= 3:
                print(f"  [{r['tier']}] {r['why']}")
        if len(skipped) > 3:
            print(f"  [0] {len(skipped)} thay đổi không ảnh hưởng W3 (frontend, tài liệu, route ngoài W3)")
    sys.exit({0: 0, 1: 10, 2: 20}[res["tier"]])


if __name__ == "__main__":
    main()
