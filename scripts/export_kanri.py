"""23区ルール見張り番の『管理人（清掃員）の決まり』（kanri_rules.json）を表に書き出す。
使い方: python3 scripts/export_kanri.py <kanri_rules.json のパス>
"""
import csv, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from export import WARDS

STATUS = {"ok": "戸数ごとの日数・時間の決まりあり", "nohours": "日数・時間の決まりなし", "out": "対象外", "unknown": "未確認"}

def tier_rows(base, r, era):
    kk = r.get("kanriKind") or {}
    T = r.get("taisho") or {}
    common = {
        **base, "時期": era or "現行",
        "決まりの強さ": f'{kk.get("k","")}・{kk.get("s","")}'.strip("・"),
        "根拠": r.get("doc", ""), "かかる建物": T.get("plain", "") or r.get("target", ""),
        "状態": STATUS.get(r.get("status"), r.get("status", "")),
        "収集日に居ることを条文で求める": "はい" if r.get("collect") else "",
        "収集日に道路側へ持ち出す": "はい" if r.get("carry") else "",
        "決まりが無い・弱い理由": r.get("why", "") or r.get("duty", ""),
        "注記": r.get("note", ""),
        "出典URL": " ".join(s["u"] for s in r.get("src", [])),
        "出典の引用": " ／ ".join(s["q"] for s in r.get("src", []) if s.get("q")),
    }
    tiers = r.get("tiers") or [None]
    out = []
    for t in tiers:
        row = dict(common)
        if t:
            row.update({
                "戸数の下限": t.get("min", 1), "戸数の上限": t.get("max", ""),
                "週の日数": "毎日（常駐）" if t.get("residual") else ("" if t.get("days") is None else t["days"]),
                "1日の時間": 24 if t.get("residual") else ("" if t.get("hours") is None else t["hours"]),
                "内容": t.get("label", ""),
                "緩和": (t.get("relax") or {}).get("label", ""),
            })
            if t.get("collect"): row["収集日に居ることを条文で求める"] = "はい"
        out.append(row)
    return out

def main(src):
    data = json.load(open(src, encoding="utf-8"))
    out = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    fields = ["区コード", "区", "時期", "決まりの強さ", "根拠", "かかる建物", "状態", "戸数の下限", "戸数の上限",
              "週の日数", "1日の時間", "内容", "緩和", "収集日に居ることを条文で求める", "収集日に道路側へ持ち出す",
              "決まりが無い・弱い理由", "注記", "変更の予定", "出典URL", "出典の引用"]
    rows = []
    for key, name, code, qid in WARDS:
        r = data[key]
        y = " ／ ".join(f'{x["from"]}：{x["t"]}（{x.get("st","")}）' for x in r.get("yotei", []))
        base = {"区コード": code, "区": name, "変更の予定": y}
        rows += tier_rows(base, r, r.get("era"))
        if r.get("alt"):
            rows += tier_rows(base, {**r.get("alt"), "kanriKind": r.get("kanriKind"), "taisho": r.get("taisho")}, r["alt"].get("era"))
    with open(os.path.join(out, "kanri_23ku.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore"); w.writeheader(); w.writerows(rows)
    print(len(rows), "行")

if __name__ == "__main__":
    main(sys.argv[1])
