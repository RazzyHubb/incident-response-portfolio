"""Fixture tests for detection.sql, plus mutants that the tests must reject. python3 tests.py"""
import sqlite3
from pathlib import Path
Q = Path(__file__).with_name('detection.sql').read_text()
D = '2026-12-26T'
def ev(i, t, obj, action='read', result='success', actor='a', dev='d', ses='s'):
    return (i, D + t + 'Z', actor, dev, ses, action, obj, result)
def tk(start='10:00:00', end='10:00:01', state='approved', actor='a', dev='d', ses='s', n='T'):
    return (n, actor, dev, ses, D + start + 'Z', D + end + 'Z', state)
X = ev('x', '10:00:00', 'B1', 'export')
R = [ev('r1', '09:59:00', 'F1'), ev('r2', '09:59:30', 'F2'), ev('r3', '09:59:59', 'F3')]   # r1 is exactly -60 s
def run(q, events, changes=(), w=60):
    db = sqlite3.connect(':memory:')
    db.execute('CREATE TABLE events(event_id,utc,actor,device,session,action,object_id,result)')
    db.execute('CREATE TABLE catalog(object_id,sensitivity)')
    db.execute('CREATE TABLE changes(ticket,actor,device,session,valid_from,valid_until,state)')
    db.executemany('INSERT INTO events VALUES(?,?,?,?,?,?,?,?)', events)
    db.executemany('INSERT INTO catalog VALUES(?,?)', [('F1','restricted'),('F2','restricted'),('F3','restricted'),('f3','restricted'),('I1','internal')])
    db.executemany('INSERT INTO changes VALUES(?,?,?,?,?,?,?)', changes)
    return [(r[0], r[5], r[6]) for r in db.execute(q, {'window_seconds': w})]
HIT, OK = [('x', 3, 'review')], [('x', 3, 'suppressed')]
def third(**kw): return R[:2] + [ev(**{**dict(i='r3', t='09:59:59', obj='F3'), **kw})] + [X]
CASES = [
 ('T01 lower bound inclusive', R + [X], [], 60, HIT),
 ('T02 61 s old excluded', [ev('r1','09:58:59','F1')] + R[1:] + [X], [], 60, []),
 ('T03 same read counts at 120 s', [ev('r1','09:58:59','F1')] + R[1:] + [X], [], 120, HIT),
 ('T04 read at export instant excluded', third(t='10:00:00'), [], 60, []),
 ('T05 repeat of one document counts once', third(obj='F2'), [], 60, []),
 ('T06 internal document ignored', third(obj='I1'), [], 60, []),
 ('T07 unclassified document ignored', third(obj='Z9'), [], 60, []),
 ('T08 denied read ignored', third(result='denied'), [], 60, []),
 ('T09 preview ignored', third(action='preview'), [], 60, []),
 ('T10 other actor', third(actor='b'), [], 60, []),
 ('T11 other device', third(dev='e'), [], 60, []),
 ('T12 other session', third(ses='t'), [], 60, []),
 ('T13 actor case matters', third(actor='A'), [], 60, []),
 ('T14 denied export ignored', R + [ev('x','10:00:00','B1','export','denied')], [], 60, []),
 ('T15 identical duplicate rows', R + R + [X, X], [], 60, HIT),
 ('T16 rows out of order', [X] + R[::-1], [], 60, HIT),
 ('T17 reads reused by two exports', R + [X, ev('y','10:00:00','B2','export')], [], 60, HIT + [('y', 3, 'review')]),
 ('T18 ticket start inclusive', R + [X], [tk()], 60, OK),
 ('T19 ticket end exclusive', R + [X], [tk('09:00:00','10:00:00')], 60, HIT),
 ('T20 revoked ticket', R + [X], [tk(state='revoked')], 60, HIT),
 ('T21 ticket wrong actor', R + [X], [tk(actor='b')], 60, HIT),
 ('T22 ticket wrong device', R + [X], [tk(dev='e')], 60, HIT),
 ('T23 ticket wrong session', R + [X], [tk(ses='t')], 60, HIT),
 ('T24 two tickets give one row', R + [X], [tk(), tk(n='U')], 60, OK),
]
def failures(q): return [c[0] for c in CASES if run(q, c[1], c[2], c[3]) != c[4]]
MUTANTS = {
 'upper bound inclusive': ('r.s < x.s', 'r.s <= x.s'), 'lower bound exclusive': ('r.s >= x.s', 'r.s > x.s'),
 'count rows not documents': ('COUNT(DISTINCT r.object_id)', 'COUNT(r.object_id)'), 'no session match': (' AND r.session = x.session', ''),
 'no device match': (' AND r.device = x.device', ''), 'ticket end inclusive': ('m.xs < CAST', 'm.xs <= CAST'),
 'ignore ticket state': ("k.state = 'approved' AND", ''), 'ignore ticket session': (' AND k.session = m.session', ''),
}
if __name__ == '__main__':
    bad = failures(Q)
    for c in CASES: print('FAIL' if c[0] in bad else 'PASS', c[0])
    print(f'{len(CASES) - len(bad)}/{len(CASES)} passed')
    for name, (a, b) in MUTANTS.items():
        assert a in Q, name
        print('mutant', name, '-> caught by', [f.split()[0] for f in failures(Q.replace(a, b))] or 'NOTHING')
