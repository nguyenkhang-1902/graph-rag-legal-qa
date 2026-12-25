# Tasks: 004 — Phiên bản điều luật theo thời gian

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans. Steps use checkbox (`- [ ]`) syntax.
> Đọc kèm [spec.md](spec.md) và [plan.md](plan.md) (mục **Global Constraints** áp dụng cho mọi task).
> Lệnh test chuẩn: `python -m pytest <đường dẫn> -q` (chạy tại gốc repo). Mỗi task kết thúc bằng 1 commit.

> 🧪 **Hai luồng song song:** luồng **eval** (T012 → T018, chỉ cần văn bản chính thức + người duyệt) **bắt đầu ngay**, không chờ dựng kho — đáp án độc lập với hệ thống (spec §7.0). Luồng **code** đi T001 → T011, T013 → T017. Hai luồng gặp nhau ở T011 (SC-010) và T019–T020.

> 🔄 **Cập nhật 2026-12-14:** danh mục thay đổi đã duyệt (104 dòng) — phần dữ liệu T012 ✅; thêm FR-037 / SC-012 (luật đã ban hành chưa có hiệu lực → chỉ nằm trong khối lưu ý, ngày áp dụng không vượt hôm nay) và nhóm eval G. Các bổ sung đánh dấu **🔄** trong từng task. Xem `plan.md` mục "Cập nhật 2026-12-14".

Định dạng: `[ID] [P?] [Story]` — `[P]` = làm song song được (khác file, không phụ thuộc).

---

## Phase 0 — Setup

### T001 Nhánh + kho tách biệt v2

**Files:** Modify `docker-compose.yml` · Create `.env.v2.example` · Modify `.gitignore`

- [ ] **Step 1:** Tạo nhánh: `git checkout -b 004-temporal-versioning`
- [ ] **Step 2:** Thêm service Neo4j thứ hai vào `docker-compose.yml` (giữ nguyên service cũ):

```yaml
  neo4j-v2:
    image: neo4j:5
    container_name: graph-rag-legal-qa-neo4j-v2
    profiles: ["v2"]
    ports: ["7475:7474", "7688:7687"]
    environment:
      NEO4J_AUTH: neo4j/${NEO4J_PASSWORD:-changeme}
      NEO4J_server_memory_heap_max__size: 1G
      NEO4J_server_memory_pagecache_size: 512m
    volumes:
      - neo4j_v2_data:/data
```
và thêm `neo4j_v2_data:` vào khối `volumes:` cuối file.

- [ ] **Step 3:** Tạo `.env.v2.example`:

```dotenv
# Kho v2 (spec 004). Dùng: set -a; source .env.v2; set +a; <lệnh>
NEO4J_URI=bolt://localhost:7688
CHROMA_PERSIST_DIR=./chroma_db_v2
```
Thêm vào `.gitignore`: `.env.v2`, `chroma_db_v2/`, `data/build_report.json`.

- [ ] **Step 4:** Khởi động và kiểm: `docker compose --profile v2 up -d neo4j-v2` → mở `http://localhost:7475` thấy Neo4j Browser.
- [ ] **Step 5:** Commit: `chore: add isolated v2 Neo4j service and env template for temporal build`

---

## Phase 1 — Lõi thời gian (hàm thuần, TDD)

### T002 [P] Tiện ích ngày + cấu hình

**Files:** Create `app/temporal/__init__.py` (rỗng), `app/temporal/dates.py` · Modify `app/config.py` · Test `tests/temporal/test_dates.py`, `tests/temporal/__init__.py`

**Interfaces — Produces:** `OPEN_END: int`, `to_int(iso: str) -> int`, `to_iso(d: int) -> str`, `fmt_vn(d: int) -> str`, `add_months(d: int, months: int) -> int`; `config.TRANSITION_WARNING_MONTHS: int`, `config.TEMPORAL_COVERAGE_START: str`.

- [ ] **Step 1: Test**

```python
# tests/temporal/test_dates.py
from app.temporal.dates import OPEN_END, add_months, fmt_vn, to_int, to_iso

def test_roundtrip():
    assert to_int("2025-07-01") == 20250701
    assert to_iso(20250701) == "2025-07-01"

def test_fmt_vn_and_open_end():
    assert fmt_vn(20250701) == "01/07/2025"
    assert OPEN_END == 99991231

def test_add_months_clamps_day():
    assert add_months(20251231, -24) == 20231231
    assert add_months(20250331, -1) == 20250228
```
- [ ] **Step 2:** `python -m pytest tests/temporal/test_dates.py -q` → FAIL (ModuleNotFoundError).
- [ ] **Step 3: Implement**

```python
# app/temporal/dates.py
"""Ngay luu dang so nguyen YYYYMMDD de Chroma loc khoang duoc ($lte/$gt chi nhan so)."""
import calendar
from datetime import date

OPEN_END = 99991231


def to_int(iso: str) -> int:
    return int(iso[:10].replace("-", ""))


def to_iso(d: int) -> str:
    s = str(d)
    return f"{s[:4]}-{s[4:6]}-{s[6:8]}"


def fmt_vn(d: int) -> str:
    s = str(d)
    return f"{s[6:8]}/{s[4:6]}/{s[:4]}"


def add_months(d: int, months: int) -> int:
    y, m, day = d // 10000, d // 100 % 100, d % 100
    total = y * 12 + (m - 1) + months
    y, m = divmod(total, 12)
    m += 1
    day = min(day, calendar.monthrange(y, m)[1])
    return y * 10000 + m * 100 + day


def today_int(today_iso: str) -> int:
    return to_int(today_iso or date.today().isoformat())
```
Trong `app/config.py` (cạnh `TEMPORAL_TODAY`):
```python
TRANSITION_WARNING_MONTHS: int = int(os.getenv("TRANSITION_WARNING_MONTHS", "24"))
TEMPORAL_COVERAGE_START: str = os.getenv("TEMPORAL_COVERAGE_START", "2016-01-01")
```
- [ ] **Step 4:** Chạy lại test → PASS. Chạy `python -m pytest tests/test_config.py -q` → PASS.
- [ ] **Step 5:** Commit: `feat(temporal): add integer date helpers and temporal config`

### T003 [P] Danh mục nguồn (manifest) thay danh sách URL trong code

**Files:** Create `app/temporal/manifest.py`, `data/corpus_manifest.json` · Modify `scripts/fetch_bhxh_corpus.py:95` · Test `tests/temporal/test_manifest.py`

**Interfaces — Produces:**
```python
@dataclass(frozen=True)
class ManifestEntry:
    url: str
    che_do: list[str]
    vai_tro: str                        # "goc" | "vbhn_kiem"
    thay_the_boi: str | None = None     # doc_id văn bản thay thế toàn bộ
    ngay_hieu_luc: str | None = None    # ISO, ghi đè cấp văn bản
    ngay_het_hieu_luc: str | None = None
    ngay_hieu_luc_dieu: dict[str, str] = field(default_factory=dict)  # so_dieu -> ISO
    sua_doi: dict[str, str] = field(default_factory=dict)  # so_dieu (điều đi sửa) -> doc_id đích
    kiem_cho: str | None = None         # với vai_tro "vbhn_kiem": doc_id được đối chiếu
MANIFEST_PATH = Path("data/corpus_manifest.json")
def load_manifest(path: Path = MANIFEST_PATH) -> list[ManifestEntry]
```

- [ ] **Step 1: Test**

```python
# tests/temporal/test_manifest.py
import json
import pytest
from app.temporal.manifest import load_manifest

def test_load_minimal_and_full(tmp_path):
    p = tmp_path / "m.json"
    p.write_text(json.dumps([
        {"url": "u1", "che_do": ["y_te"]},
        {"url": "u2", "che_do": [], "vai_tro": "goc", "sua_doi": {"1": "25-2008-qh12"},
         "ngay_hieu_luc": "2025-07-01"},
    ]), encoding="utf-8")
    a, b = load_manifest(p)
    assert a.vai_tro == "goc" and a.sua_doi == {}
    assert b.sua_doi == {"1": "25-2008-qh12"} and b.ngay_hieu_luc == "2025-07-01"

def test_unknown_key_rejected(tmp_path):
    p = tmp_path / "m.json"
    p.write_text(json.dumps([{"url": "u", "che_do": [], "typo_key": 1}]), encoding="utf-8")
    with pytest.raises(ValueError, match="typo_key"):
        load_manifest(p)

def test_repo_manifest_loads():
    entries = load_manifest()
    assert len(entries) >= 24 and all(e.url.startswith("https://vbpl.vn/") for e in entries)
```
- [ ] **Step 2:** Chạy test → FAIL.
- [ ] **Step 3: Implement** `app/temporal/manifest.py`:

```python
"""Danh muc nguon van ban (file du lieu, nguoi duyet sua duoc) - spec 004 FR-010."""
import json
from dataclasses import dataclass, field, fields
from pathlib import Path

MANIFEST_PATH = Path("data/corpus_manifest.json")


@dataclass(frozen=True)
class ManifestEntry:
    url: str
    che_do: list[str]
    vai_tro: str = "goc"
    thay_the_boi: str | None = None
    ngay_hieu_luc: str | None = None
    ngay_het_hieu_luc: str | None = None
    ngay_hieu_luc_dieu: dict[str, str] = field(default_factory=dict)
    sua_doi: dict[str, str] = field(default_factory=dict)
    kiem_cho: str | None = None


_KEYS = {f.name for f in fields(ManifestEntry)}


def load_manifest(path: Path = MANIFEST_PATH) -> list[ManifestEntry]:
    rows = json.loads(Path(path).read_text(encoding="utf-8"))
    out = []
    for row in rows:
        unknown = set(row) - _KEYS
        if unknown:
            raise ValueError(f"manifest: khoa khong hop le {sorted(unknown)} tai {row.get('url')}")
        out.append(ManifestEntry(**row))
    return out
```
Tạo `data/corpus_manifest.json` bằng script một lần (chép nguyên 24 mục hiện tại):
```bash
python -c "import json; from scripts.fetch_bhxh_corpus import BHXH_CORPUS_URLS as U; json.dump(U, open('data/corpus_manifest.json','w',encoding='utf-8'), ensure_ascii=False, indent=2)"
```
Rồi trong `scripts/fetch_bhxh_corpus.py` thay khối literal `BHXH_CORPUS_URLS: list[dict] = [...]` bằng (giữ tên biến cho tương thích các caller cũ — chỉ lấy văn bản `vai_tro == "goc"`):
```python
from app.temporal.manifest import load_manifest

BHXH_CORPUS_URLS: list[dict] = [
    {"url": e.url, "che_do": e.che_do, **({"ngay_hieu_luc": e.ngay_hieu_luc} if e.ngay_hieu_luc else {})}
    for e in load_manifest() if e.vai_tro == "goc"
]
```
Giữ lại các comment lịch sử (văn bản đã gỡ) bằng cách chuyển sang `specs/004-temporal-versioning/research.md` mục "Lịch sử danh mục".
- [ ] **Step 4:** `python -m pytest tests/temporal/test_manifest.py tests/scripts -q` → PASS (các test cũ của `test_build_corpus` vẫn xanh).
- [ ] **Step 5:** Commit: `feat(temporal): move corpus source list to a reviewed JSON manifest`

### T004 Tách luật sửa đổi thành bản vá

> 🔄 **Bổ sung test bắt buộc (2026-12-14) — dữ liệu thật đã gặp:**
> - Điều sửa đổi **không phải Điều 1** và **một luật sửa nhiều luật**: Luật Dân số 113/2025 Điều 29 sửa Luật BHXH; Luật 52/2026 Điều 1 sửa BLLĐ, Điều 5 sửa Luật Việc làm → đích lấy từ tiêu đề **từng Điều** ("Sửa đổi, bổ sung một số điều của <tên luật>").
> - **Bãi bỏ cả loạt Điều**: "Bãi bỏ các Điều 24, 27, 29, … của Luật …" (Luật 53/2026 Điều 1 khoản 33) → nhiều `repeal_article`.
> - **Thay cụm từ tại nhiều Điều** ("thay cụm từ 'Bộ Lao động – Thương binh và Xã hội' bằng 'Bộ Nội vụ' tại các Điều …") → nhiều `replace_phrase`.
> - **Số hiệu đích ghi nhầm** (Luật 113/2025 ghi "41/2024/QH14") → phân giải theo tên + năm khi số hiệu không khớp kho; ghi cảnh báo vào báo cáo build.
> - Luật 46/2014 có **lộ trình** (một khoản áp dụng từ 2015, 2016, 2021) → nhiều `Patch` cùng đích, khác `effective`.

**Files:** Create `app/temporal/amendments.py` · Test `tests/temporal/test_amendments.py`

