"""Kiểm tra máy móc cho test plan JMeter và file Markdown của skill. Không đánh giá nội dung thiết kế.

Lệnh:
  python check_jmx.py check test-plans/23120061_Load_20261129.jmx [plan khác ...] [--no-name-check]
      In tham số thread group, CSV, sampler, assertion, timer, listener của từng plan.
      ERROR: XML hỏng; sai tên file; CSV đường dẫn tuyệt đối hoặc không có file; HTTP request không có assertion
             trong phạm vi; token JWT viết thẳng; địa chỉ ngoài localhost; listener trùng loại giữa các plan;
             Module Controller không tìm thấy phần tử theo đường dẫn tên.
      WARN:  Không có timer (tính cả phần Module Controller gọi tới); body POST/PUT không dùng biến; cần plugin; View Results Tree giữ mọi response (không bật chỉ hiện lỗi); functional mode.
  python check_jmx.py same <work>/ai_raw/plan_load.md [--root .]
      File ghi ở dòng "File: `<đường dẫn>`" còn giống hệt khối code ngay sau không (bỏ qua khác biệt CRLF / LF).
  python check_jmx.py changes <work>/01_workload.md ...
      Bảng "Thay đổi so với bản AI": Đủ cột, giá trị Loại và Nhóm lỗi hợp lệ, cột "Vì sao AI sai" mở đầu đúng.
  python check_jmx.py format <file.md> ...
      Dấu bị cấm (– — ·) ngoài khối code; chữ thường ngay sau ": " (chỉ cảnh báo).

Mã thoát 1 nếu có ERROR.
"""
import argparse
import os
import re
import sys
import xml.etree.ElementTree as ET
from datetime import datetime

sys.stdout.reconfigure(encoding="utf-8")

NAME_RE = re.compile(r"^(?P<id>\d{8})_(?P<type>Load|Stress|Spike|Soak)_(?P<date>\d{8})\.jmx$")
JWT_RE = re.compile(r"eyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}")
LOCAL = {"localhost", "127.0.0.1", "::1", "[::1]"}
LISTENER_NAMES = {
    "ViewResultsFullVisualizer": "View Results Tree", "SummaryReport": "Summary Report",
    "StatVisualizer": "Aggregate Report", "TableVisualizer": "View Results in Table",
    "GraphVisualizer": "Graph Results", "RespTimeGraphVisualizer": "Response Time Graph",
    "StatGraphVisualizer": "Aggregate Graph", "AssertionVisualizer": "Assertion Results",
    "SimpleDataWriter": "Simple Data Writer", "ComparisonVisualizer": "Comparison Assertion Visualizer",
}
THREAD_GROUPS = {"ThreadGroup", "SetupThreadGroup", "PostThreadGroup"}

problems = {"ERROR": 0, "WARN": 0}


def say(level, msg):
    problems[level] = problems.get(level, 0) + 1
    print(f"  {level}: {msg}")


class Node:
    def __init__(self, el, children, enabled):
        self.el, self.children, self.enabled = el, children, enabled

    @property
    def tag(self):
        return self.el.tag

    @property
    def name(self):
        return self.el.get("testname", "")

    def prop(self, name, default=""):
        for p in self.el.iter():
            if p.get("name") == name:
                return (p.text or "").strip()
        return default


def build(hash_tree, parent_enabled=True):
    nodes, kids = [], list(hash_tree)
    i = 0
    while i < len(kids):
        el = kids[i]
        sub = kids[i + 1] if i + 1 < len(kids) and kids[i + 1].tag == "hashTree" else None
        enabled = parent_enabled and el.get("enabled", "true") != "false"
        nodes.append(Node(el, build(sub, enabled) if sub is not None else [], enabled))
        i += 2 if sub is not None else 1
    return nodes


def walk(nodes, scope=()):
    """Trả về (node, các node anh em và tổ tiên-anh em: phạm vi áp dụng của assertion / timer / config)."""
    for n in nodes:
        here = scope + (tuple(nodes),)
        yield n, here
        yield from walk(n.children, here)


def in_scope(node, scope, pred):
    if any(pred(c) and c.enabled for c in node.children):
        return True
    return any(pred(s) and s.enabled for level in scope for s in level if s is not node)


def is_assertion(n):
    return n.tag.endswith("Assertion")


def is_timer(n):
    return n.tag.endswith("Timer") or (n.tag == "TestAction" and n.prop("ActionProcessor.action") == "1")


