"""經文取用的唯一入口（D-011：經文一律由程式從原文檔取出，不由人或 AI 輸入）。

引文模板：{{q:章:節:起:迄}} 代表該節第「起」到第「迄」個字（Python 切片，迄不含），
顯示時由 render() 從該卷原文檔（books/<key>/cuv.json）取出原文並加上「」。
"""
import json
import re

Q_RE = re.compile(r"\{\{q:(\d+):(\d+):(\d+):(\d+)\}\}")
MIN_RUN = 6  # 編者文字中，與經文逐字相同達此長度即視為引文，必須改用模板


def load_text(path):
    """path：原文檔路徑（books/<key>/cuv.json）；一般改用 books.Book(key).text()。"""
    return json.load(open(path, encoding="utf-8"))["chapters"]


def verse(text, ch, v):
    return text[str(ch)][str(v)]


def render(s, text, brackets=True):
    def rep(m):
        ch, v, a, b = map(int, m.groups())
        frag = verse(text, ch, v)[a:b]
        return f"「{frag}」" if brackets else frag
    return Q_RE.sub(rep, s)


def find_runs(s, text, scope_refs):
    """在編者文字 s 中找出與經文逐字相同、長度 >= MIN_RUN 的片段。
    回傳 [(start, end, ch, v, a, b)]；優先在 scope_refs（[(ch, v), ...]）中找。"""
    plain = Q_RE.sub(lambda m: "\0" * len(m.group(0)), s)  # 已是模板的部分不再處理
    allv = [(int(c), int(v)) for c, vs in text.items() for v in vs]
    order = list(scope_refs) + [x for x in allv if x not in set(scope_refs)]
    runs, i = [], 0
    while i < len(plain):
        best = None
        for ch, v in order:
            t = verse(text, ch, v)
            j = i + MIN_RUN
            if j > len(plain) or plain[i:j] not in t:
                continue
            while j < len(plain) and plain[i:j + 1] in t:
                j += 1
            if best is None or j - i > best[1] - best[0]:
                best = (i, j, ch, v, t.index(plain[i:j]))
            if (ch, v) in scope_refs and best and best[2:4] == (ch, v):
                break  # 範圍內找到就優先採用
        if best:
            i0, j0, ch, v, a = best
            runs.append((i0, j0, ch, v, a, a + (j0 - i0)))
            i = j0
        else:
            i += 1
    return runs


def templatize(s, text, scope_refs):
    out, last = [], 0
    for i, j, ch, v, a, b in find_runs(s, text, scope_refs):
        out.append(s[last:i])
        out.append(f"{{{{q:{ch}:{v}:{a}:{b}}}}}")
        last = j
    out.append(s[last:])
    return "".join(out)
