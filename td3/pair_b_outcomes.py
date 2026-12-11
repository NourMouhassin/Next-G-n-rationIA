#!/usr/bin/env python3
"""Independent TD3-B audit. Run: python td3/pair_b_outcomes.py [path/to/td3].
Reads A's inputs and table, writes nothing; no provider calls. Decimal USD.
"""
import csv, json, sys
from collections import Counter
from decimal import Decimal as D
from pathlib import Path

NA = 'N/A'
E, A = D(100), D(5)
def read(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))
def number(s):
    return None if s in (None, '', NA) else D(s)
def fmt(v):
    return NA if v is None else format(v, 'f')
def same(x, y):
    return number(x) == y

def main(root):
    data = root/'data'
    original = read(data/'traces-td1.csv')
    day = read(data/'day/traces-day-model.csv')
    rows = original + day
    reference = read(data/'reference-td1.csv')
    refs = {r['case_id']: int(r['revenue_cents']) for r in reference}
    assert len(reference) == len(refs) == 20 and set(refs) == {f'C{i:02}' for i in range(1,21)}
    prices = {(r['provider'],r['model_id']):r for r in read(data/'day/day-prices.csv')}
    cfgs = json.loads((data/'configurations.json').read_text())
    table = {r['configuration']:r for r in read(root/'configuration-table.csv')}
    by = {}
    for r in rows:
        assert r['case_id'] in refs and int(r['reference']) == refs[r['case_id']]
        key = (r['model_requested'],r['case_id'])
        by.setdefault(key, []).append(r)
    for rr in by.values():
        assert len({r['provider'] for r in rr}) == 1
    def value(r):
        if r['http_status'] != '200' or r['verdict'] not in ('correct','incorrect') or r['value'] == '':
            return None
        return int(r['value'])
    def cost(r):
        if r['http_status'] != '200':
            assert r['http_status'] == '429' and not r['tokens_prompt'] and not r['tokens_completion'], 'Verify refusal before assigning zero'
            return D(0)
        p = prices.get((r['provider'],r['model_requested']),{})
        args = [number(r['tokens_prompt']),number(r['tokens_completion']),number(p.get('input_usd_per_million')),number(p.get('output_usd_per_million'))]
        if None in args: return None
        x,y,i,o=args
        return (x*i+y*o)/D(1000000)
    # Audit every trace verdict independently, including invalid SQL and refused attempts.
    for r in rows:
        v = value(r)
        if v is not None:
            assert r['verdict'] == ('correct' if v == refs[r['case_id']] else 'incorrect')
    per_call = read(root/'per-call-costs.csv')
    call_index = {(r['cell_id'],r['attempt']):r for r in per_call}
    assert len(call_index) == len(per_call)
    for r in rows:
        key = (r['cell_id'],r['attempts'])
        if key in call_index:
            assert same(call_index[key]['api_equivalent_usd_ex_tax'],cost(r)), f'Per-call discrepancy: {key}'
    cfgs.append({'id':'Qwen alone (supplementary)','kind':'single','panel':['qwen/qwen3.8-27b']})
    failures=[]
    print('configuration,correct,incorrect,abstentions,attempts,refused,known_usage,costed,api_total,known_subtotal,api_per_question,actual_spend,business_per_question,total_per_question')
    for cfg in cfgs:
        name=cfg['id']; routing=cfg['kind']=='routing'
        first={q:f['first'] for f in cfg.get('families',{}).values() for q in f['cases']}
        if routing: assert set(first)==set(refs) and sum(len(f['cases']) for f in cfg['families'].values())==20
        selected=[]; outcomes=Counter(); exceptions=[]
        for q,ref in sorted(refs.items()):
            panel=[first[q]] if routing else cfg['panel']
            assert len(panel)==len(set(panel))
            latest=[]
            for m in panel:
                attempts=by.get((m,q))
                assert attempts, f'Missing trace: {m}, {q}; do not count as abstention'
                selected.extend(attempts)
                latest.append(max(attempts,key=lambda r:int(r['attempts'])))
            vals=[value(r) for r in latest]
            k=cfg.get('threshold',1)
            if k>1: assert len(panel)//2<k<=len(panel)
            # Same strict-majority contract as TD2: invalid/refused member stays in n;
            # never consult reference when selecting the vote.
            votes=Counter(v for v in vals if v is not None)
            winner=next((v for v,n in votes.items() if n>=k),None)
            result='abstentions' if winner is None else 'correct' if winner==ref else 'incorrect'
            outcomes[result]+=1
            if result!='correct': exceptions.append(f'{q} {result}: {vals} -> {winner}; ref={ref}')
        c,f,b=(outcomes[k] for k in ('correct','incorrect','abstentions'))
        assert c+f+b==20
        costs=[cost(r) for r in selected]
        refused=sum(r['http_status']!='200' for r in selected)
        known=sum(r['http_status']=='200' and r['tokens_prompt']!='' and r['tokens_completion']!='' for r in selected)
        costed=sum(r['http_status']=='200' and x is not None for r,x in zip(selected,costs))
        subtotal=sum((x for x in costs if x is not None),D(0)) if any(x is not None for x in costs) else None
        total=None if None in costs else subtotal
        calls=None if total is None else total/20
        spend=[D(0) if r['http_status']!='200' else number(r['cost_native']) for r in selected]
        actual=None if None in spend else sum(spend,D(0))
        business=(f*E+b*A)/20
        final=None if calls is None else calls+business
        print(','.join(map(str,[name,c,f,b,len(selected),refused,known,costed,*map(fmt,[total,subtotal,calls,actual,business,final])])))
        print(name+': '+('; '.join(exceptions) or 'all 20 correct'),file=sys.stderr)
        if name in table:
            expected={'correct':D(c),'incorrect':D(f),'abstentions':D(b),'attempts':D(len(selected)),'access_failures':D(refused),'known_usage_attempts':D(known),'costed_attempts':D(costed),'api_equivalent_usd_ex_tax':total,'known_subtotal_usd_ex_tax':subtotal,'api_equivalent_per_question_usd_ex_tax':calls,'actual_spend_usd_ex_tax':actual}
            for col,v in expected.items():
                if not same(table[name][col],v): failures.append((name,col,table[name][col],fmt(v)))
            if table[name]['coverage']!=f'{costed}/{known}': failures.append((name,'coverage',table[name]['coverage'],f'{costed}/{known}'))
    if failures:
        for f in failures: print('DIVERGENCE: '+str(f),file=sys.stderr)
        raise SystemExit(1)
    print('All six configurations match Pair A on 12 checked numeric/coverage fields; per-call prices match where listed.',file=sys.stderr)

if __name__=='__main__':
    main(Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parent)