def module_target(top, node):
    """Phần tử mà Module Controller gọi tới, tìm theo ModuleController.node_path; không thấy thì None."""
    path = [(p.text or "").strip() for prop in node.el.iter("collectionProp")
            if prop.get("name") == "ModuleController.node_path" for p in prop]
    # Phần tử đầu là nút gốc "Test Plan" của cây trong GUI, không có trong file .jmx.
    level, target = top, None
    for name in path[1:]:
        target = next((c for c in level if c.name == name), None)
        if target is None:
            return None
        level = target.children
    return target


def has_timer(nodes, top, seen=()):
    for c, _ in walk(nodes):
        if not c.enabled:
            continue
        if is_timer(c):
            return True
        if c.tag == "ModuleController":
            t = module_target(top, c)
            if t is not None and id(t) not in seen and has_timer(t.children, top, seen + (id(t),)):
                return True
    return False


def user_vars(nodes):
    out = {}
    for n, _ in walk(nodes):
        if n.tag in ("TestPlan", "Arguments") and n.enabled:
            for arg in n.el.iter("elementProp"):
                if arg.get("elementType") == "Argument":
                    k = v = ""
                    for p in arg:
                        if p.get("name") == "Argument.name":
                            k = (p.text or "").strip()
                        elif p.get("name") == "Argument.value":
                            v = (p.text or "").strip()
                    if k:
                        out[k] = v
    return out


def resolve(value, uvars):
    """Giá trị thật của domain: Thay ${var} bằng User Defined Variables; ${__P(name,default)} lấy default."""
    m = re.fullmatch(r"\$\{__P\(\s*[\w.]+\s*,\s*([^)]*)\)\}", value)
    if m:
        return resolve(m.group(1).strip(), uvars)
    m = re.fullmatch(r"\$\{(\w+)\}", value)
    if m and m.group(1) in uvars:
        return resolve(uvars[m.group(1)], uvars)
    return value