**Interfaces — Produces:**
```python
@dataclass(frozen=True)
class Patch:
    action: str            # replace_article | replace_clause | replace_point | insert_clause | insert_point
                           # | insert_article | repeal_article | repeal_clause | repeal_point | replace_phrase
    target_doc_id: str
    so_dieu: str           # "22" hoặc "22a"
    so_khoan: str | None
    diem: str | None       # "a".."đ"
    new_text: str          # nội dung mới (không ngoặc kép); "" với repeal
    after: str | None      # mốc chèn: số khoản / chữ điểm / số điều đứng trước
    old_phrase: str | None # replace_phrase
    source_article_id: str
    effective: int         # YYYYMMDD
@dataclass
class ParseResult:
    patches: list[Patch]
    unparsed: list[str]    # câu hướng dẫn không khớp mẫu nào (spec FR-013)
def parse_amendment_article(text: str, *, source_article_id: str, target_doc_id: str, effective: int) -> ParseResult
```

- [ ] **Step 1: Test** (đoạn trích thật từ Luật 51/2024 Điều 1 + các mẫu còn lại):

```python
# tests/temporal/test_amendments.py
from app.temporal.amendments import parse_amendment_article

KW = dict(source_article_id="51-2024-qh15_dieu-1", target_doc_id="25-2008-qh12", effective=20250701)

REAL = '''Sửa đổi, bổ sung một số điều của Luật Bảo hiểm y tế
1. Bổ sung khoản 9 vào sau khoản 8 Điều 2 như sau:

"9. Mức tham chiếu là mức tiền do Chính phủ quyết định.".

2. Sửa đổi, bổ sung khoản 2 Điều 3 như sau:

"2. Mức đóng bảo hiểm y tế được xác định theo tỷ lệ phần trăm của tiền lương tháng.".

3. Sửa đổi, bổ sung một số khoản của Điều 6 như sau:

a) Sửa đổi, bổ sung khoản 1 như sau:

"1. Ban hành theo thẩm quyền chính sách về bảo hiểm y tế;";

b) Bổ sung khoản 1a vào sau khoản 1 như sau:

"1a. Quy định mức tham chiếu;".
'''

def test_real_excerpt_parses_all_instructions():
    r = parse_amendment_article(REAL, **KW)
    assert r.unparsed == []
    acts = [(p.action, p.so_dieu, p.so_khoan, p.after) for p in r.patches]
    assert acts == [
        ("insert_clause", "2", "9", "8"),
        ("replace_clause", "3", "2", None),
        ("replace_clause", "6", "1", None),
        ("insert_clause", "6", "1a", "1"),
    ]
    assert r.patches[1].new_text.startswith("2. Mức đóng") and not r.patches[1].new_text.endswith('"')
    assert all(p.effective == 20250701 and p.target_doc_id == "25-2008-qh12" for p in r.patches)

def test_replace_whole_article_and_point():
    text = ('1. Sửa đổi, bổ sung Điều 22 như sau:\n"Điều 22. Mức hưởng\n1. Nội dung mới."\n'
            '2. Sửa đổi điểm b khoản 1 Điều 12 như sau:\n"b) Người lao động mới;"\n')
    r = parse_amendment_article(text, **KW)
    assert [(p.action, p.so_dieu, p.so_khoan, p.diem) for p in r.patches] == [
        ("replace_article", "22", None, None), ("replace_point", "12", "1", "b")]
    assert r.patches[0].new_text.startswith("Điều 22. Mức hưởng")

def test_insert_article_repeal_and_phrase():
    text = ('1. Bổ sung Điều 22a vào sau Điều 22 như sau:\n"Điều 22a. Điều mới\nNội dung."\n'
            '2. Bãi bỏ khoản 3 Điều 15 và Điều 16.\n'
            '3. Thay thế cụm từ "mức lương cơ sở" bằng cụm từ "mức tham chiếu" tại khoản 1 Điều 13, Điều 14.\n')
    r = parse_amendment_article(text, **KW)
    got = [(p.action, p.so_dieu, p.so_khoan, p.after, p.old_phrase, p.new_text) for p in r.patches]
    assert got == [
        ("insert_article", "22a", None, "22", None, "Điều 22a. Điều mới\nNội dung."),
        ("repeal_clause", "15", "3", None, None, ""),
        ("repeal_article", "16", None, None, None, ""),
        ("replace_phrase", "13", "1", None, "mức lương cơ sở", "mức tham chiếu"),
        ("replace_phrase", "14", None, None, "mức lương cơ sở", "mức tham chiếu"),
    ]

def test_unknown_instruction_is_reported_not_dropped():
    r = parse_amendment_article('1. Điều chỉnh tên Chương III như sau:\n"Chương III. Tên mới"\n', **KW)
    assert r.patches == [] and r.unparsed == ["Điều chỉnh tên Chương III như sau:"]
```
- [ ] **Step 2:** Chạy → FAIL.
- [ ] **Step 3: Implement**

```python
# app/temporal/amendments.py
"""Tach dieu luat sua doi thanh ban va (spec 004 FR-013). Quy tac/regex, KHONG LLM:
van ban sua doi viet theo mau ky thuat lap phap co dinh; cau khong khop -> unparsed."""
import re
from dataclasses import dataclass, field

_VERB = r"(?:Sửa đổi|Bổ sung|Bãi bỏ|Thay thế|Thay cụm từ)"
_ITEM_RE = re.compile(r"^(\d+)\.\s+", re.M)
_SUB_RE = re.compile(rf"^([a-zđ])\)\s+(?={_VERB})", re.M)
_NUM = r"(\d+[a-z]?)"
_OF_DIEU = rf"(?:\s+(?:của\s+)?Điều\s+{_NUM})?"
_CONTAINER_RE = re.compile(rf"một số (?:khoản|điểm)(?: của)? Điều {_NUM}")
_LOC_RE = re.compile(rf"(?:điểm ([a-zđ]) )?(?:khoản {_NUM} )?(?:của )?Điều {_NUM}")
_PATTERNS = [
    ("insert_article", re.compile(rf"^Bổ sung Điều {_NUM} vào sau Điều {_NUM}")),
    ("insert_point", re.compile(rf"^Bổ sung điểm ([a-zđ]) vào sau điểm ([a-zđ]) khoản {_NUM}{_OF_DIEU}")),
    ("insert_clause", re.compile(rf"^Bổ sung khoản {_NUM} vào sau khoản {_NUM}{_OF_DIEU}")),
    ("replace_point", re.compile(rf"^Sửa đổi(?:, bổ sung)? điểm ([a-zđ]) khoản {_NUM}{_OF_DIEU}")),
    ("replace_clause", re.compile(rf"^Sửa đổi(?:, bổ sung)? khoản {_NUM}{_OF_DIEU}")),
    ("replace_article", re.compile(rf"^Sửa đổi(?:, bổ sung)? Điều {_NUM}")),
]
_REPEAL_RE = re.compile(r"^Bãi bỏ (.+)")
_PHRASE_RE = re.compile(r'^(?:Thay thế|Thay) cụm từ ["“](.+?)["”] bằng cụm từ ["“](.+?)["”] (?:tại|ở) (.+)')
_QUOTED_RE = re.compile(r'["“](.*)["”]', re.S)


@dataclass(frozen=True)
class Patch:
    action: str
    target_doc_id: str
    so_dieu: str
    so_khoan: str | None
    diem: str | None
    new_text: str
    after: str | None
    old_phrase: str | None
    source_article_id: str
    effective: int


@dataclass
class ParseResult:
    patches: list[Patch] = field(default_factory=list)
    unparsed: list[str] = field(default_factory=list)


def _outside_quotes(text: str, pos: int) -> bool:
    # Noi dung moi nam trong ngoac kep co the co dong "1. ..." - khong duoc coi la muc huong dan moi.
    before = text[:pos]
    return before.count('"') % 2 == 0 and before.count("“") <= before.count("”")


def _split(text: str, rx: re.Pattern) -> list[str]:
    starts = [m.start() for m in rx.finditer(text) if _outside_quotes(text, m.start())]
    return [text[a:b].strip() for a, b in zip(starts, starts[1:] + [len(text)])]


def _quoted(body: str) -> str | None:
    m = _QUOTED_RE.search(body)
    return m.group(1).strip() if m else None


def _parse_one(chunk: str, ctx_dieu: str | None, base: dict, out: ParseResult) -> None:
    header, _, body = chunk.partition("\n")
    header = re.sub(r"^(?:\d+\.|[a-zđ]\))\s+", "", header).strip()
    mk = lambda **kw: out.patches.append(Patch(**{**base, "so_khoan": None, "diem": None,
                                                  "new_text": "", "after": None, "old_phrase": None, **kw}))
    if m := _PHRASE_RE.match(header):
        for diem, khoan, dieu in _LOC_RE.findall(m.group(3)):
            mk(action="replace_phrase", so_dieu=dieu, so_khoan=khoan or None, diem=diem or None,
               old_phrase=m.group(1), new_text=m.group(2))
        return
    if m := _REPEAL_RE.match(header):
        locs = _LOC_RE.findall(m.group(1))
        if not locs:
            out.unparsed.append(header)
        for diem, khoan, dieu in locs:
            action = "repeal_point" if diem else "repeal_clause" if khoan else "repeal_article"
            mk(action=action, so_dieu=dieu, so_khoan=khoan or None, diem=diem or None)
        return
    for action, rx in _PATTERNS:
        if m := rx.match(header):
            new_text = _quoted(body)
            if new_text is None:
                break
            g = m.groups()
            if action == "insert_article":
                mk(action=action, so_dieu=g[0], after=g[1], new_text=new_text)
            elif action == "insert_point":
                mk(action=action, so_dieu=g[3] or ctx_dieu, so_khoan=g[2], diem=g[0], after=g[1], new_text=new_text)
            elif action == "insert_clause":
                mk(action=action, so_dieu=g[2] or ctx_dieu, so_khoan=g[0], after=g[1], new_text=new_text)
            elif action == "replace_point":
                mk(action=action, so_dieu=g[2] or ctx_dieu, so_khoan=g[1], diem=g[0], new_text=new_text)
            elif action == "replace_clause":
                mk(action=action, so_dieu=g[1] or ctx_dieu, so_khoan=g[0], new_text=new_text)
            else:
                mk(action=action, so_dieu=g[0], new_text=new_text)
            return
    out.unparsed.append(header)


def parse_amendment_article(text: str, *, source_article_id: str, target_doc_id: str, effective: int) -> ParseResult:
    base = {"target_doc_id": target_doc_id, "source_article_id": source_article_id, "effective": effective}
    out = ParseResult()
    for item in _split(text, _ITEM_RE):
        header = item.partition("\n")[0]
        container = _CONTAINER_RE.search(header)
        subs = _split(item.partition("\n")[2], _SUB_RE) if container else []
        if container and subs:
            for sub in subs:
                _parse_one(sub, container.group(1), base, out)
        else:
            _parse_one(item, None, base, out)
    return out
```
> Lưu ý cho người thực thi: nếu test thật lộ biến thể câu chữ khác (vd "Sửa đổi, bổ sung điểm a và điểm b khoản 2"), **thêm 1 ca test từ đoạn trích thật trước**, rồi mới mở rộng regex. Không nới regex "cho chắc" mà không có ca test.
- [ ] **Step 4:** Chạy → PASS.
- [ ] **Step 5:** Commit: `feat(temporal): parse amending articles into structured patches`

### T005 Ghép phiên bản Điều từ bản vá

**Files:** Create `app/temporal/versions.py` · Test `tests/temporal/test_versions.py`

**Interfaces:**
- Consumes: `Patch` (T004), `OPEN_END` (T002), `structure_parser.Article` (`article_id`, `so_dieu: int`, `full_text`, `clauses: list[Clause(so_khoan:int, noi_dung)]`).
- Produces:
```python
@dataclass
class ArticleSnapshot:
    article_id: str; doc_id: str; so_dieu: str; heading: str
    clauses: dict[str, str]      # so_khoan -> nội dung (KHÔNG kèm "K. "), giữ thứ tự
    intro: str = ""              # Điều không chia khoản
    def render(self) -> str
@dataclass(frozen=True)
class DocSpan: doc_id: str; tu: int; den: int
@dataclass(frozen=True)
class Version:
    version_id: str; article_id: str; doc_id: str; so_dieu: str
    tu: int; den: int; nguon: str; text: str
    sua_doi_boi: str = ""        # doc_id văn bản sửa đổi
    sua_doi_tu_dieu: str = ""    # article_id điều sửa đổi (nguồn quan hệ AMENDS)
def snapshot_from_article(article, doc_id: str) -> ArticleSnapshot
def apply_patch(snap: ArticleSnapshot, patch: Patch) -> ArticleSnapshot | None   # None = Điều bị bãi bỏ
def build_versions(snapshots: dict[str, ArticleSnapshot], spans: dict[str, DocSpan],
                   patches: list[Patch], article_start: dict[str, int] | None = None
                   ) -> tuple[list[Version], list[str]]   # (versions, errors)
```

