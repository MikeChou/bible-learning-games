"""取經文程式（規格 v2.0 第 4.1 節；D-010、D-011；英文 D-081）：從固定來源取出一卷經文。

來源：scrollmapper/bible_databases，固定 commit 59b18c5（完整 SHA 見 COMMIT）。下載後先核對 Git blob SHA-1，
與該 commit 的檔案完全相同才使用。譯本（--translation，預設 cuv）：
  cuv  formats/json/ChiUn.json（和合本繁體，公版）→ books/<key>/cuv.json
       處理方式只有一種：移除原檔用於斷詞的半形空白（含「神」字前的抬頭空格）。其他文字一律不動。
       （已核對：此來源檔的經文中，空白字元只有半形空白 U+0020。）
  bsb  formats/json/BSB.json（Berean Standard Bible，CC0）→ books/<key>/bsb.json（需-003）
       文字一律不動（英文不可移除空白）。BSB 省略的節在來源中是空字串，保留為空字串並列出（例：馬太福音 17:21）。

用法：
  python3 tools/extract_book.py --book acts            取出並寫入 books/acts/cuv.json
  python3 tools/extract_book.py --book matthew --check 只比對，不寫檔；與現有檔逐位元組相同才回傳 0
  python3 tools/extract_book.py --book matthew --translation bsb --crosscheck   取出英文 BSB
  --source PATH        使用已下載的來源 JSON（仍會核對 blob SHA-1）
  --crosscheck         另下載同一 commit 的 CSV、TXT，核對章數、節數與文字三方一致

書卷在來源中的英文名稱寫在 book.json 的 source_book 欄位（例："Acts"）。
"""
import csv
import hashlib
import io
import json
import re
import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from books import ROOT, get_book  # noqa: E402

COMMIT = "59b18c5af5845728c275d5b7178ad0d024172b1f"
RAW = f"https://raw.githubusercontent.com/scrollmapper/bible_databases/{COMMIT}/formats/"
# 該 commit 中各檔案的 Git blob SHA-1（git ls-tree 取得；BSB 三檔於 V 對話以 git ls-tree -l 59b18c5 取得）
FILES = {
    "json/ChiUn.json": "42614e21b17ab66eddfafc229ec3eb93751cf05d",
    "csv/ChiUn.csv": "440a25368039f81f6ee7c670b7993fbf688b5d1e",
    "txt/ChiUn.txt": "b5393855d839313c76f1cea8dbb2f893eb6565f4",
    "json/BSB.json": "e827a29047a03ce583503242309939c544fa0b39",
    "csv/BSB.csv": "965ffb38665b295e406a55154af95bf399610e83",
    "txt/BSB.txt": "1ff2ab2448638b3e18fcd6c0d81a34a92cd362e3",
}
CACHE = ROOT / ".cache" / "bible_databases" / COMMIT[:7]

SOURCE_LABEL = "和合本（繁體）ChiUn, Public Domain, via scrollmapper/bible_databases"
NOTE = "已移除原檔用於斷詞的空白（含「神」字前的抬頭空格）；文字內容未改動。"
SOURCE_LABEL_BSB = "Berean Standard Bible (BSB), CC0, via scrollmapper/bible_databases"
NOTE_BSB = "文字內容未改動（含空白與標點）；BSB 省略的節在來源中為空字串，保留為空（見 empty_verses）。"

# 譯本設定：來源檔名、清理方式、輸出檔名、是否允許空白與空節
TRANSLATIONS = {
    "cuv": {"src": "ChiUn", "out": "cuv.json", "label": SOURCE_LABEL, "note": NOTE, "english": False},
    "bsb": {"src": "BSB", "out": "bsb.json", "label": SOURCE_LABEL_BSB, "note": NOTE_BSB, "english": True},
}
TR = TRANSLATIONS["cuv"]   # main() 依 --translation 設定


def blob_sha1(data):
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def fetch(name, local=None):
    """取得來源檔（本機路徑、快取或下載），核對 blob SHA-1 後回傳位元組。"""
    want = FILES[name]
    path = Path(local) if local else CACHE / Path(name).name
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        print(f"下載 {RAW}{name}")
        with urllib.request.urlopen(RAW + name, timeout=300) as r:
            path.write_bytes(r.read())
    data = path.read_bytes()
    got = blob_sha1(data)
    if got != want:
        raise SystemExit(f"來源檔不符：{path} 的 blob SHA-1 為 {got}，應為 {want}（commit {COMMIT[:7]}）")
    print(f"來源核對通過：{name} blob {want[:12]}（commit {COMMIT[:7]}）")
    return data


def clean(s):
    """唯一的處理：和合本移除斷詞空白；英文（BSB）不做任何處理。"""
    return s if TR["english"] else s.replace(" ", "")