def check_plan(path, name_check):
    print(f"\n== {path}")
    base = os.path.basename(path)
    if name_check:
        m = NAME_RE.match(base)
        if not m:
            say("ERROR", f"Tên file không theo {{MSSV 8 số}}_{{Load|Stress|Spike|Soak}}_{{YYYYMMDD}}.jmx: {base}")
        else:
            try:
                datetime.strptime(m.group("date"), "%Y%m%d")
            except ValueError:
                say("ERROR", f"Ngày trong tên file không hợp lệ: {m.group('date')}")
    try:
        root = ET.parse(path).getroot()
    except ET.ParseError as e:
        say("ERROR", f"XML hỏng: {e}")
        return set()
    if root.tag != "jmeterTestPlan":
        say("ERROR", "Phần tử gốc không phải jmeterTestPlan")
        return set()
    print(f"  Lưu bằng JMeter {root.get('jmeter', '?')}")
    nodes = build(root.find("hashTree"))
    uvars = user_vars(nodes)
    raw = open(path, encoding="utf-8").read()
    jmx_dir = os.path.dirname(os.path.abspath(path))

    if JWT_RE.search(raw):
        say("ERROR", "Có chuỗi giống token JWT viết thẳng trong plan; token phải lấy bằng extractor lúc chạy")
    for cls in sorted(set(re.findall(r'testclass="((?:kg\.apc|com\.blazemeter)[\w.]*)"', raw))):
        say("WARN", f"Cần plugin ngoài JMeter chuẩn: {cls}")

    listeners, samplers, has_timer_tg = set(), 0, {}
    for n, scope in walk(nodes):
        if n.tag == "TestPlan" and n.prop("TestPlan.functional_mode") == "true":
            say("WARN", "TestPlan bật Functional Test Mode: Ghi toàn bộ response, nặng khi chạy tải")
        if n.tag in THREAD_GROUPS or n.tag.endswith("ThreadGroup"):
            state = "" if n.enabled else " (TẮT)"
            loops = "mãi" if n.prop("LoopController.continue_forever") == "true" and n.prop("LoopController.loops") == "-1" else n.prop("LoopController.loops")
            sched = n.prop("ThreadGroup.scheduler") == "true"
            print(f"  Thread group `{n.name}` [{n.tag}]{state}: threads={n.prop('ThreadGroup.num_threads')}, "
                  f"ramp-up={n.prop('ThreadGroup.ramp_time')}s, loops={loops}, "
                  f"scheduler={'có' if sched else 'không'}"
                  + (f", duration={n.prop('ThreadGroup.duration')}s, delay={n.prop('ThreadGroup.delay')}s" if sched else "")
                  + f", lỗi sampler thì {n.prop('ThreadGroup.on_sample_error') or 'continue'}")
            if n.enabled and n.tag != "SetupThreadGroup" and n.tag != "PostThreadGroup":
                has_timer_tg[n.name] = has_timer(n.children, nodes) or in_scope(n, scope, is_timer)
        if not n.enabled:
            continue
        if n.tag == "ModuleController":
            t = module_target(nodes, n)
            if t is None:
                path = " / ".join((p.text or "").strip() for p in n.el.iter("stringProp"))
                say("ERROR", f"Module Controller `{n.name}` không tìm thấy `{path}` (đổi tên Test Plan hoặc phần tử?)")
            else:
                print(f"  Module Controller `{n.name}`: Gọi `{t.name}` [{t.tag}]")
        if n.tag == "CSVDataSet":
            fn = n.prop("filename")
            print(f"  CSV `{n.name}`: file={fn}, biến={n.prop('variableNames') or '(dòng đầu)'}, "
                  f"bỏ dòng đầu={n.prop('ignoreFirstLine') or 'false'}, recycle={n.prop('recycle')}, "
                  f"stopThread={n.prop('stopThread')}, share={n.prop('shareMode')}")
            if re.match(r"^([A-Za-z]:[\\/]|/|\\\\)", fn):
                say("ERROR", f"CSV dùng đường dẫn tuyệt đối: {fn}")
            elif "${" in fn:
                print(f"  (Không kiểm được file CSV vì có biến: {fn})")
            elif not os.path.isfile(os.path.join(jmx_dir, fn)):
                say("ERROR", f"Không có file CSV `{fn}` tính từ thư mục của plan ({jmx_dir})")
        if n.tag == "ConfigTestElement" or n.tag == "HTTPSamplerProxy":
            dom = n.prop("HTTPSampler.domain")
            real = resolve(dom, uvars) if dom else ""
            if real and "${" not in real and real.lower() not in LOCAL:
                say("ERROR", f"`{n.name}` gọi tới địa chỉ ngoài localhost: {dom} = {real}")
        if n.tag == "HTTPSamplerProxy":
            samplers += 1
            method = n.prop("HTTPSampler.method") or "GET"
            print(f"  Request `{n.name}`: {method} {n.prop('HTTPSampler.path')}")
            if not in_scope(n, scope, is_assertion):
                say("ERROR", f"`{n.name}` không có assertion nào trong phạm vi")
            if method in ("POST", "PUT", "PATCH"):
                body = " ".join((p.text or "") for p in n.el.iter("stringProp") if p.get("name") == "Argument.value")
                if body.strip() and "${" not in body:
                    say("WARN", f"`{n.name}` có body không dùng biến nào (dữ liệu viết thẳng?)")
        if n.tag == "ResultCollector":
            kind = LISTENER_NAMES.get(n.el.get("guiclass", ""), n.el.get("guiclass", "?"))
            listeners.add(kind)
            fn = n.prop("filename")
            print(f"  Listener `{n.name}`: {kind}" + (f", ghi file {fn}" if fn else ""))
            if kind == "View Results Tree" and n.prop("ResultCollector.error_logging") != "true":
                say("WARN", "View Results Tree giữ mọi response trong bộ nhớ; khi chạy tải nên chỉ hiện lỗi "
                            "hoặc chạy non-GUI")
    for tg, ok in has_timer_tg.items():
        if not ok:
            say("WARN", f"Thread group `{tg}` không có timer (think-time) nào")
    if samplers == 0:
        say("ERROR", "Không có HTTP Request nào")
    if not listeners:
        say("WARN", "Plan không có listener nào (đề yêu cầu mỗi plan một loại listener / report view)")
    return listeners


def cmd_check(a):
    seen = {}
    for p in a.plans:
        for kind in check_plan(p, not a.no_name_check):
            seen.setdefault(kind, []).append(os.path.basename(p))
    if len(a.plans) > 1:
        print("\n== Listener giữa các plan")
        for kind, plans in seen.items():
            print(f"  {kind}: {', '.join(plans)}")
            if len(plans) > 1:
                say("ERROR", f"Loại listener `{kind}` lặp ở {len(plans)} plan; đề yêu cầu mỗi plan một loại khác nhau")


def cmd_same(a):
    text = open(a.md, encoding="utf-8").read()
    pairs = re.findall(r"^File: `([^`]+)`\s*\n+(`{3,})[^\n]*\n(.*?)\n\2\s*$", text, re.M | re.S)
    if not pairs:
        say("ERROR", f"{a.md}: Không có khối code nào đứng sau dòng File: `...`")
    for path, _, code in pairs:
        full = os.path.join(a.root, path)
        if not os.path.isfile(full):
            say("ERROR", f"{path}: Không có file")
            continue
        cur = open(full, encoding="utf-8").read().replace("\r\n", "\n").rstrip("\n")
        if cur == code.replace("\r\n", "\n").rstrip("\n"):
            print(f"  GIỐNG: {path}")
        else:
            print(f"  KHÁC: {path} (đã sửa so với bản AI)")


