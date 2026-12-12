"""Rank Word-rendered variants without treating layout or fact checks as interchangeable."""
import argparse, hashlib, json, math, pathlib, re
SHA=re.compile(r"[0-9a-f]{64}")
def fetch(p):
    return json.loads(pathlib.Path(p).read_text(encoding="utf-8-sig"))
def fit(row):
    return (row.get("page_count")==1 and row.get("a4") is True and
            row.get("selectable_complete") is True and row.get("strict_style_pass") is True)
def score(row):
    count=lambda k:max(0,row[k]) if type(row.get(k)) is int else 999
    g=row.get("bottom_gap_pt")
    gap=max(0,float(g)-48) if type(g) in (int,float) and math.isfinite(g) else 999
    return (not fit(row), row.get("selectable_complete") is not True,
            row.get("page_count")!=1, row.get("a4") is not True,
            count("below_half"), gap, row["case_id"])
def inventory_sha(rows):
    if not isinstance(rows,list) or not rows or any(not isinstance(x,dict) or not x.get("section_key") for x in rows):
        return None
    fields=("index","section_key","section_index","item_index","selected_printed_text")
    if any(any(x.get(k) is None for k in fields) for x in rows):
        return None
    rows=[[x[k] for k in fields] for x in rows]
    if any(type(x[0]) is not int for x in rows) or len({x[0] for x in rows})!=len(rows):
        return None
    return hashlib.sha256(json.dumps(sorted(rows),ensure_ascii=False,separators=(",",":")).encode()).hexdigest()
def assess(audit, hashes, facts, sources=None, scopes=None):
    sources=sources or {}
    scopes=scopes or {}
    rows=audit.get("results")
    if not isinstance(rows,list):raise ValueError("missing Word audit results")
    ids=set(); result={"ready":[],"diagnostic":[],"rejected":[]}
    for row in sorted(rows,key=score):
        cid=row["case_id"]; d=row.get("pdf_sha256")
        if cid in ids:raise ValueError("duplicate candidate ID")
        ids.add(cid)
        if not isinstance(d,str) or not SHA.fullmatch(d) or (hashes and hashes.get(cid)!=d):
            result["rejected"].append({"case_id":cid,"reason":"missing_or_stale_pdf_hash"});continue
        record=facts.get(d)
        ok=isinstance(record,dict) and record.get("verdict")=="pass" and record.get("report_complete") is True and record.get("audit_mode")=="two_pass_exact_quote" and record.get("unresolved_count")==0 and type(record.get("claim_count")) is int and record["claim_count"]>0 and isinstance(record.get("source_sha256"),str) and SHA.fullmatch(record["source_sha256"]) and sources.get(cid)==record["source_sha256"]
        scope=scopes.get(d)
        inventory=inventory_sha(row.get("bullets"))
        scope_ok=(inventory is not None and isinstance(scope,dict) and scope.get("pdf_sha256")==d and scope.get("printed_inventory_sha256")==inventory and scope.get("project_scope_pass") is True)
        where="ready" if hashes and fit(row) and ok and scope_ok else "diagnostic"
        result[where].append({"case_id":cid,"pdf_sha256":d,"layout_pass":fit(row),"fact_pass":bool(ok),"project_scope_pass":bool(scope_ok),"file_hash_verified":bool(hashes),"short_tails":row.get("below_half"),"bottom_gap_pt":row.get("bottom_gap_pt"),"layout_blockers":row.get("layout_blockers",[])})
    return result
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("audit");p.add_argument("--observed-hashes");p.add_argument("--facts");p.add_argument("--source-hashes");p.add_argument("--project-scopes")
    a=p.parse_args()
    x=assess(fetch(a.audit),fetch(a.observed_hashes) if a.observed_hashes else {},fetch(a.facts) if a.facts else {},fetch(a.source_hashes) if a.source_hashes else {},fetch(a.project_scopes) if a.project_scopes else {})
    print(json.dumps(x,ensure_ascii=False,indent=2))
if __name__=="__main__":main()
