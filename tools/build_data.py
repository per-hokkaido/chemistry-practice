"""問題データベース(sqlite)から、アプリが読む docs/data.json を作る。
使い方: python3 tools/build_data.py chemistry_adaptive.sqlite
問題ID・類題番号は学習記録と結びつくので、公開後は付け直さないこと。"""
import json, pathlib, re, sqlite3, sys

src = pathlib.Path(sys.argv[1]).resolve()
out = pathlib.Path(__file__).resolve().parent.parent / "docs" / "data.json"
db = sqlite3.connect(f"{src.as_uri()}?mode=ro", uri=True)

# 赤シートで隠す語句（項目ID <タブ> 語句/語句…）
keys = dict(l.split("\t") for l in (pathlib.Path(__file__).with_name("sheet_keys.tsv")).read_text(encoding="utf-8").splitlines() if l)
topics = {i: [a, t, p, keys[i].split("/")] for i, a, t, p in db.execute("select id,area,title,principle from topics")}
options = {i: [s, t, f, k] for i, s, t, f, k in db.execute(
    "select option_id,statement,is_true,feedback,topic_id from option_bank")}
links, routes, vopts = {}, {}, {}
for q, p, o in db.execute("select question_id,position,option_id from option_links order by 1,2"):
    links.setdefault(q, []).append(o)
for q, p, v, h in db.execute("select question_id,wrong_position,variant_id,hint from retry_routes"):
    routes.setdefault(q, {})[p] = [v, h]
for v, o, a in db.execute("select variant_id,option_id,is_answer from variant_options order by variant_id,position"):
    vopts.setdefault(v, []).append((o, a))
answers = dict(db.execute("select question_id,position from choices where is_answer=1"))
EXAM = {"本試": "本試験", "追再": "追・再試験", "第1": "第1日程", "第2": "第2日程"}
exam = lambda e: f"20{e[:2]}年度 {EXAM[e[2:]]}"  # もとの問題の出典
questions = [dict(id=i, no=n, t=t, s=s, o=links[i], a=answers[i], r=routes[i], e=f"{exam(e)} {sec}")
             for i, n, t, s, e, sec in db.execute("select id,no,topic_id,stem,exam,section from questions order by no")]
variants = {v: dict(s=s, o=[o for o, _ in vopts[v]], a=[a for _, a in vopts[v]].index(1) + 1)
            for v, s in db.execute("select variant_id,stem from variants")}

# 色の見本（tools/colors.tsv）。idは覚えた記録と結びつくので変えない
colors, chips = {}, {}
for line in pathlib.Path(__file__).with_name("colors.tsv").read_text(encoding="utf-8").splitlines()[1:]:
    cid, name, how, state, color, code, ids = line.split("\t")
    assert state in ("沈殿", "水溶液", "気体") and cid not in colors, cid
    colors[cid] = [name, how, state, color, code]
    for o in map(int, ids.split()):
        assert o in options, (cid, o)
        chips.setdefault(o, []).append(cid)

# 構造式（図は tools/structures.json、どの記述に出すかは tools/structure_links.tsv）
structures = json.loads(pathlib.Path(__file__).with_name("structures.json").read_text(encoding="utf-8"))
shapes = {}
for line in pathlib.Path(__file__).with_name("structure_links.tsv").read_text(encoding="utf-8").splitlines()[1:]:
    o, ids = line.split("\t")
    shapes[int(o)] = ids.split()
    assert int(o) in options and all(i in structures for i in shapes[int(o)]), line

# 要点ごとの図（tools/figures.py の FIG。確認が済んだものを READY に足す）
import figures, figures_inorg, figures_poly
READY = [figures, figures_inorg, figures_poly]
figs = {k: v for m in READY for k, v in m.FIG.items()}
assert all(k in topics for k in figs), set(figs) - set(topics)

# 整合性の確認：1つでも合わなければ書き出さない
for q in questions:
    assert len(q["o"]) == 4 and set(q["r"]) == {1, 2, 3, 4} - {q["a"]}, q["id"]
    assert all(v in variants for v, _ in q["r"].values()), q["id"]
    rows = db.execute("select statement,is_true,feedback from choices where question_id=? order by position", (q["id"],))
    assert [tuple(options[o][:3]) for o in q["o"]] == list(rows), q["id"]
for i, (_, t, p, ks) in topics.items():
    assert all(k in p for k in ks), f"{i} 赤シートの語句が要点の文にない: {ks}"
assert all(len(v["o"]) == 4 for v in variants.values())

# ○×モード：記述を1つだけで出すので、元の問題文の主題を前置きにする {主題: [記述番号]}
OX_SKIP = {999}  # 1つだけでは解釈が分かれる記述
OX_HEAD = {"負の疎水コロイドに等濃度の塩化物水溶液を加える。凝析": "負の疎水コロイドに等濃度の塩化物水溶液を加えたときの凝析",
           "Fe²⁺とS²⁻を含む各溶液の混合直後のイオン積をQ、溶解度積をKとする。": "FeSの沈殿（混合直後のイオン積Q、溶解度積K）"}
ox = {}
for q in [*questions, *variants.values()]:
    m = re.fullmatch(r"(.+?)(?:について、?)?(?:正しいもの|誤っているもの)を一つ選べ。", q["s"])
    ids = ox.setdefault(OX_HEAD.get(m[1], m[1]), set())
    ids.update(o for o in q["o"] if o not in OX_SKIP)
ox = {h: sorted(v) for h, v in ox.items()}
assert len({o for v in ox.values() for o in v}) == sum(map(len, ox.values())), "同じ記述に主題が2つある"

out.write_text(json.dumps(dict(ox=ox, topics=topics, options=options, questions=questions, variants=variants, colors=colors, chips=chips, structures=structures, shapes=shapes, figs=figs),
                          ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
print(f"○× {sum(map(len, ox.values()))} / 元問題 {len(questions)} / 類題 {len(variants)} / {out.stat().st_size // 1024} KB")
