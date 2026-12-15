"""23区ルール見張り番の収集曜日データ（gomi_days.json）を、誰でも使える表に書き出す。
使い方: python3 scripts/export.py <gomi_days.json のパス>
"""
import csv, json, sys, os

WARDS = [  # (内部名, 区名, 全国地方公共団体コード, Wikidata)
 ("chiyoda","千代田区","131016","Q214051"),("chuo","中央区","131024","Q212704"),("minato","港区","131032","Q190088"),
 ("shinjuku","新宿区","131041","Q179645"),("bunkyo","文京区","131059","Q212713"),("taito","台東区","131067","Q232641"),
 ("sumida","墨田区","131075","Q235135"),("koto","江東区","131083","Q215175"),("shinagawa","品川区","131091","Q233495"),
 ("meguro","目黒区","131105","Q233903"),("ota","大田区","131113","Q217234"),("setagaya","世田谷区","131121","Q231645"),
 ("shibuya","渋谷区","131130","Q193638"),("nakano","中野区","131148","Q234087"),("suginami","杉並区","131156","Q232631"),
 ("toshima","豊島区","131164","Q236680"),("kita","北区","131172","Q235130"),("arakawa","荒川区","131181","Q232624"),
 ("itabashi","板橋区","131199","Q232635"),("nerima","練馬区","131202","Q232655"),("adachi","足立区","131211","Q213464"),
 ("katsushika","葛飾区","131229","Q232628"),("edogawa","江戸川区","131237","Q214056"),
]
DOW = "月火水木金土日"

def days(v):
    """曜日の表し方をそろえる。週ごとの指定は区の表の書き方（t）をそのまま残す。"""
    if v is None: return ""
    if isinstance(v, list): return "・".join(DOW[i] for i in v)
    if isinstance(v, dict):
        if v.get("every"): return "毎週" + "・".join(DOW[i] for i in v["dow"])
        if v.get("weeks"): return "第" + "・".join(map(str, v["weeks"])) + " " + "・".join(DOW[i] for i in v["dow"])
        if v.get("alt"): return "隔週 " + "・".join(DOW[i] for i in v["dow"])
        return "・".join(DOW[i] for i in v.get("dow", []))
    return str(v)

def ban(b):
    if not b: return ""
    return "、".join(f"{a}" if a == z else f"{a}〜{z}" for a, z in b)

def chome(c):
    if not c: return ""
    return "・".join(map(str, c))

def main(src):
    data = json.load(open(src, encoding="utf-8"))
    out = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    rows, srcs, jrecs = [], [], []
    for key, name, code, qid in WARDS:
        w = data[key]
        chk = w.get("check") or {}
        srcs.append({
            "区コード": code, "区": name, "Wikidata": f"http://www.wikidata.org/entity/{qid}",
            "主の資料": w["title"], "主の資料URL": w["src"], "主の資料の日付": w.get("date", ""),
            "照合の資料": chk.get("withTitle", ""), "照合の資料URL": chk.get("with", ""),
            "照合で一致した数": chk.get("match", ""), "照合で食い違った数": len(chk.get("diff") or []) if chk else "",
            "有効な期間": w.get("valid", ""), "取得日": w.get("got", ""), "区の注記": w.get("note", ""),
        })
        for r in w["rows"]:
            d = r.get("d") or {}
            rec = {
                "区コード": code, "区": name, "町名": r["town"], "丁目": chome(r.get("chome")), "番": ban(r.get("ban")),
                "建物・場所の条件": r.get("bldg", "") or "",
                "燃やすごみ": days(d.get("burn")), "燃やさないごみ": days(d.get("funen")),
                "資源": days(d.get("shigen")), "プラスチック": days(d.get("pla")),
                "ペットボトル": days(d.get("pet")), "その他": days(d.get("other")),
                "区へ確かめが要る": r.get("ask", "") or "",
                "資料どうしで地区が食い違う": "はい" if r.get("conflict") else "",
                "主の資料URL": w["src"].split(" ")[0],
            }
            rows.append(rec)
            jrecs.append({"@type": "schema:Place", "ward": f"http://www.wikidata.org/entity/{qid}",
                          "lgCode": code, **{k: v for k, v in rec.items() if v != "" and k not in ("区コード",)}})
    fields = list(rows[0].keys())
    with open(os.path.join(out, "gomi_23ku.csv"), "w", encoding="utf-8-sig", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=fields); wr.writeheader(); wr.writerows(rows)
    with open(os.path.join(out, "sources.csv"), "w", encoding="utf-8-sig", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=list(srcs[0].keys())); wr.writeheader(); wr.writerows(srcs)
    doc = {"@context": {"schema": "https://schema.org/", "@vocab": "https://github.com/kentaro-wq/gomi-23ku-opendata#",
                       "ward": {"@id": "schema:containedInPlace", "@type": "@id"}, "name": "schema:name", "license": {"@id": "schema:license", "@type": "@id"}},
           "@id": "gomi_23ku", "name": "東京23区 町丁目別 ごみ・資源の収集曜日（令和8年度）",
           "license": "https://creativecommons.org/licenses/by/4.0/", "@graph": jrecs}
    with open(os.path.join(out, "gomi_23ku.jsonld"), "w", encoding="utf-8") as f:
        json.dump(doc, f, ensure_ascii=False, indent=1)
    print(len(rows), "行", len(srcs), "区")

if __name__ == "__main__":
    main(sys.argv[1])