- [ ] **Step 1: Test**

```python
# tests/temporal/test_versions.py
from app.temporal.amendments import Patch
from app.temporal.dates import OPEN_END
from app.temporal.versions import ArticleSnapshot, DocSpan, apply_patch, build_versions

def snap(so="3", clauses=None):
    return ArticleSnapshot(article_id=f"25-2008-qh12_dieu-{so}", doc_id="25-2008-qh12", so_dieu=so,
                           heading="Nguyên tắc", clauses=clauses or {"1": "Cũ một.", "2": "Cũ hai."})

def patch(action, so_dieu="3", so_khoan=None, new_text="", after=None, diem=None, old=None, eff=20250701):
    return Patch(action=action, target_doc_id="25-2008-qh12", so_dieu=so_dieu, so_khoan=so_khoan, diem=diem,
                 new_text=new_text, after=after, old_phrase=old, source_article_id="51-2024-qh15_dieu-1",
                 effective=eff)

SPANS = {"25-2008-qh12": DocSpan("25-2008-qh12", 20090701, OPEN_END)}

def test_render_numbers_clauses():
    assert snap().render() == "Điều 3. Nguyên tắc\n1. Cũ một.\n2. Cũ hai."

def test_replace_clause_strips_number_prefix():
    s = apply_patch(snap(), patch("replace_clause", so_khoan="2", new_text="2. Mới hai."))
    assert s.clauses == {"1": "Cũ một.", "2": "Mới hai."}

def test_insert_clause_keeps_order_and_repeal():
    s = apply_patch(snap(), patch("insert_clause", so_khoan="1a", after="1", new_text="1a. Chèn."))
    assert list(s.clauses) == ["1", "1a", "2"]
    s = apply_patch(s, patch("repeal_clause", so_khoan="1a"))
    assert list(s.clauses) == ["1", "2"]
    assert apply_patch(s, patch("repeal_article")) is None

def test_replace_point_and_phrase():
    s = snap(clauses={"1": "Gồm:\na) Một;\nb) Hai cũ;\nc) Ba."})
    s = apply_patch(s, patch("replace_point", so_khoan="1", diem="b", new_text="b) Hai mới;"))
    assert s.clauses["1"] == "Gồm:\na) Một;\nb) Hai mới;\nc) Ba."
    s = apply_patch(s, patch("replace_phrase", so_khoan="1", old="Một", new_text="Một'"))
    assert "a) Một';" in s.clauses["1"]

def test_build_versions_splits_at_effective_date():
    versions, errors = build_versions({"a": snap()}, SPANS,
                                      [patch("replace_clause", so_khoan="2", new_text="2. Mới hai.")])
    assert errors == []
    v1, v2 = sorted(versions, key=lambda v: v.tu)
    assert (v1.tu, v1.den, v1.nguon) == (20090701, 20250701, "goc")
    assert (v2.tu, v2.den, v2.nguon, v2.sua_doi_boi, v2.sua_doi_tu_dieu) == (
        20250701, OPEN_END, "sua_doi", "51-2024-qh15", "51-2024-qh15_dieu-1")
    assert (v1.sua_doi_boi, v1.sua_doi_tu_dieu) == ("", "")
    assert v2.version_id == "25-2008-qh12_dieu-3@20250701" and "Mới hai." in v2.text

def test_replaced_document_closes_all_versions():
    spans = {"25-2008-qh12": DocSpan("25-2008-qh12", 20090701, 20260101)}
    versions, _ = build_versions({"a": snap()}, spans, [])
    assert [(v.tu, v.den) for v in versions] == [(20090701, 20260101)]

def test_insert_article_starts_at_effective_and_missing_target_is_error():
    versions, errors = build_versions({"a": snap()}, SPANS, [
        patch("insert_article", so_dieu="3a", after="3", new_text="Điều 3a. Mới\nNội dung."),
        patch("replace_clause", so_dieu="99", so_khoan="1", new_text="1. X."),
    ])
    new = [v for v in versions if v.article_id.endswith("dieu-3a")]
    assert [(v.tu, v.den) for v in new] == [(20250701, OPEN_END)]
    assert errors == ["ban va tro toi Dieu khong ton tai: 25-2008-qh12_dieu-99 (51-2024-qh15_dieu-1)"]

def test_article_start_override():
    versions, _ = build_versions({"a": snap()}, SPANS, [], article_start={"25-2008-qh12_dieu-3": 20100101})
    assert versions[0].tu == 20100101
```
- [ ] **Step 2:** Chạy → FAIL.
- [ ] **Step 3: Implement**

```python
# app/temporal/versions.py
"""Ghep phien ban Dieu tu ban va (spec 004 FR-014). Moi moc ngay hieu luc cua ban va
-> dong phien ban dang mo, mo phien ban moi. Khong xoa noi dung cu (FR-005)."""
import re
from dataclasses import dataclass, field, replace
from itertools import groupby

from app.temporal.amendments import Patch
from app.temporal.dates import OPEN_END

_VBPL_NOISE = "Điều khoản được sửa đổi, bổ sung"
_NUM_PREFIX = re.compile(r"^\s*\d+[a-z]?\.\s*")
_ARTICLE_HEAD = re.compile(r"^\s*Điều\s+\d+[a-z]?\.\s*(.*)$")


@dataclass
class ArticleSnapshot:
    article_id: str
    doc_id: str
    so_dieu: str
    heading: str
    clauses: dict[str, str] = field(default_factory=dict)
    intro: str = ""

    def render(self) -> str:
        lines = [f"Điều {self.so_dieu}. {self.heading}".rstrip()]
        if self.intro:
            lines.append(self.intro)
        lines += [f"{k}. {v}" for k, v in self.clauses.items()]
        return "\n".join(lines)


@dataclass(frozen=True)
class DocSpan:
    doc_id: str
    tu: int
    den: int


@dataclass(frozen=True)
class Version:
    version_id: str
    article_id: str
    doc_id: str
    so_dieu: str
    tu: int
    den: int
    nguon: str
    text: str
    sua_doi_boi: str = ""
    sua_doi_tu_dieu: str = ""


def _clean(text: str) -> str:
    return "\n".join(l for l in text.replace(_VBPL_NOISE, "").splitlines() if l.strip()).strip()


def snapshot_from_article(article, doc_id: str) -> ArticleSnapshot:
    heading = article.full_text.split("\n", 1)[0].strip()
    clauses = {str(c.so_khoan): _clean(c.noi_dung) for c in article.clauses}
    intro = "" if clauses else _clean(article.full_text.split("\n", 1)[1] if "\n" in article.full_text else "")
    return ArticleSnapshot(article.article_id, doc_id, str(article.so_dieu), heading, clauses, intro)


def _replace_point(text: str, diem: str, new: str | None) -> str:
    lines, out, skip = text.split("\n"), [], False
    for line in lines:
        if re.match(rf"^{diem}\)\s", line):
            skip = True
            if new is not None:
                out.append(new)
            continue
        if skip and re.match(r"^[a-zđ]\)\s", line):
            skip = False
        if not skip:
            out.append(line)
    return "\n".join(out)


def _insert_after(d: dict[str, str], after: str | None, key: str, value: str) -> dict[str, str]:
    items = list(d.items())
    idx = next((i + 1 for i, (k, _) in enumerate(items) if k == after), len(items))
    return dict(items[:idx] + [(key, value)] + items[idx:])


def apply_patch(snap: ArticleSnapshot, p: Patch) -> ArticleSnapshot | None:
    c = dict(snap.clauses)
    if p.action == "repeal_article":
        return None
    if p.action == "replace_article":
        new = ArticleSnapshot(snap.article_id, snap.doc_id, snap.so_dieu, snap.heading)
        head, _, body = p.new_text.partition("\n")
        m = _ARTICLE_HEAD.match(head)
        new.heading = m.group(1) if m else snap.heading
        parts = re.split(r"\n(?=\d+[a-z]?\.\s)", "\n" + body)
        for part in filter(None, (x.strip() for x in parts)):
            k = re.match(r"(\d+[a-z]?)\.", part)
            if k:
                new.clauses[k.group(1)] = _NUM_PREFIX.sub("", part, count=1)
            else:
                new.intro = part
        return new
    if p.action == "replace_clause":
        c[p.so_khoan] = _NUM_PREFIX.sub("", p.new_text, count=1)
    elif p.action == "insert_clause":
        c = _insert_after(c, p.after, p.so_khoan, _NUM_PREFIX.sub("", p.new_text, count=1))
    elif p.action == "repeal_clause":
        c.pop(p.so_khoan, None)
    elif p.action in ("replace_point", "repeal_point"):
        c[p.so_khoan] = _replace_point(c.get(p.so_khoan, ""), p.diem, p.new_text if p.action == "replace_point" else None)
    elif p.action == "insert_point":
        body = c.get(p.so_khoan, "")
        lines = body.split("\n")
        idx = max((i for i, l in enumerate(lines) if l.startswith(f"{p.after})")), default=len(lines) - 1)
        lines.insert(idx + 1, p.new_text)
        c[p.so_khoan] = "\n".join(lines)
    elif p.action == "replace_phrase":
        keys = [p.so_khoan] if p.so_khoan else list(c)
        for k in keys:
            if k in c:
                c[k] = c[k].replace(p.old_phrase, p.new_text)
        if not p.so_khoan:
            snap = replace(snap, intro=snap.intro.replace(p.old_phrase, p.new_text))
    return replace(snap, clauses=c)


def _version(aid: str, doc_id: str, snap: ArticleSnapshot, tu: int, den: int, src: str | None) -> Version:
    return Version(f"{aid}@{tu}", aid, doc_id, snap.so_dieu, tu, den, "sua_doi" if src else "goc",
                   snap.render(), src.split("_dieu-")[0] if src else "", src or "")


def build_versions(snapshots, spans, patches, article_start=None):
    article_start = article_start or {}
    by_id = {s.article_id: s for s in snapshots.values()}
    key = lambda p: f"{p.target_doc_id}_dieu-{p.so_dieu}"
    errors = [f"ban va tro toi Dieu khong ton tai: {key(p)} ({p.source_article_id})"
              for p in patches if p.action != "insert_article" and key(p) not in by_id]
    plist: dict[str, list[Patch]] = {}
    for p in sorted(patches, key=lambda p: (key(p), p.effective)):
        plist.setdefault(key(p), []).append(p)
    inserted = {aid for aid, ps in plist.items() if aid not in by_id and ps[0].action == "insert_article"}

    versions: list[Version] = []
    for aid in sorted(set(by_id) | inserted):
        doc_id = aid.split("_dieu-")[0]
        span = spans[doc_id]
        ps = plist.get(aid, [])
        if aid in by_id:
            cur, tu, src = by_id[aid], article_start.get(aid, span.tu), None
        else:
            first, ps = ps[0], ps[1:]
            cur = apply_patch(ArticleSnapshot(aid, doc_id, first.so_dieu, ""), replace(first, action="replace_article"))
            tu, src = first.effective, first.source_article_id
        for eff, group in groupby(ps, key=lambda p: p.effective):
            group = list(group)
            if cur is None or eff >= span.den:
                break
            if eff > tu:
                versions.append(_version(aid, doc_id, cur, tu, eff, src))
            for p in group:
                cur = apply_patch(cur, p) if cur is not None else None
            tu, src = eff, group[0].source_article_id
        if cur is not None and tu < span.den:
            versions.append(_version(aid, doc_id, cur, tu, span.den, src))
    return versions, errors
```
- [ ] **Step 4:** Chạy → PASS.
- [ ] **Step 5:** Commit: `feat(temporal): build dated article versions from amendment patches`

### T006 [P] Kiểm tra toàn vẹn phiên bản

**Files:** Create `app/temporal/validate.py` · Test `tests/temporal/test_validate.py`

**Interfaces — Produces:** `validate_versions(versions: list[Version], spans: dict[str, DocSpan]) -> list[str]` (rỗng = hợp lệ).

- [ ] **Step 1: Test**