CH_COLS = ["Vị trí", "Thay đổi", "Loại", "Nhóm lỗi", "Vì sao AI sai / bỏ sót", "Lý do hoặc căn cứ"]
KINDS = {"Sai", "Thiếu", "Thừa", "Mơ hồ", "Quyết định của SV"}
GROUPS = {"Workload", "Ramp-up / think-time", "Thread / thời lượng", "Ngưỡng", "Assertion yếu / thiếu",
          "Khóa tài khoản", "Dữ liệu / CSV", "Tương quan (token, id)", "Listener / báo cáo", "Cấu hình JMeter",
          "Phân tích số liệu", "Khác"}
WHY = ("Prompt", "Giới hạn model", "Đặc thù endpoint")


def cells(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


def cmd_changes(a):
    for f in a.files:
        print(f"\n== {f}")
        lines = open(f, encoding="utf-8").read().splitlines()
        found = 0
        for i, line in enumerate(lines):
            if line.startswith("|") and "Vì sao AI sai" in line:
                found += 1
                head = cells(line)
                if head != CH_COLS:
                    say("ERROR", f"Dòng {i + 1}: Cột phải là {' | '.join(CH_COLS)}")
                    continue
                j, rows = i + 2, 0
                while j < len(lines) and lines[j].startswith("|"):
                    c = cells(lines[j])
                    rows += 1
                    if len(c) != len(CH_COLS):
                        say("ERROR", f"Dòng {j + 1}: {len(c)} cột, cần {len(CH_COLS)}")
                    else:
                        kind, grp, why, reason = c[2], c[3], c[4], c[5]
                        if kind not in KINDS:
                            say("ERROR", f"Dòng {j + 1}: Loại `{kind}` không thuộc {sorted(KINDS)}")
                        if grp not in GROUPS:
                            say("ERROR", f"Dòng {j + 1}: Nhóm lỗi `{grp}` không thuộc {sorted(GROUPS)}")
                        if kind != "Quyết định của SV" and not why.startswith(WHY):
                            say("ERROR", f"Dòng {j + 1}: Cột Vì sao phải mở đầu bằng {' / '.join(WHY)}")
                        if not reason:
                            say("ERROR", f"Dòng {j + 1}: Thiếu lý do hoặc căn cứ (ai phát hiện, căn cứ gì)")
                    j += 1
                print(f"  Bảng ở dòng {i + 1}: {rows} dòng thay đổi")
        if not found:
            say("WARN", "Không có bảng \"Thay đổi so với bản AI\"")


def strip_code(text):
    text = re.sub(r"^(`{3,}|~{3,}).*?^\1\s*$", "", text, flags=re.M | re.S)
    return re.sub(r"`[^`\n]*`", "", text)


def cmd_format(a):
    for f in a.files:
        print(f"\n== {f}")
        for i, line in enumerate(strip_code(open(f, encoding="utf-8").read()).splitlines(), 1):
            for ch in "–—·":
                if ch in line:
                    say("ERROR", f"Dòng ~{i}: Có dấu `{ch}`")
            if re.search(r"(?<![a-z]):\s+[a-zàáảãạăằắẳẵặâầấẩẫậđèéẻẽẹêềếểễệìíỉĩịòóỏõọôồốổỗộơờớởỡợùúủũụưừứửữựỳýỷỹỵ]", line) \
                    and not re.search(r"https?:", line):
                say("WARN", f"Dòng ~{i}: Chữ thường sau dấu hai chấm: {line.strip()[:80]}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check")
    c.add_argument("plans", nargs="+")
    c.add_argument("--no-name-check", action="store_true", help="Bỏ kiểm tên file (plan demo, plan thử)")
    s = sub.add_parser("same")
    s.add_argument("md")
    s.add_argument("--root", default=".")
    ch = sub.add_parser("changes")
    ch.add_argument("files", nargs="+")
    fm = sub.add_parser("format")
    fm.add_argument("files", nargs="+")
    a = ap.parse_args()
    {"check": cmd_check, "same": cmd_same, "changes": cmd_changes, "format": cmd_format}[a.cmd](a)
    print(f"\nKết quả: {problems['ERROR']} ERROR, {problems['WARN']} WARN")
    sys.exit(1 if problems["ERROR"] else 0)


if __name__ == "__main__":
    main()
