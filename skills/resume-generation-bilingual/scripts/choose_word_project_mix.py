"""Choose which source-grounded, Word-measured project variant to review next."""
import argparse
import json
import math
from pathlib import Path

def select(audits, variants, observed):
    if len({r["case_id"] for r in audits}) != len(audits):
        raise ValueError("duplicate Word audit ID")
    audited = {r["case_id"]: r for r in audits}
    seen = set()
    grouped = {}
    for v in variants:
        cid, cohort, lang = (v[k] for k in ("case_id", "group", "language"))
        count, score = v["project_count"], v["evidence_score"]
        if cid in seen or not cohort or lang not in ("en", "zh"):
            raise ValueError("duplicate case or invalid group/language")
        if type(count) is not int or count < 0 or type(score) not in (int, float) or not math.isfinite(score) or score < 0:
            raise ValueError("invalid project count or evidence score")
        seen.add(cid)
        ranked = grouped.setdefault((cohort, lang), [])
        a = audited.get(cid, {})
        if not observed.get(cid) or a.get("pdf_sha256") != observed[cid] or a.get("selectable_complete") is not True:
            continue
        if a.get("content_flags"):
            continue
        bullets = a.get("bullets", [])
        slots = {x.get("item_index") for x in bullets if x.get("section_key") == "projects"}
        if None in slots or len(slots) != count:
            continue
        if a.get("page_count") != 1:
            continue
        strict = a.get("strict_style_pass") is True
        gap = a.get("bottom_gap_pt")
        if type(gap) not in (int, float) or not math.isfinite(gap) or gap < 0:
            continue
        tails = sum(x.get("width_band_pass") is not True or x.get("tail_orphan") is True for x in bullets)
        # Among eligible one-page diagnostics, prefer retaining role evidence over
        # mass deletion; it is not a pass. For strict ties, use fewer projects.
        if strict and tails:
            continue
        ranked.append(((0 if strict else 1, -score, 0 if strict else tails, count, gap, cid),
                       dict(case_id=cid, project_count=count, tail_failures=tails, bottom_gap_pt=gap,
                            state="word_layout_pass_only" if strict else "needs_reflow")))
    return [dict(group=k[0], language=k[1], **(min(q)[1] if q else {"state":"no_verified_one_page_variant"}))
            for k, q in sorted(grouped.items())]

def main():
    p = argparse.ArgumentParser()
    p.add_argument("variants", type=Path)
    p.add_argument("audits", type=Path)
    p.add_argument("observed", type=Path)
    a = p.parse_args()
    load = lambda f: json.loads(f.read_text(encoding="utf-8-sig"))
    print(json.dumps(select(load(a.audits)["results"], load(a.variants), load(a.observed)), ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
