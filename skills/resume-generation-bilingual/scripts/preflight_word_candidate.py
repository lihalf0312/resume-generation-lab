import argparse,copy,json
from pathlib import Path

def check(candidate, profile):
    if not isinstance(candidate,dict): return None,['candidate_invalid']
    if candidate.get('state')!='ready' or candidate.get('necessary_questions'):
        return None,['candidate_not_ready']
    name=profile.get('display_name') if isinstance(profile,dict) else None
    if not isinstance(name,str) or not name.strip() or any(ord(c)<32 for c in name) or len(name)>120:
        return None,['trusted_display_name_missing_or_invalid']
    candidate=copy.deepcopy(candidate)
    r=candidate.get('resume')
    if not isinstance(r,dict): return None,['resume_invalid']
    sections=r.get('sections')
    if not isinstance(sections,list) or not sections: return None,['sections_invalid']
    text=lambda x: isinstance(x,str) and not any(ord(c)<32 for c in x)
    errors=[]
    for i,s in enumerate(sections):
        if not isinstance(s,dict) or not all(text(s.get(k)) and s[k].strip() for k in ('purpose','heading')) or not isinstance(s.get('items'),list) or not s['items']:
            errors.append(f'section_{i}_invalid'); continue
        for j,it in enumerate(s['items']):
            if not isinstance(it,dict) or not all(text(it.get(k)) for k in ('heading','date')) or not isinstance(it.get('bullets'),list) or not all(text(b) and b.strip() for b in it['bullets']):
                errors.append(f'item_{i}_{j}_invalid')
    if errors: return None,errors
    fixed=r.get('name')!=name.strip()
    r['name']=name.strip()
    return candidate,['name_bound_from_trusted_profile'] if fixed else []

def main():
    p=argparse.ArgumentParser()
    for arg in ('candidate','trusted_profile','new_output'):p.add_argument(arg,type=Path)
    a=p.parse_args()
    r,notes=check(json.loads(a.candidate.read_bytes()),json.loads(a.trusted_profile.read_bytes()))
    print(json.dumps({'preflight_pass':r is not None,'diagnostics':notes}))
    if r is None:return 2
    with a.new_output.open('x',encoding='utf-8') as f:json.dump(r,f,ensure_ascii=False)
    return 0
if __name__=='__main__':raise SystemExit(main())