def extract(src_bytes, source_book):
    d = json.loads(src_bytes.decode("utf-8"))
    hits = [b for b in d["books"] if b["name"] == source_book]
    if len(hits) != 1:
        raise SystemExit(f"來源中找不到書卷 {source_book!r}（或不只一卷）")
    chapters = {}
    for c in hits[0]["chapters"]:
        chapters[str(c["chapter"])] = {str(v["verse"]): clean(v["text"]) for v in c["verses"]}
    return chapters


def empty_verses(chapters):
    return [f"{c}:{v}" for c, vs in chapters.items() for v, t in vs.items() if not t]


def serialize(name, chapters):
    doc = {"source": TR["label"], "book": name, "chapters": chapters, "note": TR["note"]}
    if TR["english"]:
        doc["empty_verses"] = empty_verses(chapters)
    return json.dumps(doc, ensure_ascii=False, indent=1).encode("utf-8")


def structure_check(chapters, n_expected):
    """章數須等於 book.json；每章節號須從 1 連續；不得有空白經文。"""
    errs = []
    keys = [int(k) for k in chapters]
    if keys != list(range(1, n_expected + 1)):
        errs.append(f"章數 {len(keys)}，book.json 為 {n_expected}")
    for c, vs in chapters.items():
        vk = [int(k) for k in vs]
        if vk != list(range(1, len(vk) + 1)):
            errs.append(f"第 {c} 章節號不連續")
        for v, t in vs.items():
            if TR["english"]:
                if t != t.strip() or "  " in t or re.search(r"[^\S ]", t):
                    errs.append(f"{c}:{v} 前後有空白、連續空白或非一般空白")
            elif not t or re.search(r"\s", t):
                errs.append(f"{c}:{v} 為空或仍含空白")
    return errs


def crosscheck(chapters, source_book):
    """與同一 commit 的 CSV、TXT 匯出檔比對：章、節與（去空白後）文字須完全一致。"""
    rows = csv.reader(io.StringIO(fetch(f"csv/{TR['src']}.csv").decode("utf-8"), newline=""))
    next(rows)
    from_csv = {}
    for b, c, v, t in rows:
        if b == source_book:
            from_csv.setdefault(c, {})[v] = clean(t)
    from_txt, cur = {}, None
    for line in fetch(f"txt/{TR['src']}.txt").decode("utf-8").splitlines():
        if line.startswith("### "):
            cur = line[4:].strip()
            continue
        m = re.match(r"\[(\d+):(\d+)\] ?(.*)$", line)
        if m and cur == source_book:
            from_txt.setdefault(m.group(1), {})[m.group(2)] = clean(m.group(3))
    ok = True
    for label, other in (("CSV", from_csv), ("TXT", from_txt)):
        same = other == chapters
        ok &= same
        print(f"交叉核對 {label}：{'一致' if same else '不一致'}"
              f"（{len(other)} 章、{sum(len(v) for v in other.values())} 節）")
    return ok


def main():
    global TR
    book = get_book(description="從固定來源取出一卷經文（和合本或 BSB）")
    args = book.args
    tr = args[args.index("--translation") + 1] if "--translation" in args else "cuv"
    if tr not in TRANSLATIONS:
        raise SystemExit(f"--translation 只能是 {'、'.join(TRANSLATIONS)}")
    TR = TRANSLATIONS[tr]
    check = "--check" in args
    local = args[args.index("--source") + 1] if "--source" in args else None
    source_book = book.cfg.get("source_book")
    if not source_book:
        raise SystemExit(f"books/{book.key}/book.json 缺少 source_book 欄位")

    chapters = extract(fetch(f"json/{TR['src']}.json", local), source_book)
    out = serialize(book.name, chapters)

    errs = structure_check(chapters, book.cfg["chapters"])
    counts = [len(chapters[str(c)]) for c in range(1, len(chapters) + 1)]
    print(f"{book.name}（{source_book}）：{len(chapters)} 章、{sum(counts)} 節")
    print("各章節數：" + " ".join(f"{i}:{n}" for i, n in enumerate(counts, 1)))
    if TR["english"]:
        print("來源省略（空字串）的節：" + ("、".join(empty_verses(chapters)) or "無"))
    for e in errs:
        print("錯誤：" + e)
    if "--crosscheck" in args and not crosscheck(chapters, source_book):
        errs.append("交叉核對不一致")
    if errs:
        raise SystemExit(1)

    target = book.path(TR["out"])
    if check:
        if not target.exists():
            raise SystemExit(f"{target.relative_to(ROOT)} 不存在，無法比對")
        old = target.read_bytes()
        if old == out:
            print(f"逐位元組相同：{target.relative_to(ROOT)}（{len(out)} bytes，SHA-256 {hashlib.sha256(out).hexdigest()[:12]}）")
        else:
            raise SystemExit(f"不同：{target.relative_to(ROOT)}（現有 {len(old)} bytes，重取 {len(out)} bytes）")
    else:
        target.write_bytes(out)
        print(f"已寫入 {target.relative_to(ROOT)}（{len(out)} bytes，SHA-256 {hashlib.sha256(out).hexdigest()[:12]}）")


if __name__ == "__main__":
    main()