```python
# tests/temporal/test_validate.py
from app.temporal.dates import OPEN_END
from app.temporal.validate import validate_versions
from app.temporal.versions import DocSpan, Version

S = {"d": DocSpan("d", 20200101, OPEN_END)}
def v(tu, den, aid="d_dieu-1"):
    return Version(f"{aid}@{tu}", aid, "d", "1", tu, den, "goc", "x")

def test_contiguous_ok():
    assert validate_versions([v(20200101, 20250701), v(20250701, OPEN_END)], S) == []

def test_overlap_gap_empty_and_missing_start():
    errs = validate_versions([v(20200101, 20250801), v(20250701, OPEN_END),
                              v(20200101, 20200101, "d_dieu-2"), v(0, OPEN_END, "d_dieu-3")], S)
    assert any("chong lan" in e for e in errs)
    assert any("khoang rong" in e and "d_dieu-2" in e for e in errs)
    assert any("thieu ngay bat dau" in e and "d_dieu-3" in e for e in errs)

def test_gap_detected():
    assert any("ho" in e for e in validate_versions([v(20200101, 20210101), v(20220101, OPEN_END)], S))
```
- [ ] **Step 2:** Chạy → FAIL.
- [ ] **Step 3: Implement**

```python
# app/temporal/validate.py
"""Kiem toan ven phien ban (spec 004 FR-015) - loi nao cung chan dung kho."""
from collections import defaultdict


def validate_versions(versions, spans) -> list[str]:
    errors: list[str] = []
    by_article = defaultdict(list)
    for v in versions:
        by_article[v.article_id].append(v)
    for aid, vs in by_article.items():
        vs.sort(key=lambda v: v.tu)
        for v in vs:
            if v.tu <= 0:
                errors.append(f"{aid}: thieu ngay bat dau")
            elif v.tu >= v.den:
                errors.append(f"{aid}: khoang rong {v.tu}..{v.den}")
        for a, b in zip(vs, vs[1:]):
            if b.tu < a.den:
                errors.append(f"{aid}: chong lan {a.version_id} / {b.version_id}")
            elif b.tu > a.den:
                errors.append(f"{aid}: ho {a.den}..{b.tu}")
        span = spans.get(vs[0].doc_id)
        if span and vs[-1].den > span.den:
            errors.append(f"{aid}: vuot qua ngay het hieu luc van ban {span.den}")
    return errors
```
- [ ] **Step 4:** PASS. **Step 5:** Commit: `feat(temporal): validate version intervals for overlaps, gaps and missing dates`

---

## Phase 2 — Dựng kho

### T007 [P] Ghi phiên bản vào Neo4j

**Files:** Modify `app/graph_store/upsert.py` · Test `tests/graph_store/test_version_upsert.py`

**Interfaces — Produces:**
`upsert_versions(client, versions: list[Version]) -> None` · `upsert_version_amends(client, versions: list[Version]) -> None` (tạo `(điều sửa đổi)-[:AMENDS {ngay}]->(phiên bản)` cho mọi `Version` có `sua_doi_tu_dieu`) · `mark_amending_articles(client, article_ids: list[str]) -> None`.


- [ ] **Step 1: Test** (mock `client.run`, kiểm Cypher + tham số theo pattern `tests/graph_store/test_upsert.py`):

```python
from unittest.mock import MagicMock
from app.graph_store.upsert import mark_amending_articles, upsert_version_amends, upsert_versions
from app.temporal.versions import Version

V = Version("d_dieu-1@20250701", "d_dieu-1", "d", "1", 20250701, 99991231, "sua_doi", "Điều 1. X\n1. Y",
            "s", "s_dieu-1")

def test_upsert_versions_merges_with_has_version():
    c = MagicMock(); upsert_versions(c, [V])
    q, kw = c.run.call_args.args[0], c.run.call_args.kwargs
    assert "MERGE (v:ArticleVersion {version_id: row.version_id})" in q and "HAS_VERSION" in q
    assert kw["rows"][0]["tu"] == 20250701 and len(kw["rows"][0]["preview"]) <= 200

def test_amends_only_for_amended_versions_and_mark():
    c = MagicMock()
    upsert_version_amends(c, [V, Version("d_dieu-2@1", "d_dieu-2", "d", "2", 1, 2, "goc", "x")])
    assert [r["version_id"] for r in c.run.call_args.kwargs["rows"]] == ["d_dieu-1@20250701"]
    mark_amending_articles(c, ["s_dieu-1"])
    assert "la_dieu_sua_doi = true" in c.run.call_args.args[0]
```
- [ ] **Step 2:** FAIL → **Step 3: Implement** (thêm cuối `upsert.py`):

```python
_VERSIONS_QUERY = (
    "UNWIND $rows AS row "
    "MERGE (a:Article {article_id: row.article_id}) "
    "ON CREATE SET a.so_dieu = row.so_dieu, a.is_external = false "
    "MERGE (v:ArticleVersion {version_id: row.version_id}) "
    "SET v.tu = row.tu, v.den = row.den, v.nguon = row.nguon, v.noi_dung_preview = row.preview "
    "MERGE (a)-[:HAS_VERSION]->(v)"
)
_VERSION_AMENDS_QUERY = (
    "UNWIND $rows AS row "
    "MATCH (s:Article {article_id: row.source}) MATCH (v:ArticleVersion {version_id: row.version_id}) "
    "MERGE (s)-[r:AMENDS]->(v) SET r.ngay = row.ngay"
)


def upsert_versions(client, versions) -> None:
    rows = [{"article_id": v.article_id, "so_dieu": v.so_dieu, "version_id": v.version_id, "tu": v.tu,
             "den": v.den, "nguon": v.nguon, "preview": v.text[:200]} for v in versions]
    client.run(_VERSIONS_QUERY, rows=rows)


def upsert_version_amends(client, versions) -> None:
    rows = [{"source": v.sua_doi_tu_dieu, "version_id": v.version_id, "ngay": v.tu}
            for v in versions if v.sua_doi_tu_dieu]
    client.run(_VERSION_AMENDS_QUERY, rows=rows)


def mark_amending_articles(client, article_ids) -> None:
    client.run("UNWIND $ids AS id MATCH (a:Article {article_id: id}) SET a.la_dieu_sua_doi = true", ids=article_ids)
```
- [ ] **Step 4:** PASS. **Step 5:** Commit: `feat(graph): persist ArticleVersion nodes and version-level AMENDS`

### T008 [P] Embed 1 vector/phiên bản

> 🔄 **RAM:** lần dựng kho ngày 2026-12-14 dùng ~15 GB RAM ở bước embed (văn bản dài: NĐ 188/2025 ~245.000 ký tự). Thêm step: sắp phiên bản theo độ dài, **giới hạn batch theo tổng ký tự** (vd ≤ 200.000 ký tự/batch, cấu hình `EMBED_MAX_BATCH_CHARS`), test hàm chia batch thuần; ghi RAM đỉnh vào research.md.

**Files:** Create `scripts/embed_versions.py` · Test `tests/ingest/test_embed_versions.py`

**Interfaces — Produces:** `embed_versions(versions: list[Version], doc_meta: dict[str, dict]) -> int`. Metadata mỗi vector (đúng tên, đúng kiểu — T013/T014 đọc lại):

| key | kiểu | ví dụ |
|---|---|---|
| `article_id` | str | `25-2008-qh12_dieu-3` |
| `doc_id` | str | `25-2008-qh12` |
| `so_dieu` | str | `3` |
| `so_hieu` | str | `25/2008/QH12` |
| `tu`, `den` | int | `20250701`, `99991231` |
| `nguon` | str | `goc` / `sua_doi` |
| `sua_doi_boi` | str | `51-2024-qh15` hoặc `""` |
| `thay_cho` | str | doc_id văn bản mà văn bản này thay thế toàn bộ, hoặc `""` |

- [ ] **Step 1: Test**

```python
from unittest.mock import MagicMock
import scripts.embed_versions as ev
from app.temporal.versions import Version

def test_embed_versions_ids_and_metadata(monkeypatch):
    up = MagicMock(); monkeypatch.setattr(ev.embedder, "upsert_embeddings", up)
    v = Version("d_dieu-1@20250701", "d_dieu-1", "d", "1", 20250701, 99991231, "sua_doi", "txt", "s", "s_dieu-1")
    n = ev.embed_versions([v], {"d": {"so_hieu": "1/2024/QH15", "thay_cho": "old"}})
    ids, texts, metas = up.call_args.args
    assert n == 1 and ids == ["d_dieu-1@20250701"] and texts == ["txt"]
    assert metas[0] == {"article_id": "d_dieu-1", "doc_id": "d", "so_dieu": "1", "so_hieu": "1/2024/QH15",
                        "tu": 20250701, "den": 99991231, "nguon": "sua_doi", "sua_doi_boi": "s", "thay_cho": "old"}
```
- [ ] **Step 2–4:** FAIL → implement → PASS:

```python
# scripts/embed_versions.py
"""Embed 1 vector/phien ban (spec 004 FR-003). Ngay dang int de Chroma loc khoang."""
from app.retrieval import embedder

_BATCH = 256


def embed_versions(versions, doc_meta) -> int:
    for i in range(0, len(versions), _BATCH):
        chunk = versions[i:i + _BATCH]
        metas = [{"article_id": v.article_id, "doc_id": v.doc_id, "so_dieu": v.so_dieu,
                  "so_hieu": doc_meta.get(v.doc_id, {}).get("so_hieu", v.doc_id), "tu": v.tu, "den": v.den,
                  "nguon": v.nguon, "sua_doi_boi": v.sua_doi_boi,
                  "thay_cho": doc_meta.get(v.doc_id, {}).get("thay_cho", "")} for v in chunk]
        embedder.upsert_embeddings([v.version_id for v in chunk], [v.text for v in chunk], metas)
    return len(versions)
```
- [ ] **Step 5:** Commit: `feat(ingest): embed one vector per article version with date metadata`

### T009 Pipeline dựng phiên bản + tích hợp `build_corpus`

**Files:** Create `scripts/build_versions.py` · Modify `scripts/build_corpus.py` (bước 4/7 và 7/7) · Test `tests/scripts/test_build_versions.py`

**Interfaces:**
- Consumes: `load_manifest` (T003), `parse_vbpl_content`, `_all_articles` (`app/ingest.py:139`), `_slug_from_url`, `so_hieu_from_slug`, `parse_amendment_article` (T004), `snapshot_from_article`/`build_versions`/`DocSpan` (T005), `validate_versions` (T006), `to_int`/`OPEN_END` (T002).
- Produces: `@dataclass BuildResult(versions: list[Version], spans: dict[str, DocSpan], doc_meta: dict[str, dict], amending_article_ids: list[str], unparsed: list[dict], errors: list[str], suspect_amending: list[str])` và `build_all_versions(raw_dir: Path, manifest: list[ManifestEntry]) -> BuildResult`.

Quy tắc trong `build_all_versions`:
1. Chỉ lấy mục `vai_tro == "goc"`; parse từng file `{slug}.txt` + sidecar `.tt.txt`.
2. `span.tu = to_int(entry.ngay_hieu_luc or doc.ngay_hieu_luc)` — thiếu → thêm lỗi `"<doc_id>: thieu ngay hieu luc"`.
3. `span.den`: nếu `thay_the_boi` → `tu` của văn bản thay thế; else `ngay_het_hieu_luc` (manifest hoặc parse) → `to_int`; else `OPEN_END`.
4. `doc_meta[doc_id] = {"so_hieu": ..., "thay_cho": <doc_id mà thay_the_boi == doc_id này>}`.
5. Điều có `so_dieu` trong `entry.sua_doi` → **điều sửa đổi**: chạy `parse_amendment_article(article.full_text, source_article_id=..., target_doc_id=entry.sua_doi[so_dieu], effective=to_int(ngay_hieu_luc_dieu.get(so_dieu) or span.tu))`, gom patch + `unparsed` (kèm `source_article_id`); **không** tạo snapshot cho điều này.
6. Điều khác → `snapshot_from_article`. Dòng đầu `full_text` khớp `^(Sửa đổi, bổ sung|Bãi bỏ)` mà **không** có trong `sua_doi` → `suspect_amending`.
7. `article_start` lấy từ `ngay_hieu_luc_dieu` của chính văn bản.
8. `build_versions(...)` rồi `validate_versions(...)`; nối mọi lỗi vào `errors`.

