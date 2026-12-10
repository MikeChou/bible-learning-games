"""創世記結構分析（T 對話 T1，2026-12-10；書卷規格 v0.1 草案第 2 節的數據來源）。
用法：python3 books/genesis/analysis/analyze_structure.py > books/genesis/analysis/structure_T1.json
只輸出章節出處與數字，不輸出經文文字（D-011）。"""
import json, re, sys, collections
from pathlib import Path
ROOT = str(Path(__file__).resolve().parents[3])
sys.path.insert(0, ROOT + "/tools")
from clauses import pieces, RULES
text = json.load(open(ROOT + "/books/genesis/cuv.json", encoding="utf-8"))["chapters"]
BC = RULES["clause_boundary_chars"]
PUNCT = set(BC + "（）《》〈〉…")
def nchar(s): return sum(1 for c in s if c not in PUNCT)

out = {}
# 1. 異常節：極短、含括號、含半形字元
anom = []
for c, vs in text.items():
    for v, t in vs.items():
        flags = []
        if nchar(t) < 5: flags.append(f"短({nchar(t)}字)")
        if "（" in t or "）" in t: flags.append("全形括號")
        if re.search(r"[A-Za-z0-9]", t): flags.append("半形英數")
        if t.count("（") != t.count("）"): flags.append("括號不成對")
        if flags: anom.append((int(c), int(v), flags))
out["anomalies"] = anom

# 2. 人名在各章出現（名字是搜尋詞，不是經文輸出）
names = ["亞當","夏娃","該隱","亞伯","塞特","以諾","挪亞","閃","含","雅弗","寧錄",
         "他拉","亞伯蘭","亞伯拉罕","撒萊","撒拉","羅得","夏甲","以實瑪利","麥基洗德",
         "以撒","利百加","以掃","雅各","以色列","拉班","利亞","拉結","底拿",
         "約瑟","猶大","他瑪","流便","西緬","利未","便雅憫","法老","波提乏","以法蓮","瑪拿西"]
by = {}
for nm in names:
    row = []
    for c in range(1, 51):
        k = sum(t.count(nm) for t in text[str(c)].values())
        row.append(k)
    by[nm] = row
out["names"] = by

# 3. 家譜密度：每章含「生了」「歲」等詞的節比例（家譜章判斷）
gen = []
for c in range(1, 51):
    vs = text[str(c)]
    k = sum(1 for t in vs.values() if ("生了" in t or "歲" in t or "的兒子是" in t or "的兒子" in t and "族長" in t))
    gen.append((c, len(vs), k, round(k/len(vs), 2)))
out["genealogy"] = gen

# 4. 段落標記（同一節同時含「後代」與「記在」兩個詞，或含「家譜」；搜尋詞只用 2 字詞，不寫經文句子，D-011）
tol = [(int(c), int(v)) for c, vs in text.items() for v, t in vs.items() if ("後代" in t and "記在" in t) or "家譜" in t]
out["toledot"] = tol

# 5. 子句長度與重複
clauses = []
for c, vs in text.items():
    for v, t in vs.items():
        for a, b in pieces(t):
            s = t[a:b].strip(BC)
            clauses.append((int(c), int(v), s))
lens = [nchar(s) for _, _, s in clauses]
out["clause_count"] = len(clauses)
out["clause_len_hist"] = collections.Counter(min(L // 5 * 5, 30) for L in lens)
cnt = collections.Counter(s for _, _, s in clauses if nchar(s) >= 4)
dup = [(n, len([1 for *_, s2 in clauses if s2 == s])) for s, n in cnt.items() if n > 1]
out["dup_clause_kinds"] = len(dup)
out["dup_clause_instances"] = sum(n for s, n in cnt.items() if n > 1)
# 各章重複子句比例（唯一性風險）
per = []
for c in range(1, 51):
    cl = [s for cc, _, s in clauses if cc == c and nchar(s) >= 4]
    d = sum(1 for s in cl if cnt[s] > 1)
    per.append((c, len(cl), d))
out["dup_per_chapter"] = [p for p in per if p[1] and p[2] / p[1] >= 0.15]
# 每節可做為「唯一片段」的節數（任一子句長度 6～25 且全書唯一）
uniq_v = collections.Counter()
for c, vs in text.items():
    for v, t in vs.items():
        ok = any(6 <= nchar(t[a:b].strip(BC)) <= 25 and cnt[t[a:b].strip(BC)] == 1 for a, b in pieces(t))
        if ok: uniq_v[int(c)] += 1
out["verses_with_unique_clause"] = sum(uniq_v.values())
out["low_unique_chapters"] = [(c, uniq_v[c], len(text[str(c)])) for c in range(1, 51) if uniq_v[c] / len(text[str(c)]) < 0.6]
print(json.dumps(out, ensure_ascii=False, default=str))
