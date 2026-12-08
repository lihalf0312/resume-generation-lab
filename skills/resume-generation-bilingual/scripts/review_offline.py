"""Standalone offline résumé policy checks. Reads only explicit local JSON. No providers."""
import argparse, json, re
from decimal import Decimal, InvalidOperation
from pathlib import Path
WORK={'work','project'}
KIND={'education','work','project','skills'}
PERCENT=re.compile(r'\btop\s+([0-9.]+)\s*%',re.I)
RANK=re.compile(r'\b(\d[\d,]*)(?:st|nd|rd|th)?\s+(?:of|out of|among)\s+(\d[\d,]*)',re.I)
LEAD=re.compile(r'^\*\*[^*\n]{1,48}[:：]\*\*\s+\S')
def inspect(x):
 e=[]; notes=[]; lang=x['language']; sections=x['sections']; evidence=x.get('evidence',{})
 kinds=[s['kind'] for s in sections]
 if len(kinds)!=len(set(kinds)) or any(k not in KIND for k in kinds):e.append('SECTION_STRUCTURE')
 if 'skills' not in kinds or kinds[-1]!='skills':e.append('SKILLS_LAST')
 for s in sections:
  k=s['kind']; title=s['title']
  if not s['items']:e.append('EMPTY_SECTION')
  if lang=='en' and k in WORK and title!={'work':'Professional Experience','project':'Project Experience'}[k]:e.append('EN_SECTION_LABEL')
  if lang=='en' and k=='skills':
   if title not in {'Skills','Skills & Additional Information'} or (title=='Skills & Additional Information' and not any(it.get('additional') for it in s['items'])): e.append('EN_SKILLS_LABEL')
  for it in s['items']:
   if k in WORK|{'education'}:
    heading=it.get('heading',''); date=it.get('date','')
    if not heading.strip() or re.search(r'[\t\r\n]',heading+date):e.append('HEADING_INLINE')
    if not it.get('heading_source') or it.get('heading_source') not in evidence:e.append('HEADING_EVIDENCE')
    if date and it.get('date_source') not in evidence:e.append('DATE_EVIDENCE')
    if lang=='en' and re.search(r'[()]|\b(?:expected|anticipated|est(?:imated)?\.?)\b',date,re.I):e.append('EN_DATE_ANNOTATION')
    if lang=='zh' and re.search(r'[（(]\s*预计\s*[）)]',date):e.append('ZH_DATE_ANNOTATION')
    if lang=='en' and k=='education' and re.search(r'\bin[ -]+progress\b',heading,re.I):e.append('EN_EDUCATION_IN_PROGRESS_LABEL')
    if not date:notes.append('DATE_NOT_CONFIRMED_RENDER_WITHOUT_GUESS')
   bullets=it.get('bullets',[])
   if k in WORK and not 1<=len(bullets)<=3:e.append('WORK_PROJECT_BULLET_COUNT')
   for b in bullets:
    v=b['text']; links=b.get('source_ids',[])
    if not LEAD.match(v):e.append('BOLD_LEAD')
    if not links or not all(i in evidence for i in links):e.append('BULLET_EVIDENCE')
    lower=v.lower(); evidence_actions=set().union(*(set(evidence.get(i,{}).get('actions',[])) for i in links))
    if 'prompt design & evaluation' in lower and not {'prompt_design','prompt_evaluation'}<=evidence_actions:e.append('PROMPT_EVALUATION_EVIDENCE')
    if 'prompt engineering' in lower and not {'prompt_design','prompt_iteration'}<=evidence_actions:e.append('PROMPT_ITERATION_EVIDENCE')
    g=b.get('gaokao')
    if g is not None:
     if lang=='en':
      r,n=g.get('verified_rank'),g.get('verified_cohort')
      ms=PERCENT.findall(v); pairs=RANK.findall(v)
      if not (isinstance(r,int) and isinstance(n,int) and 1<=r<=n and (ms or pairs) and g.get('source_id') in links and evidence.get(g.get('source_id'),{}).get('rank_cohort')==[r,n]):
       e.append('EN_GAOKAO_UNVERIFIED')
      else:
       pm=PERCENT.search(v); rm=RANK.search(v)
       if not (pm and rm and pm.end()<=rm.start() and v[rm.start()-1:rm.start()]=='(' and v[rm.end():rm.end()+1]==')'):
        e.append('EN_GAOKAO_PERCENT_THEN_EXACT_IN_PARENS')
       if any(tuple(int(j.replace(',','')) for j in q)!=(r,n) for q in pairs):e.append('EN_GAOKAO_EXACT_MISMATCH')
       for pct in ms:
        try:
         observed=Decimal(pct); implied=Decimal(100)*r/n
         if not(0<observed<=100 and observed>=implied and observed-implied<Decimal(1).scaleb(observed.as_tuple().exponent)):e.append('EN_GAOKAO_PERCENT_MISMATCH')
        except (InvalidOperation,ValueError):e.append('EN_GAOKAO_PERCENT_MISMATCH')
    elif k=='education' and lang=='en' and re.search(r'\bgaokao\b',v,re.I) and (RANK.search(v) or PERCENT.search(v) or re.search(r'\btop\s+\d',v,re.I)):
     e.append('EN_GAOKAO_UNVERIFIED')
 return {'errors':sorted(set(e)),'review_notes':sorted(set(notes)),'human_review_required':True}
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('case',type=Path);a=p.parse_args()
 result=inspect(json.loads(a.case.read_text(encoding='utf-8-sig')))
 print(json.dumps(result,ensure_ascii=False));return bool(result['errors'])
if __name__=='__main__':raise SystemExit(main())