- [ ] **Step 1: Test** dùng thư mục tạm với 2 file `.txt` tối giản (một luật gốc 2 Điều, một luật sửa đổi 1 Điều theo mẫu ở T004) + manifest tạm; kiểm: số phiên bản, phiên bản điều bị sửa tách tại ngày, điều sửa đổi **không** có trong `versions`, nằm trong `amending_article_ids`; một manifest thiếu ngày → `errors` chứa `"thieu ngay hieu luc"`. (Lấy nội dung file theo đúng định dạng `data/raw/bhxh/*.txt` — mở một file thật để chép khung "Điều N. Tên\n1. ...".)
- [ ] **Step 2:** FAIL → **Step 3:** implement `scripts/build_versions.py` theo 8 quy tắc trên (≤ 150 dòng).
- [ ] **Step 4:** Sửa `scripts/build_corpus.py`:
  - Bước 4/7: thay `embed_bhxh_txt(paths)` bằng:
    ```python
    result = build_all_versions(RAW_DIR, load_manifest())
    Path("data/build_report.json").write_text(json.dumps({
        "versions": len(result.versions), "errors": result.errors, "unparsed": result.unparsed,
        "suspect_amending": result.suspect_amending}, ensure_ascii=False, indent=2), encoding="utf-8")
    if result.errors:
        raise SystemExit(f"TOAN VEN LOI ({len(result.errors)}) - xem data/build_report.json")
    upsert_versions(client, result.versions)
    upsert_version_amends(client, result.versions)
    mark_amending_articles(client, result.amending_article_ids)
    embed_versions(result.versions, result.doc_meta)
    ```
  - Bước 7/7 RECONCILE: so `collection.count()` với `len(result.versions)` (thay cho số Article). In thêm: số phiên bản `sua_doi`, số `unparsed`, số `suspect_amending`; nếu `unparsed` hoặc `suspect_amending` khác rỗng → in **"BẢN DỰNG CHƯA HOÀN CHỈNH"** (không dừng — spec US3 AS1).
- [ ] **Step 5:** `python -m pytest tests/scripts tests/temporal -q` → PASS. Commit: `feat(build): build versioned corpus with integrity gate and build report`

### T010 Thêm thế hệ luật liền trước + bổ sung ngày hiệu lực

**Files:** Modify `data/corpus_manifest.json` · Create `specs/004-temporal-versioning/research.md`

- [ ] **Step 1:** Tìm URL vbpl bằng công cụ có sẵn: `python -m scripts.discover_vbpl "<số hiệu>"` cho từng văn bản dưới đây; ghi URL + ngày hiệu lực đọc từ tab "Thuộc tính" vào manifest với `thay_the_boi`:

| Văn bản cũ | `thay_the_boi` | Ghi chú |
|---|---|---|
| Luật BHXH 58/2014/QH13 | `41-2024-qh15` | |
| Bộ luật Lao động 10/2012/QH13 | `45-2019-qh14` | |
| Luật Việc làm 38/2013/QH13 | `74-2025-qh15` | |
| Luật 46/2014/QH13 (sửa Luật BHYT) | — | `sua_doi` → `25-2008-qh12` cho Điều 1 (**bắt buộc**: bản 2008 trên vbpl đã có dấu "Điều khoản được sửa đổi, bổ sung" — phải kiểm bản gốc 2008 là bản nào). 🔄 Đã có URL: `…--36793` (đã thêm vào danh sách nguồn ở `d04ff4a`) |
| 🔄 Luật BHXH 41/2024 **bản gốc** | — | URL `…luat-bao-hiem-xa-hoi-so-41-2024-qh15--175027` làm nguồn phiên bản; văn bản hợp nhất 19/VBHN-VPQH/2026 chuyển sang `vai_tro: vbhn_kiem` |
| 🔄 Luật Dân số 113/2025/QH15 | — | `sua_doi` → `41-2024-qh15` (Điều 29; hiệu lực 2026-07-01) |
| 🔄 Luật Nhà giáo 73/2025/QH15 | — | `sua_doi` → `41-2024-qh15` (Điều 40 bổ sung Đ66 k3a; hiệu lực 2026-01-01) |
| 🔄 Luật Thanh tra 84/2025/QH15, Luật 142/2025/QH15 | — | `sua_doi` → `41-2024-qh15` (xác minh điều/khoản; có trong chú thích văn bản hợp nhất) |
| 🔄 Luật 52/2026/QH16 | — | `sua_doi` → `45-2019-qh14` (Điều 1), `74-2025-qh15` (Điều 5); hiệu lực **2027-03-01** (chưa có hiệu lực) |
| 🔄 Luật 53/2026/QH16 | — | `sua_doi` → `41-2024-qh15` (Điều 1); hiệu lực **2027-03-01**; khai báo `bai_bo_giao_chinh_phu: true` (cho lời lưu ý FR-037) |
| 🔄 NĐ 12/2022 → NĐ 283/2026; NĐ 219/2025 → NĐ 393/2026 | `283-2026-nd-cp`, `393-2026-nd-cp` | Chuyển khai báo `ngay_het_hieu_luc` tạm thời (commit `d04ff4a`) sang manifest `thay_the_boi` |
| NĐ 115/2015/NĐ-CP (BHXH bắt buộc) | NĐ hướng dẫn thay thế (xác minh trên vbpl) | |
| NĐ 05/2015/NĐ-CP (hướng dẫn BLLĐ 2012) | `145-2020-nd-cp` | |
| NĐ 28/2015/NĐ-CP (BHTN) | NĐ hướng dẫn thay thế (xác minh) | |

Văn bản không tìm được hoặc không xác minh được văn bản thay thế → **không thêm**, ghi vào research.md lý do.
- [ ] **Step 2:** Với 13 văn bản hiện thiếu `ngay_hieu_luc`: 🔄 nguyên nhân đã rõ — **13 file `.tt.txt` rỗng 0 byte**. Tải lại tab "Thuộc tính" (hoặc điền tay vào manifest, nguồn: `data/eval/temporal_change_catalog.json` mục `hieu_luc_van_ban` đã duyệt); thêm kiểm tra: sidecar rỗng **và** không có ghi đè → dừng build. Ghi nguồn từng ngày vào research.md.
- [ ] **Step 3:** Khai báo `sua_doi` cho **mọi** điều sửa đổi đã biết (14 điều ở 9 văn bản — danh sách lấy bằng regex tiêu đề `^(Sửa đổi, bổ sung|Bãi bỏ)` trên `data/raw/bhxh`), mỗi điều trỏ đúng văn bản đích. Điều sửa văn bản **không có trong kho** → bỏ khỏi `sua_doi`, ghi vào research.md (không phải lỗi).
- [ ] **Step 4:** `TEMPORAL_COVERAGE_START` = **2016-01-01 (đã chốt 2026-12-14)** → ghi vào `.env.v2.example` và research.md.
- [ ] **Step 5:** `python -m pytest tests/temporal/test_manifest.py -q` → PASS. Commit: `data: add previous-generation laws, effective dates and amendment targets to manifest`

### T011 Dựng kho v2 + cổng chất lượng dữ liệu (SC-006/007/008)

**Files:** Create `scripts/check_vbhn.py` · Test `tests/scripts/test_check_vbhn.py` · Modify `specs/004-temporal-versioning/research.md`

- [ ] **Step 1: Test + implement** `check_vbhn.compare(current: dict[str, str], vbhn: dict[str, str]) -> dict` — chuẩn hoá (gộp khoảng trắng, bỏ dấu ngoặc kép, bỏ `_VBPL_NOISE`) rồi so theo `so_dieu`: trả `{"khop": n, "lech": [so_dieu...], "ti_le": float}`. Test: 2 điều giống sau chuẩn hoá + 1 điều khác → `ti_le == 2/3`.
- [ ] **Step 2:** Thêm vào manifest các mục `vai_tro: "vbhn_kiem"` (VBHN của luật có sửa đổi, nếu vbpl có) với `kiem_cho`. `check_vbhn.main()` tải/parse VBHN, so với **phiên bản còn hiệu lực** (`den == OPEN_END`) của văn bản `kiem_cho`, ghi kết quả vào `data/build_report.json` mục `vbhn`.
- [ ] **Step 3: Dựng thật:**
```bash
cp .env.v2.example .env.v2
set -a; source .env.v2; set +a
python -m scripts.build_corpus --refresh
python -m scripts.check_vbhn
```
- [ ] **Step 4: Cổng** — ghi số vào research.md:
  - SC-006: `errors == []` (nếu không, build đã dừng).
  - SC-007: `unparsed == []` và `suspect_amending == []`, **hoặc** từng mục có giải thích được người duyệt (ghi research.md).
  - SC-008: `ti_le ≥ 0.95` cho từng luật có VBHN; mỗi điều lệch có giải thích.
  - **SC-010** (cần T012 xong): `python -m scripts.check_catalog_vs_versions` — với **mọi** dòng đã duyệt của danh mục thay đổi: phiên bản của Điều `cu` có `den == to_int(cu.hieu_luc_den) + 1 ngày` và Điều `moi` có phiên bản bắt đầu `tu == to_int(moi.hieu_luc_tu)`; mọi văn bản trong `hieu_luc_van_ban` có khoảng phiên bản khớp (lưu ý danh mục ghi ngày **cuối còn hiệu lực** — bao gồm; hệ thống dùng `den` **loại trừ**). 🔄 Bao gồm dòng `sap_hieu_luc` (phiên bản bắt đầu 20270301) và `phien_ban_ke_tiep` (BHXH-03); bỏ qua `dong_bi_loai`; dòng có `dieu_phu` kiểm cả Điều phụ. Ngưỡng **100%**; lệch nào cũng phải sửa bộ dựng kho **hoặc** sửa danh mục (kèm nguồn), không bỏ qua. Script: hàm thuần `compare(catalog: dict, versions_by_article: dict[str, list[dict]]) -> list[str]` + test (1 dòng khớp, 1 dòng lệch ngày, 1 Điều không có trong kho → 2 lỗi).
  - Soát tay: chọn ngẫu nhiên 20 phiên bản (seed 42) → xuất `data/eval/temporal/soat_tay_20.md` (văn bản, Điều, khoảng, nội dung) → **người dùng duyệt**, ghi kết quả.
- [ ] **Step 5:** Commit: `feat(build): add VBHN cross-check and record v2 data quality gates`

### T012 [P] Danh mục thay đổi độc lập (nguồn sự thật cho eval + SC-010) — **làm ngay, song song**

> ✅ **Dữ liệu đã xong 2026-12-14:** `data/eval/temporal_change_catalog.json` — 104 dòng đã duyệt (hồ sơ: `catalog-review.md`, `catalog-review-upcoming-AB.md`). **Còn lại:** Step 1–2 (code `check_change_catalog.py`), với các trường mới cần hỗ trợ: `dieu_phu` (list `{dieu, khoan}`), `quy_tac_rieng`, `phien_ban_ke_tiep`, `sap_hieu_luc`, `quy_tac_nghiep_vu`, `dong_bi_loai` (bỏ qua khi `load_catalog`). `in_force` phải xét cả phiên bản tương lai; thêm test: BHXH-03 tại 2027-03-01 → bên `phien_ban_ke_tiep`.

**Files:** Create `data/eval/temporal_change_catalog.json` (theo mẫu `specs/004-temporal-versioning/temporal_change_catalog.template.json`), `scripts/check_change_catalog.py` · Test `tests/scripts/test_check_change_catalog.py`

> ⚠️ **Điều kiện chống điểm ảo:** danh mục lập **từ văn bản chính thức trên vbpl** (Điều khoản thi hành, văn bản hợp nhất), **không** từ đầu ra bộ tách bản vá (T004) hay bảng phiên bản (T005/T009). Người lập danh mục không chạy/không xem kết quả bộ dựng kho trước khi danh mục được duyệt.

**Interfaces — Produces:** `load_catalog(path) -> dict` (chỉ giữ dòng có `nguoi_duyet` khác rỗng) · `check_catalog(catalog: dict) -> list[str]` · hàm tiện ích dùng lại ở T018/T019:
```python
def norm_so_hieu(s: str) -> str          # "145/2020/NĐ-CP" -> "145-2020-nd-cp" (khớp doc_id; cùng quy tắc scripts/check_corpus_freshness._so_hieu_norm)
def in_force(catalog: dict, so_hieu: str, dieu: int, iso_date: str) -> bool
    # theo hieu_luc_van_ban (+ ngoai_le_dieu) và các dòng thay_doi (bai_bo/thay_toan_bo/sua_khoan); hieu_luc_den BAO GỒM
def period_key(catalog: dict, ma: str, iso_date: str) -> str   # "cu" | "moi" — bên có hiệu lực tại ngày
```

