"""Bind each printed bullet to its draft's unique stable ID and frozen evidence."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path

def norm(s):
    return " ".join(s.split()) if isinstance(s,str) else ""

def bind(audit, packet, sources):
    if not isinstance(sources,dict) or not isinstance(packet,list):
        raise ValueError("invalid_packet")
    seen=Counter(r.get("id") for r in packet if isinstance(r,dict) and isinstance(r.get("id"),str))
    text=Counter(norm(r.get("draft_text")) for r in packet if isinstance(r,dict))
    by_text={}
    for entry in packet:
        if not isinstance(entry,dict):
            raise ValueError("invalid_entry")
        ident=entry.get("id")
        if not isinstance(ident,str) or not ident.strip() or seen[ident]!=1 or not norm(entry.get("draft_text")):
            raise ValueError("missing_or_duplicate_id_or_text")
        k=norm(entry["draft_text"])
        if text[k]!=1:
            continue
        key=entry.get("source_block")
        q=entry.get("exact_quote")
        src=sources.get(key) if isinstance(key,str) else None
        if isinstance(src,str) and isinstance(q,str) and len(q.strip())>=12 and q in src:
            by_text[k]={"draft_id":ident,"source_block":key,"exact_quote":q,
                       "source_block_sha256":hashlib.sha256(src.encode()).hexdigest()}
    observed=audit["bullets"]
    indices=[r["index"] for r in observed]
    if any(type(i) is not int or i<0 for i in indices) or len(indices)!=len(set(indices)):
        raise ValueError("invalid_word_bullet_indices")
    counts=Counter(norm(r.get("selected_printed_text")) for r in observed)
    result={}; unresolved=[]
    for r in observed:
        pos=str(r["index"])
        k=norm(r.get("selected_printed_text"))
        if k in by_text and counts[k]==1:
            result[pos]=by_text[k]
        else:
            unresolved.append(pos)
    return {"pdf_sha256":audit["pdf_sha256"],"bindings":result,"unresolved":unresolved}

def main():
    p=argparse.ArgumentParser()
    for k in ("word_audit","draft_packet","trusted_source_blocks","output_bindings"):
        p.add_argument(k,type=Path)
    a=p.parse_args()
    load=lambda path:json.loads(path.read_bytes())
    r=bind(load(a.word_audit),load(a.draft_packet),load(a.trusted_source_blocks))
    with a.output_bindings.open("x",encoding="utf-8") as f:
        json.dump(r["bindings"],f,ensure_ascii=False,indent=2)
    print(json.dumps({k:v for k,v in r.items() if k!="bindings"}))
if __name__=="__main__":
    main()
