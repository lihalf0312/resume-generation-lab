"""Fail closed if project bullets quote facts from a different project."""
import argparse
import json
import re
from pathlib import Path
try:
    from rank_word_candidates import inventory_sha
except ModuleNotFoundError:
    import runpy
    inventory_sha=runpy.run_path(str(Path(__file__).with_name("rank_word_candidates.py")))["inventory_sha"]

def check(audit, project_index, bindings, evidence):
    digest=audit.get("pdf_sha256")
    if not isinstance(digest,str) or re.fullmatch(r"[0-9a-f]{64}",digest) is None:
        raise ValueError("missing_or_invalid_pdf_hash")
    inventory=audit.get("bullets")
    inventory_digest=inventory_sha(inventory)
    if inventory_digest is None:
        raise ValueError("missing_sections_in_printed_inventory")
    rows=[x for x in inventory if x.get("section_key")=="projects"]
    expected=set()
    issues=[]
    for x in rows:
        index=str(x["index"])
        if index in expected:
            raise ValueError("duplicate_project_bullet_index")
        expected.add(index)
        slot=f"{x['section_index']}:{x['item_index']}"
        owner=project_index.get(slot)
        b=bindings.get(index)
        if not isinstance(owner,str) or not isinstance(b,dict):
            issues.append({"index":index,"reason":"missing_verified_project_or_binding"})
            continue
        if b.get("project_id")!=owner:
            issues.append({"index":index,"reason":"claim_project_mismatch"})
            continue
        source=evidence.get(owner)
        quote=b.get("exact_quote")
        if not isinstance(source,str) or not isinstance(quote,str) or len(quote.strip())<12 or quote not in source:
            issues.append({"index":index,"reason":"quote_not_in_owning_project"})
    return {"pdf_sha256":digest,"printed_inventory_sha256":inventory_digest,"project_bullets":len(rows),"project_scope_pass":not issues,"issues":issues}

def main():
    p=argparse.ArgumentParser()
    for k in ("word_project_inventory","verified_project_index","bullet_bindings","project_source_blocks"):
        p.add_argument(k,type=Path)
    a=p.parse_args()
    load=lambda x:json.loads(x.read_bytes())
    r=check(*(load(x) for x in (a.word_project_inventory,a.verified_project_index,a.bullet_bindings,a.project_source_blocks)))
    print(json.dumps({r["pdf_sha256"]:r},ensure_ascii=False,indent=2))
    return 0 if r["project_scope_pass"] else 2
if __name__=="__main__":
    raise SystemExit(main())