- [ ] **Step 1: Test** `check_catalog`: thiếu trường bắt buộc (`ma`, `loai`, `cu`/`moi` theo `loai`, `dau_hieu_*`, `nguon_kiem_chung`) → lỗi; ngày sai định dạng ISO → lỗi; `cu.hieu_luc_den` phải là **ngày liền trước** `moi.hieu_luc_tu` (với `sua_khoan`/`thay_toan_bo`) → lỗi nếu không; `ma` trùng → lỗi. `in_force`: văn bản bị thay `58/2014/QH13` đến `2025-06-30` → `in_force(..., "2025-06-30") is True`, `"2025-07-01"` → `False`. `period_key("TD-C01", "2025-03-15") == "cu"`.
- [ ] **Step 2–4:** FAIL → implement (≤ 150 dòng, stdlib) → PASS.
- [x] **Step 3b (Claude soạn nháp):** ✅ 2026-12-14. với từng văn bản trong manifest (gồm thế hệ cũ ở T010): đọc **Điều khoản thi hành** + điều sửa đổi trên vbpl; lập `hieu_luc_van_ban` (mọi văn bản) và `thay_doi` cho mọi thay đổi người lao động hay hỏi (ước ~30–50 dòng: điều kiện lương hưu, tỷ lệ hưởng, BHXH một lần, thai sản, ốm đau, trợ cấp thất nghiệp, BHYT mức đóng/hưởng, tuổi nghỉ hưu, trợ cấp thôi việc, giờ làm thêm…). Mỗi dòng có `nguon_kiem_chung` (URL + vị trí điều khoản). `moc_du_lieu_som_nhat` = `TEMPORAL_COVERAGE_START` (T010). `nguoi_duyet` để trống.
- [x] **Step 3c (người dùng duyệt):** ✅ 2026-12-14 (còn phải chạy `check_change_catalog` sau khi có code). duyệt **từng dòng** (điền `nguoi_duyet`); dòng chưa duyệt không được dùng. `python -m scripts.check_change_catalog` → 0 lỗi.
- [ ] **Step 5:** Commit: `data(eval): add reviewed independent legal change catalog for temporal eval`

---

## Phase 3 — Truy hồi theo ngày

### T013 [P] Lọc theo ngày trong `find_entry_points`

**Files:** Modify `app/retrieval/entry_point.py:53-120` · Test `tests/retrieval/test_entry_point.py`

**Interfaces — Produces:** `find_entry_points(query: str, top_k: int = 5, as_of: int | None = None) -> list[EntryPointResult]`; `_article_id_of` bỏ cả hậu tố `#khoan-…` và `@YYYYMMDD`.

- [ ] **Step 1: Test** (thêm vào file có sẵn, theo pattern mock `get_chroma_collection`):

```python
def test_version_ids_map_back_to_article_and_where_filter(monkeypatch):
    col = MagicMock()
    col.query.return_value = {"ids": [["a_dieu-1@20250701", "a_dieu-2@20090701"]], "distances": [[0.1, 0.2]]}
    monkeypatch.setattr(entry_point, "embed_texts", lambda t: [[0.1, 0.2]])
    monkeypatch.setattr(entry_point, "get_chroma_collection", lambda: col)
    out = entry_point.find_entry_points("q", top_k=5, as_of=20250801)
    assert [r.article_id for r in out] == ["a_dieu-1", "a_dieu-2"]
    assert col.query.call_args.kwargs["where"] == {"$and": [{"tu": {"$lte": 20250801}}, {"den": {"$gt": 20250801}}]}

def test_no_as_of_means_no_where(monkeypatch):
    col = MagicMock(); col.query.return_value = {"ids": [[]], "distances": [[]]}
    monkeypatch.setattr(entry_point, "embed_texts", lambda t: [[0.1]])
    monkeypatch.setattr(entry_point, "get_chroma_collection", lambda: col)
    entry_point.find_entry_points("q")
    assert "where" not in col.query.call_args.kwargs
```
- [ ] **Step 2:** FAIL. **Step 3: Implement:**
```python
_VERSION_SEPARATOR = "@"

def _article_id_of(vector_id: str) -> str:
    return vector_id.split(_CLAUSE_ID_SEPARATOR, 1)[0].split(_VERSION_SEPARATOR, 1)[0]

def _date_filter(as_of: int) -> dict:
    return {"$and": [{"tu": {"$lte": as_of}}, {"den": {"$gt": as_of}}]}
```
và trong `find_entry_points`: `kwargs = {"where": _date_filter(as_of)} if as_of else {}` → `collection.query(query_embeddings=[...], n_results=top_k * _FETCH_MULTIPLIER, **kwargs)`.
- [ ] **Step 4:** `python -m pytest tests/retrieval -q` → PASS (test cũ không đổi hành vi khi `as_of=None`). **Step 5:** Commit: `feat(retrieval): filter entry points by applicable date`

### T014 [P] Lấy nội dung theo phiên bản

**Files:** Modify `app/retrieval/embedder.py:155-175` · Test `tests/retrieval/test_embedder.py`

**Interfaces — Produces:**
```python
def get_versions(article_ids: list[str]) -> dict[str, list[dict]]
    # article_id -> [{"version_id","text","tu","den","nguon","so_hieu","sua_doi_boi","thay_cho","doc_id"}], sắp theo tu
def get_texts(article_ids: list[str], as_of: int | None = None) -> dict[str, str]
    # as_of=None: hành vi cũ (get theo id). as_of: nội dung phiên bản hiệu lực tại as_of.
def pick_version(versions: list[dict], as_of: int) -> dict | None
```
- [ ] **Step 1: Test:** mock collection `.get(where={"article_id": {"$in": ids}}, include=["documents","metadatas"])` trả 2 phiên bản của `a_dieu-1` → `get_texts(["a_dieu-1"], as_of=20240101)` trả nội dung bản cũ; `as_of=20260101` trả bản mới; `pick_version([...], 20250701)` lấy bản có `tu == 20250701` (biên trái đóng, biên phải mở); Điều không có phiên bản hiệu lực → không có khoá trong kết quả.
- [ ] **Step 2–4:** FAIL → implement → `python -m pytest tests/retrieval -q` PASS.
- [ ] **Step 5:** Commit: `feat(retrieval): fetch article text by version valid at a date`

### T015 [P] Xác định ngày áp dụng

**Files:** Create `app/temporal/applicable_date.py` · Test `tests/temporal/test_applicable_date.py`

**Interfaces — Produces:**
```python
@dataclass(frozen=True)
class ApplicableDate:
    value: int                 # YYYYMMDD
    source: str                # "mac_dinh" | "cau_hoi" | "uoc_luong"
    su_kien: str | None = None
    year: int | None = None    # có khi source == "uoc_luong"
    requested: int | None = None  # 🔄 ngày người hỏi nêu khi > hôm nay (value bị kẹp về hôm nay, source == "tuong_lai")
SCHEMA: dict
def mentions_time(question: str) -> bool
def resolve_applicable_date(question: str, call_json: Callable[[str, dict], str], today: int) -> ApplicableDate
```
- [ ] **Step 1: Test**

```python
import json
from app.temporal.applicable_date import mentions_time, resolve_applicable_date

T = 20261214
def llm(obj):
    return lambda prompt, schema: json.dumps(obj)
def boom(prompt, schema):
    raise RuntimeError("ollama down")

def test_prefilter():
    assert mentions_time("tôi nghỉ hưu tháng 6/2025")
    assert mentions_time("năm ngoái em sinh con")
    assert not mentions_time("đóng BHXH 15 năm có được lương hưu không")

def test_no_time_mention_skips_llm():
    called = []
    ad = resolve_applicable_date("đóng 15 năm có lương hưu không", lambda p, s: called.append(1), T)
    assert (ad.value, ad.source, called) == (T, "mac_dinh", [])

def test_day_month_year_precision():
    assert resolve_applicable_date("nghỉ 3/2025", llm({"ngay": "2025-03", "su_kien": "nghỉ việc"}), T).value == 20250315
    ad = resolve_applicable_date("năm 2025 sinh con", llm({"ngay": "2025", "su_kien": "sinh con"}), T)
    assert (ad.value, ad.source, ad.year) == (20251231, "uoc_luong", 2025)
    assert resolve_applicable_date("ngày 2/7/2025", llm({"ngay": "2025-07-02", "su_kien": None}), T).source == "cau_hoi"

def test_failures_fall_back_to_today():
    for call in (boom, llm({"ngay": "abc"}), llm({"ngay": None}), llm({"ngay": "1850-01-01"})):
        ad = resolve_applicable_date("hồi 2024 tôi nghỉ", call, T)
        assert (ad.value, ad.source) == (T, "mac_dinh")

def test_future_date_is_clamped_to_today():  # 🔄 FR-021/FR-037 (chốt 2026-12-14)
    ad = resolve_applicable_date("tháng 5/2027 tôi nộp hồ sơ", llm({"ngay": "2027-05", "su_kien": "nộp hồ sơ"}), T)
    assert (ad.value, ad.source, ad.requested) == (T, "tuong_lai", 20270515)

def test_prompt_contains_today_and_event_rule():
    seen = {}
    def cap(prompt, schema):
        seen["p"] = prompt; return json.dumps({"ngay": None})
    resolve_applicable_date("đóng từ 2010, nghỉ hưu 6/2025", cap, T)
    assert "14/12/2026" in seen["p"] and "phát sinh quyền lợi" in seen["p"]
```
- [ ] **Step 2:** FAIL. **Step 3: Implement** (≤ 90 dòng): `_TIME_RE` gồm `\b(19|20)\d{2}\b`, `\b\d{1,2}/\d{4}\b`, `(tháng|ngày)\s*\d`, `năm (ngoái|trước|nay|tới|sau)`, `hồi (đó|trước|năm)`, `lúc (đó|ấy)`, `trước đây`, `(từ|kể từ) năm`; `SCHEMA = {"type":"object","properties":{"ngay":{"type":["string","null"]},"su_kien":{"type":["string","null"]}},"required":["ngay","su_kien"]}`; prompt tiếng Việt có: hôm nay `fmt_vn(today)`, quy tắc "thời điểm phát sinh quyền lợi hoặc nghĩa vụ (nghỉ hưu, nghỉ việc, sinh con, tai nạn, ký/chấm dứt hợp đồng) — KHÔNG phải năm bắt đầu đóng hay năm sinh", định dạng `YYYY-MM-DD` / `YYYY-MM` / `YYYY` / `null`, 3 ví dụ (gồm "đóng từ 2010, nghỉ hưu 6/2025" → `2025-06`). Parse: `YYYY-MM-DD` → nguyên ngày, `cau_hoi`; `YYYY-MM` → ngày 15, `cau_hoi`; `YYYY` → 31/12, `uoc_luong`; năm ngoài `[1990, năm hôm nay + 10]` hoặc lỗi/None → `mac_dinh`; 🔄 ngày hợp lệ nhưng **> hôm nay** → `value = today`, `source = "tuong_lai"`, `requested = ngày đó`. Bắt **mọi** exception → `mac_dinh`.
- [ ] **Step 4:** PASS. **Step 5:** Commit: `feat(temporal): resolve applicable date from question with cheap prefilter`

### T016 Nối dây vào `/chat`: as_of, đồ thị, bộ tính, ngoài vùng dữ liệu

**Files:** Modify `app/serving/api.py` (`_condense_question` prompt L585, `_answer_part` L706, `chat` L917), `app/serving/calculators.py` (`route_calculation` L204) · Test `tests/serving/test_temporal_chat.py`, `tests/serving/test_calculators.py`

**Interfaces:**
- Consumes: `resolve_applicable_date`, `ApplicableDate` (T015), `find_entry_points(..., as_of)` (T013), `embedder.get_versions/get_texts(..., as_of)/pick_version` (T014), `call_ollama_json` (`app/serving/decompose.py:70`), `today_int` (T002).
- Produces: `_answer_part(asked, explain_simply=False, sub_queries=(), as_of: int | None = None)`; `_PartAnswer` thêm trường `versions: dict[str, dict]` (article_id → phiên bản đã dùng); `route_calculation(question: str, as_of: int | None = None)`; hằng `_OUT_OF_COVERAGE`.

- [ ] **Step 1: Tests** (`tests/serving/test_temporal_chat.py`, pattern `_FakeNeo4jClient` + monkeypatch như `test_api.py`):
  1. `find_entry_points` được gọi với `as_of=<ngày áp dụng>` (mock `resolve_applicable_date` trả `ApplicableDate(20250315, "cau_hoi")`).
  2. Điều hàng xóm từ đồ thị có phiên bản nhưng **không** hiệu lực tại `as_of` bị loại khỏi `ranked_ids`; Điều ngoài kho (không có phiên bản, `is_external`) vẫn giữ.
  3. Nội dung đưa vào prompt là nội dung phiên bản đúng ngày (assert chuỗi của bản cũ có trong prompt mock `_call_ollama`).
  4. `as_of < to_int(config.TEMPORAL_COVERAGE_START)` → trả `_OUT_OF_COVERAGE` định dạng sẵn, **không** gọi `_call_ollama`, `find_entry_points`.
  5. `resolve_applicable_date` ném lỗi bất kỳ → vẫn trả 200, dùng hôm nay.
  6. `route_calculation("thuế lương 20 triệu", as_of=20250101)` → `None` (ngoài khoảng `TAX_VALID = (20260701, OPEN_END)`); `as_of=None` → hành vi cũ.
