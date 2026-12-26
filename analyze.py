"""Independent re-implementation plus near-miss and tuning analysis. python3 analyze.py"""
import csv, datetime as D
def load(n): return list(csv.DictReader(open('evidence/' + n + '.csv', newline='')))
ts = lambda s: D.datetime.fromisoformat(s.replace('Z', '+00:00')).timestamp()
E = list({tuple(r.values()): r for r in load('events')}.values())
R = {r['object_id'] for r in load('catalog') if r['sensitivity'] == 'restricted'}
K = load('changes')
X = sorted((e for e in E if e['action'] == 'export' and e['result'] == 'success'), key=lambda e: e['event_id'])
def docs(x, w, scope=('actor', 'device', 'session'), results=('success',), actions=('read',)):
    return sorted({r['object_id'] for r in E if r['action'] in actions and r['result'] in results and r['object_id'] in R
                   and all(r[f] == x[f] for f in scope) and 0 < ts(x['utc']) - ts(r['utc']) <= w})
def ticket(x):
    return [k['ticket'] for k in K if k['state'] == 'approved' and all(k[f] == x[f] for f in ('actor', 'device', 'session'))
            and ts(k['valid_from']) <= ts(x['utc']) < ts(k['valid_until'])]
def run(w, n=3, **kw):
    return [(x['event_id'], len(docs(x, w, **kw)), 'suppressed' if ticket(x) else 'review') for x in X if len(docs(x, w, **kw)) >= n]
if __name__ == '__main__':
    for w in (60, 120):
        sql = [(r['export_id'], int(r['distinct_docs']), r['disposition']) for r in csv.DictReader(open(f'results-{w}.csv'))]
        print('W', w, 'SQL == Python:', sql == run(w), len(sql))
        for x in X:
            d = docs(x, w); loose = docs(x, w, scope=('actor',))
            if len(d) >= 2 or len(loose) >= 3:
                print(' ', x['event_id'], x['utc'][11:19], x['actor'], x['device'], x['session'], len(d), 'actor-only', len(loose), ticket(x),
                      [(r['event_id'], r['object_id'], int(ts(x['utc']) - ts(r['utc'])), r['result'], r['action']) for r in E
                       if r['actor'] == x['actor'] and r['action'] != 'export' and 0 <= ts(x['utc']) - ts(r['utc']) <= 130])
    print('tuning (window, threshold): raw/review')
    for w in (30, 60, 90, 120, 300, 900):
        print(' ', w, {n: (len(run(w, n)), sum(r[2] == 'review' for r in run(w, n))) for n in (2, 3, 4, 5)})
    for name, kw in [('actor only', {'scope': ('actor',)}), ('no session', {'scope': ('actor', 'device')}), ('count previews', {'actions': ('read', 'preview')}), ('count denied', {'results': ('success', 'denied')})]:
        print(name, {w: len(run(w, **kw)) for w in (60, 120)})
