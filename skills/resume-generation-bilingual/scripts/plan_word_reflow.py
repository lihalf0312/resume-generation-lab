import argparse,json,math
from pathlib import Path

def plan(row, offers, line_pt):
    if row.get('page_count')!=1 or row.get('selectable_complete') is not True or not 5<=line_pt<=30:
        raise ValueError('one_page_word_baseline_required')
    gap=row['bottom_gap_pt']
    if not math.isfinite(gap) or gap<0:raise ValueError('invalid_word_gap')
    obs={a['index']:a for a in row['bullets']}
    if not obs or len(obs)!=len(row['bullets']):raise ValueError('invalid_bullet_inventory')
    def points(a):
        w=a['final_width_pct']
        if not 0<=w<=125:raise ValueError('invalid_width')
        actual=a.get('width_band_pass')
        in_band=actual if isinstance(actual,bool) else 50<=w<=100
        return int(not in_band or a.get('tail_orphan',False)),int(in_band)
    opts={k:[(0,*points(b),None)] for k,b in obs.items()}
    seen=set()
    for a in offers:
        k=a['index'];name=a['variant_id']
        if k not in opts or not isinstance(name,str) or name in seen or type(a['lines']) is not int or not 1<=a['lines']<=4:raise ValueError('invalid_offer')
        seen.add(name)
        if a.get('same_source_evidence_checked') is True:
            opts[k].append((a['lines']-obs[k]['lines'],*points(a),name))
    states={0:(0,0,())}
    for k in sorted(opts):
        nxt={}
        for used,(short,negpref,ids) in states.items():
            for extra,fail,preferred,name in opts[k]:
                n=used+extra; new=(short+fail,negpref-preferred,ids+((name,) if name else ()))
                rank=lambda x:(x[0],x[1],len(x[2]),x[2])
                if n not in nxt or rank(new)<rank(nxt[n]):nxt[n]=new
        states=nxt
    results=[]
    for lines,(short,negpref,ids) in states.items():
        expected=gap-lines*line_pt
        if expected<8:continue
        order=(expected>48,short,max(0,expected-48),len(ids),abs(expected-32))
        results.append((order,dict(variant_ids=list(ids),extra_lines=lines,estimated_bottom_gap_pt=round(expected,2),projected_short_or_orphan=short,projected_within_width_band=-negpref,estimated_gap_within_target=expected<=48,fresh_word_pdf_required=True)))
    return [r for _,r in sorted(results,key=lambda x:x[0])[:4]]

def main():
    p=argparse.ArgumentParser()
    p.add_argument('word_audit_row',type=Path);p.add_argument('measured_variants',type=Path);p.add_argument('--line-pt',type=float,required=True)
    a=p.parse_args();load=lambda f:json.loads(f.read_bytes())
    print(json.dumps(plan(load(a.word_audit_row),load(a.measured_variants),a.line_pt),indent=2))
if __name__=='__main__':main()