- [ ] **Step 2:** FAIL. **Step 3: Implement:**
  - `calculators.py`: `TAX_VALID = (20260701, OPEN_END)`, `RETIREMENT_VALID = (20210101, OPEN_END)`; trong `route_calculation(question, as_of=None)`, sau khi router chọn hàm: nếu `as_of` nằm ngoài khoảng của hàm đó → `return None`.
  - `_CONDENSE_PROMPT`: thêm 1 quy tắc: "GIỮ NGUYÊN mọi mốc thời gian (ngày, tháng, năm, 'năm ngoái'…) người hỏi đã nêu trong hội thoại khi viết lại câu hỏi."
  - `chat()`: sau `_condense_question` → `ad = resolve_applicable_date(asked, lambda p, s: call_ollama_json(p, s, _OLLAMA_TIMEOUT_SECONDS), today_int(config.TEMPORAL_TODAY))`; nếu `ad.value < to_int(config.TEMPORAL_COVERAGE_START)` → trả `_not_found_response(asked)` với `answer = _OUT_OF_COVERAGE.format(ngay=fmt_vn(to_int(config.TEMPORAL_COVERAGE_START)))` và các trường ngày (T017).
    `_OUT_OF_COVERAGE = "Hệ thống chỉ có dữ liệu pháp luật từ ngày {ngay}. Với sự việc xảy ra trước thời điểm này, vui lòng tra cứu văn bản pháp luật có hiệu lực khi đó hoặc hỏi cơ quan BHXH/Lao động địa phương."`
  - `_answer_part(..., as_of)`: truyền `as_of` vào **mọi** lời gọi `find_entry_points`; sau `rank_article_ids` → `vers = embedder.get_versions(ranked_pool)`; giữ id nếu `id not in vers` (ngoài kho/preview) hoặc `pick_version(vers[id], as_of)`; `texts = {id: v["text"]}` của phiên bản được chọn; `calc = route_calculation(asked, as_of)`; nguồn bộ tính cũng lọc như trên; lưu `versions={id: picked}` vào `_PartAnswer`.
  - Khi `as_of is None` (chỉ có ở test cũ), giữ đúng hành vi cũ.
- [ ] **Step 4:** `python -m pytest tests/serving -q` → toàn bộ PASS (test cũ không sửa kỳ vọng).
- [ ] **Step 5:** Commit: `feat(serving): answer with article versions valid at the applicable date`

---

## Phase 4 — Câu trả lời

### T017 Dòng ngày, cảnh báo chuyển tiếp / ước lượng, trích dẫn phiên bản, trường API

**Files:** Create `app/temporal/answer_notes.py` · Modify `app/serving/api.py` (`_build_prompt` L345, `_resolve_citations` L291, `_finalize` L813, `chat`) · Test `tests/temporal/test_answer_notes.py`, `tests/serving/test_temporal_chat.py`

**Interfaces — Produces:**
```python
def date_header(ad: ApplicableDate) -> str
def transition_notes(cited: dict[str, list[dict]], ad: ApplicableDate, months: int) -> list[str]
def estimate_notes(cited: dict[str, list[dict]], ad: ApplicableDate) -> list[str]
def version_suffix(v: dict, ad: ApplicableDate) -> str
def upcoming_notes(cited: dict[str, list[dict]], today: int, repeal_to_gov: set[str]) -> list[str]  # 🔄 FR-037
```
- [ ] **Step 1: Test**

```python
from app.temporal.answer_notes import date_header, estimate_notes, transition_notes, version_suffix
from app.temporal.applicable_date import ApplicableDate
from app.temporal.dates import OPEN_END

OLD = {"version_id": "x_dieu-3@20090701", "tu": 20090701, "den": 20250701, "nguon": "goc", "so_hieu": "25/2008/QH12",
       "sua_doi_boi": "", "thay_cho": "", "doc_id": "x", "text": "Điều 3. A\n1. Một.\n2. Hai cũ."}
NEW = {**OLD, "version_id": "x_dieu-3@20250701", "tu": 20250701, "den": OPEN_END, "nguon": "sua_doi",
       "sua_doi_boi": "51-2024-qh15", "text": "Điều 3. A\n1. Một.\n2. Hai mới."}
TODAY = ApplicableDate(20261214, "mac_dinh")

def test_headers():
    assert date_header(TODAY) == "📅 Áp dụng quy định hiện hành (tại 14/12/2026)."
    assert date_header(ApplicableDate(20250315, "cau_hoi")) == "📅 Áp dụng quy định tại thời điểm 15/03/2025 (theo câu hỏi)."
    assert date_header(ApplicableDate(20251231, "uoc_luong", year=2025)) == \
        "📅 Áp dụng quy định năm 2025 (ước lượng theo mốc cuối năm vì câu hỏi chỉ nêu năm)."

def test_transition_amended_quotes_old_clause():
    notes = transition_notes({"x_dieu-3": [OLD, NEW]}, TODAY, 24)
    assert len(notes) == 1 and "01/07/2025" in notes[0] and "2. Hai cũ." in notes[0]

def test_transition_replaced_law_names_previous_law_and_window():
    first = {**NEW, "nguon": "goc", "sua_doi_boi": "", "thay_cho": "58-2014-qh13", "so_hieu": "41/2024/QH15"}
    notes = transition_notes({"y_dieu-64": [first]}, TODAY, 24)
    assert "41/2024/QH15" in notes[0] and "58-2014-qh13" in notes[0] and "thời điểm" in notes[0]
    assert transition_notes({"x_dieu-3": [OLD, NEW]}, ApplicableDate(20280101, "mac_dinh"), 24) == []
    assert transition_notes({"x_dieu-3": [OLD, NEW]}, ApplicableDate(20261214, "cau_hoi"), 24) == []

def test_estimate_and_suffix():
    ad = ApplicableDate(20251231, "uoc_luong", year=2025)
    assert estimate_notes({"x_dieu-3": [OLD, NEW]}, ad) and not estimate_notes({"x_dieu-3": [NEW]}, ad)
    assert version_suffix(NEW, TODAY) == " — sửa đổi bởi 51-2024-qh15"
    assert version_suffix(OLD, ApplicableDate(20200101, "cau_hoi")) == " — bản hiệu lực đến 30/06/2025"
```
> Lưu ý: hậu tố "đến 30/06/2025" = ngày **trước** `den` (khoảng nửa mở `[tu, den)`), tính bằng `datetime`.

🔄 **Test bổ sung FR-037 (chốt 2026-12-14):**
```python
FUT = {**NEW, "version_id": "x_dieu-3@20270301", "tu": 20270301, "den": OPEN_END, "sua_doi_boi": "53-2026-qh16",
       "so_hieu_sua_doi": "53/2026/QH16", "text": "Điều 3. A\n1. Một.\n2. Hai sắp áp dụng."}
CUR = {**NEW, "den": 20270301}

def test_upcoming_amendment_note_names_law_and_date():
    notes = upcoming_notes({"x_dieu-3": [OLD, CUR, FUT]}, 20261214, set())
    assert len(notes) == 1 and notes[0].startswith("⚠️ Lưu ý:") and "53/2026/QH16" in notes[0] and "01/03/2027" in notes[0] and "Hai sắp áp dụng" in notes[0]

def test_upcoming_repeal_delegated_to_government():
    rep = {**CUR}  # phiên bản hiện hành bị đóng tại 20270301, không có bản kế tiếp
    notes = upcoming_notes({"x_dieu-3": [OLD, rep]}, 20261214, {"53-2026-qh16"})
    assert "bãi bỏ" in notes[0] and "Chính phủ quy định" in notes[0]

def test_no_upcoming_note_when_no_future_change():
    assert upcoming_notes({"x_dieu-3": [OLD, NEW]}, 20261214, set()) == []
```
Mẫu chuỗi: sửa đổi `"⚠️ Lưu ý: Quy định này sẽ được sửa đổi theo {so_hieu_sua_doi} từ ngày {ngày}; theo quy định mới: «{dòng mới}»."`; bãi bỏ (đóng tại ngày tương lai, không có bản kế tiếp) `"⚠️ Lưu ý: Từ ngày {ngày}, quy định này được bãi bỏ khỏi Luật theo {so_hieu_sua_doi}"` + (văn bản ∈ `repeal_to_gov`) `" và sẽ do Chính phủ quy định."`. Nội dung mới lấy từ dữ liệu phiên bản (difflib, dòng `"+ "`, ≤ 400 ký tự) — **không** để LLM viết. Phiên bản tương lai **không bao giờ** vào ngữ cảnh/prompt.
- [ ] **Step 2:** FAIL. **Step 3: Implement** `answer_notes.py` (≤ 120 dòng). Cảnh báo sửa từng khoản dùng `difflib.ndiff` trên các dòng của bản trước, lấy các dòng `"- "` (tối đa 400 ký tự). Chuỗi mẫu:
  - Sửa đổi: `"⚠️ {Điều} ({so_hieu}) được sửa đổi, áp dụng từ {ngày}. Nếu sự việc xảy ra trước ngày này, quy định cũ là: «{dòng cũ}»."`
  - Thay toàn bộ: `"⚠️ Quy định này thuộc {so_hieu}, áp dụng từ {ngày}. Trước ngày này áp dụng văn bản {thay_cho}. Hãy hỏi kèm thời điểm sự việc (vd \"tôi nghỉ việc năm 2024\") để được trả lời theo quy định khi đó."`
  - Ước lượng: `"⚠️ Bạn chỉ nêu năm {year}; quy định liên quan thay đổi ngày {ngày} nên kết quả có thể khác tuỳ sự việc xảy ra trước hay sau ngày đó."`
  Điều kiện chuyển tiếp: `ad.source == "mac_dinh"` và phiên bản dùng có `tu > add_months(ad.value, -months)` và (có bản trước liền kề **hoặc** `thay_cho != ""`).
- [ ] **Step 4: Nối vào api:**
  - `_build_prompt(..., as_of_text: str | None = None)`: nếu có, thêm đúng 1 dòng trước ngữ cảnh: `f"Các điều luật dưới đây là bản có hiệu lực tại {as_of_text}; chỉ trả lời theo các điều này."`
  - `_resolve_citations(answer, article_order, versions=None, ad=None)`: khi có `versions[aid]` → nối `version_suffix(...)` vào "(Điều X, doc)".
  - `_finalize(parts, answer, asked, ad: ApplicableDate | None = None)`: khi có `ad` → `answer = date_header(ad) + "\n\n" + answer` (trừ khi từ chối toàn phần); nối `transition_notes` (chỉ cho Điều đã **trích**), `estimate_notes` vào cuối; `estimate_notes` khác rỗng → thêm `{"kind": "uoc_luong", ...}` vào `temporal_warnings` để nhãn tự xuống 🟡 (`evidence_label` đã xử lý); 🔄 nối `upcoming_notes` (cho Điều đã trích; với `ad.source == "tuong_lai"` thêm câu "Câu hỏi nêu thời điểm {requested}: hiện quy định mới chưa có hiệu lực, câu trả lời trên theo quy định đang áp dụng.") vào khối lưu ý cuối câu trả lời; thêm khoá response: `ngay_ap_dung` (ISO), `nguon_ngay`, `canh_bao_chuyen_tiep` (list[str]), 🔄 `canh_bao_sap_hieu_luc` (list[str]); mỗi phần tử `citation_path` thêm `version_id`, `tu`, `den` khi có.
- [ ] **Step 5:** `python -m pytest tests -q` → toàn bộ PASS. Commit: `feat(serving): show applicable date, transition and estimate notes, versioned citations`

---

## Phase 5 — Đánh giá & chuyển kho

### ✅ T018 [P] Soạn mù + câu hỏi thật + lọc/chia + **đóng băng tập test** — **làm ngay sau T012**

**Files:** Create `scripts/split_temporal_eval.py` · Test `tests/scripts/test_split_temporal_eval.py` · Data `data/eval/temporal_questions_soan.json`, `data/eval/temporal_questions_that.json`, `data/eval/temporal/temporal_dev.json`, `data/eval/temporal/temporal_test.json`, `data/eval/temporal/temporal_test.sha256`

**Interfaces:** Consumes `load_catalog`, `in_force`, `period_key`, `norm_so_hieu` (T012). Định dạng câu: đúng như `prompt_soan_cau_hoi_thoi_diem.md` (`id`, `nguon` ∈ soan|that, `ma_thay_doi`, `nhom`, `co_F`, `cau_hoi`, `loai_moc`, `ngay_ap_dung_dung`, `su_kien`, `gold_dieu[{so_hieu, dieu}]`, `dau_hieu_dung`, `dau_hieu_sai`, `ky_vong`, `giai_thich`, câu thật thêm `url_nguon`).

