import argparse,hashlib,json,re
from pathlib import Path
SHA=re.compile(r'[0-9a-f]{64}')
DECISIONS={'supported','partial','unsupported'}
def reconcile(pdf_sha, source, claims, first, second):
    if not isinstance(pdf_sha,str) or not SHA.fullmatch(pdf_sha):raise ValueError('invalid_pdf_sha256')
    if not source or not isinstance(claims,list) or not claims:raise ValueError('empty_source_or_inventory')
    text=source.decode('utf-8-sig')
    if not text.strip():raise ValueError('empty_source')
    inventory={}
    for c in claims:
        k=c.get('id');t=c.get('printed_text')
        if not isinstance(k,str) or not k.strip() or k in inventory or not isinstance(t,str) or not t.strip():raise ValueError('invalid_inventory')
        inventory[k]=t
    src=hashlib.sha256(source).hexdigest()
    bound=lambda a: isinstance(a,dict) and a.get('pdf_sha256')==pdf_sha and a.get('source_sha256')==src and isinstance(a.get('verdicts'),list)
    reviews=[]
    for a in (first,second):
        if not bound(a):raise ValueError('stale_or_unbound_review')
        d={}
        for v in a['verdicts']:
            k=v.get('id');decision=v.get('decision');quote=v.get('exact_quote')
            if k not in inventory or k in d or decision not in DECISIONS:raise ValueError('invalid_or_duplicate_review_id')
            literal=isinstance(quote,str) and len(quote.strip())>=8 and quote in text
            d[k]=(decision,literal)
        reviews.append(d)
    gaps={};a,b=reviews
    for k in inventory:
        if k not in a or k not in b:gaps[k]='missing_review'
        elif a[k][0]!=b[k][0]:gaps[k]='review_disagreement'
        elif a[k][0]!='supported':gaps[k]='not_supported'
        elif not a[k][1] or not b[k][1]:gaps[k]='missing_verbatim_evidence'
    return {pdf_sha:dict(verdict='pass' if not gaps else 'hold',report_complete=set(a)==set(b)==set(inventory),source_sha256=src,audit_mode='two_pass_exact_quote',claim_count=len(inventory),unresolved_count=len(gaps),diagnostics=gaps)}

def main():
    p=argparse.ArgumentParser()
    for arg in ('pdf','source','inventory','review_one','review_two'):p.add_argument(arg,type=Path)
    a=p.parse_args()
    load=lambda x:json.loads(x.read_bytes())
    pdf_sha=hashlib.sha256(a.pdf.read_bytes()).hexdigest()
    inventory=load(a.inventory)
    if inventory.get('pdf_sha256')!=pdf_sha:raise ValueError('stale_claim_inventory')
    result=reconcile(pdf_sha,a.source.read_bytes(),inventory['claims'],load(a.review_one),load(a.review_two))
    print(json.dumps(result,ensure_ascii=False,indent=2))
    return 0 if result[pdf_sha]['verdict']=='pass' else 2
if __name__=='__main__':raise SystemExit(main())