- [x] **Step 1 (người dùng):** chạy prompt 🔄 **6 lượt × 50 câu** (lượt 6 = nhóm G: 30 G1 + 20 G2), chỉ đính kèm danh mục đã duyệt (không nguyên văn luật, không dữ liệu hệ thống) → gộp `temporal_questions_soan.json`.
- [x] **Step 2 (Claude soạn nháp, người dùng gán/duyệt):** thu **~60 câu hỏi thật** từ mục hỏi đáp công khai (cơ quan BHXH, cổng hỏi đáp chính sách, trang tư vấn pháp luật) — ưu tiên câu có mốc thời gian hoặc hỏi quy định vừa đổi; **viết lại bỏ thông tin cá nhân**, giữ cách diễn đạt và mốc; **chỉ lưu câu hỏi**, không chép câu trả lời nguồn; ghi `url_nguon`. Người dùng gán `nhom`, `ngay_ap_dung_dung`, `gold_dieu`, `dau_hieu_*` theo danh mục → `temporal_questions_that.json`.
- [x] **Step 3: Test + implement** `split_temporal_eval.py`:
  - `validate_item(item, catalog) -> list[str]`: `ma_thay_doi` có trong danh mục (trừ nhóm E); mọi `gold_dieu` `in_force` tại ngày đáp án (`"hom_nay"` → `catalog.hom_nay`; `"YYYY"` → có hiệu lực tại một ngày nào đó trong năm); `nhom` khớp `loai_moc`; nhóm A: ngày đổi trong 24 tháng trước `hom_nay`; nhóm D: ngày đổi nằm trong năm nêu và 🔄 không phải ngày 01/01 (đổi đầu năm thì chỉ nêu năm không mơ hồ); nhóm E: ngày < `moc_du_lieu_som_nhat`; 🔄 nhóm G: dòng `ma` có `sap_hieu_luc` hoặc `phien_ban_ke_tiep`, `ngay_ap_dung_dung == "hom_nay"`, `gold_dieu` theo phía đang áp dụng, `ky_vong.canh_bao_sap_hieu_luc` true, `dau_hieu_luu_y` khác rỗng (trừ dòng `bai_bo`); dòng trong `dong_bi_loai` → loại; `gold_dieu` được phép gồm Điều trong `dieu_phu`; **chống rò từ ngữ**: câu hỏi không chứa cụm **6 âm tiết liên tiếp** (🔄 2026-12-17, xem research.md T018) trùng với `tom_tat_cu/tom_tat_moi/chu_de` của dòng `ma` (chuẩn hoá: lowercase, bỏ dấu câu).
  - `dedupe(items)`: trùng câu hỏi chuẩn hoá, hoặc cùng `ma` + `nhom` + `ngay_ap_dung_dung`.
  - `split(items, seed=42) -> (dev, test)`: phân tầng theo **nhóm và nguồn**; dev = 🔄 **55 = 35 soạn A–E + 5 soạn G + 15 thật**, 🔄 câu thật trong dev: A3 · B7 · C4 · D0 · E1 (không có câu D thật — xem prompt_soan_bo_sung_nhom_d.md), nhóm A–E theo tỷ lệ A10 · B15 · C11 · D9 · E5; ≥ 10 câu `co_F` trong dev; nhóm G dev 3 G1 + 2 G2.
  - Test: câu rò từ ngữ bị loại; gold sai thời kỳ bị loại; câu trùng bị gộp; dev đúng phân bổ, ổn định với seed.
- [x] **Step 4:** Chạy → `temporal_dev.json`, `temporal_test.json` + báo cáo số câu loại theo lý do. **Người dùng soát tay** toàn bộ dev + 20% test (`data/eval/temporal/soat_tay_eval.md`); ghi tỷ lệ lỗi nhãn vào research.md.
- [x] **Step 5: Đóng băng test:** `sha256sum data/eval/temporal/temporal_test.json > data/eval/temporal/temporal_test.sha256`; commit. Từ đây **không ai chạy hệ thống trên tập test** cho tới T020 Step 2; `eval_temporal --set test` phải kiểm hash khớp trước khi chạy. Phát hiện thay đổi luật bị danh mục bỏ sót → thêm vào danh mục + soạn câu bổ sung thành `temporal_test_b.json` riêng, **không sửa** tập test đã đóng băng.
- [x] **Step 6:** Commit: `feat(eval): validate, split and freeze blind-authored and real temporal question sets`

### ✅ T019 Bộ chấm `eval_temporal` — chấm theo danh mục, **không** theo bảng phiên bản của hệ thống

**Files:** Create `scripts/eval_temporal.py` · Test `tests/scripts/test_eval_temporal.py`

**Interfaces:** Consumes `load_catalog`, `in_force`, `period_key`, `norm_so_hieu` (T012); phản hồi `/chat` (T017: `ngay_ap_dung`, `canh_bao_chuyen_tiep`, `citation_path`, `answer`). Produces `score(item, response, catalog) -> dict` và CLI `python -m scripts.eval_temporal --set dev|test [--resume]` (checkpoint theo câu như `eval_answer_quality.py`; `--set test` **từ chối chạy** nếu sha256 không khớp `temporal_test.sha256`).

Cách chấm (spec §7.3):
1. **Trích sai thời điểm (SC-001):** mỗi trích dẫn → `(so_hieu, dieu)` (từ `article_id`: `doc_id` so với `norm_so_hieu`, `so_dieu`); **sai** nếu `not in_force(catalog, so_hieu, dieu, ngay_ap_dung_dung)` **hoặc** câu trả lời chứa một `dau_hieu_sai` mà không chứa `dau_hieu_dung` nào. Nhóm D: dùng mọi ngày trong năm (sai nếu không có hiệu lực ngày nào). Báo cáo số lỗi + cận trên 95% quy tắc "ba" = `3 / n_trich_dan` khi 0 lỗi.
2. **Ngày áp dụng (SC-002):** đúng nếu `period_key(catalog, ma, ngay_he_thong) == period_key(catalog, ma, ngay_dung)` (không có mốc thay đổi nào nằm giữa hai ngày).
3. **Gold được trích (SC-004):** tỷ lệ `gold_dieu` xuất hiện trong trích dẫn (so `norm_so_hieu` + `dieu`), nhóm B, C.
4. **Cảnh báo (SC-003):** so `ky_vong.canh_bao_chuyen_tiep` với `len(canh_bao_chuyen_tiep) > 0`; `ky_vong.canh_bao_uoc_luong` với nhãn/cảnh báo ước lượng; nhóm E: câu trả lời bắt đầu bằng `"Hệ thống chỉ có dữ liệu pháp luật từ ngày"`.
5. 🔄 **Nhóm G (SC-012):** tách khối lưu ý (từ dòng bắt đầu `⚠️ Lưu ý` tới hết) khỏi phần trả lời chính. **Sai** nếu phần chính chứa `dau_hieu_luu_y` (trả lời theo luật chưa có hiệu lực); **thiếu lưu ý** nếu khối lưu ý không chứa số hiệu văn bản sửa đổi + ngày hiệu lực; `canh_bao_sap_hieu_luc` rỗng khi `ky_vong` true → thiếu. Trích dẫn trong khối lưu ý **không** tính vào SC-001.
6. 🔄 `gold_dieu` gồm cả Điều phụ (`dieu_phu`) — SC-004 tính đủ mọi Điều.
7. **Tách nguồn (SC-011):** mọi chỉ số báo cáo **riêng** `soan` / `that` / tổng; |SC-002 soạn − thật| hoặc |SC-004 soạn − thật| > 10 điểm → in **"NGHI ĐIỂM ẢO"**.

- [x] **Step 1: Test** `score()` trên 6 response giả (🔄 + 3 ca nhóm G: lưu ý đúng; phần chính trả lời theo luật mới → sai; thiếu khối lưu ý → thiếu): trích đúng thời điểm; trích văn bản hết hiệu lực (sai); đúng Điều nhưng chứa `dau_hieu_sai` (sai); ngày khác thời kỳ (SC-002 sai); nhóm A thiếu cảnh báo; nhóm E từ chối đúng. Test hàm tổng hợp: chênh soạn/thật 12 điểm → cờ nghi điểm ảo.
- [x] **Step 2–4:** FAIL → implement → PASS.
- [x] 🔄 **Step 4b (2026-12-17):** chạy thử bộ chấm trên dữ liệu thật (dev 55 + test 200, response "lý tưởng" dựng từ đáp án) → sửa 2 lỗi chấm oan, xem research.md T019.
- [x] **Step 5:** Commit: `feat(eval): score temporal answers against the independent change catalog`

### T020 Chạy dev → sửa → chạy toàn bộ test + hồi quy

**Files:** Modify `specs/004-temporal-versioning/research.md`, `tasks.md` (tick)

- [ ] **Step 1:** Với `.env.v2`: `python -m scripts.eval_temporal --set dev` → ghi số. Chưa đạt SC → sửa (thường ở prompt xác định ngày T015 hoặc mẫu bản vá T004), **thêm ca test tái hiện trước khi sửa**, chạy lại dev. Không chỉnh theo tập test.
- [ ] **Step 2:** Dev đạt SC-001…004 → chạy **toàn bộ** tập test **một lần** (hash phải khớp): `python -m scripts.eval_temporal --set test` → ghi số + cận trên quy tắc "ba", **tách soạn/thật** (SC-011; có cờ "NGHI ĐIỂM ẢO" thì phân tích nguyên nhân trước khi kết luận). Nếu có `temporal_test_b.json` → chạy và báo cáo riêng.
- [ ] **Step 3: Hồi quy (SC-005)** với `.env.v2` và `TEMPORAL_TODAY` = ngày chạy: `python -m scripts.eval_answer_quality --sets big` (bộ 20 + QA), `--sets longconv --ids <94 id>`, `--sets multipart`; so với số đã lưu trong `specs/002…/research.md` và `specs/003…/research.md` — trong biên ~5 điểm, ngoài phạm vi 8/8.
- [ ] **Step 4: SC-009:** đo 20 câu không nhắc thời gian, so tổng thời gian với kho cũ (≤ +1%).
- [ ] **Step 5:** Ghi toàn bộ vào `research.md` (bảng SC đạt/không, bài học, sổ bẫy). Commit: `docs: record temporal versioning evaluation results`

### T021 Hoàn tất: test + review + chuyển kho

- [ ] **Step 1:** `python -m pytest -q` toàn repo → PASS; gọi agent **nk-test** cho phần code đã đổi.
- [ ] **Step 2:** `/code-review` mức `medium` trên `git diff feat/generation-answer-quality...HEAD`; sửa finding quan trọng, chạy lại test.
- [ ] **Step 3:** Chuyển cấu hình chính sang kho v2 (cập nhật `.env`: `NEO4J_URI`, `CHROMA_PERSIST_DIR`, `TEMPORAL_COVERAGE_START`) — **hỏi người dùng trước**. Giữ kho cũ ≥ 2 tuần để quay lại.
- [ ] **Step 4:** Cập nhật `ROADMAP.md` + `docs/tong-ket` (tóm tắt + số liệu), báo cáo `.tex/.docx` (chạy lại script chuyển đổi).
- [ ] **Step 5:** Commit + hỏi người dùng trước khi push: `docs: close out temporal versioning feature`

---

## ✅ Spec coverage (tự soát)

| Yêu cầu | Task |
|---|---|
| FR-001/002/005 | T005, T007 |
| FR-003/004 | T008, T009 (điều sửa đổi không embed) |
| FR-010/011/012 | T003, T010, T009 (quy tắc 2) |
| FR-013 | T004 |
| FR-014 | T005 |
| FR-015 | T006, T009 |
| FR-016 | T011 |
| FR-017 | T001, T011, T021 |
| FR-020/021/022 | T015, T016 (condense) |
| FR-023/024/025 | T013, T014, T016 |
| FR-030…036 | T017 (+ T016 cho FR-034) |
| 🔄 FR-037 (luật sắp có hiệu lực) | T010 (nạp 52/53), T015 (kẹp ngày), T017 (`upcoming_notes`) |
| SC-001…004 | T019, T020 |
| SC-005, SC-009 | T020 |
| SC-006/007/008 | T011 |
| SC-010 | T012 (danh mục) + T011 (so khớp) |
| SC-011 | T018 (trộn câu thật) + T019 (tách nguồn) + T020 |
| 🔄 SC-012 | T018 (nhóm G) + T019 (chấm khối lưu ý) + T020 |
| US4 bộ eval (chống điểm ảo §7.0) | T012, T018, T019 |
