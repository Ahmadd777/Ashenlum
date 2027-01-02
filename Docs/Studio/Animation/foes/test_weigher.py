# كريم's program tests 1-3 (05_minds.md d) on the rules of preview_weigher.py. No pictures, nothing is written.   python3 test_weigher.py 1|2|3 [SEED]     NOT Unity     OLD RULES (b), replaced by weigher_mind.py
import sys, random; sys.dont_write_bytecode = True
import preview_weigher as P; P.NEED.update({1: 99, 2: 2, 3: 2}); N = 20
class Man(P.Man):
    def act(s, t):
        q, h = s.she, s.h; h.life = s.life if h.safe < .1 else h.life      # he never dies and his blows stay as they are
        if 'save' not in q.fplan: return super().act(t)
        kind = q.asked; keep = q.fplan; q.fplan = 'fool' if kind == 'cross' else kind; super().act(t); q.fplan = keep      # he does what he always does ...
        if q.clip.startswith('squat'): s.still = None
        elif q.mark and q.mark[2]: s.m = q.mark[0]; s.still = getattr(s, 'still', None) or t
        if getattr(s, 'still', None) and t >= s.still + .25 - 1e-6 and (q.mark or q.clip == 'land') and h.sc.sideof(h.x) == h.sc.sideof(s.m):      # ... and .25 s after the shadow lies still he runs out of it, and stays out until the blow is over
            c = P.Pans.C[h.sc.sideof(s.m)]; free = [d for d in (1, -1) if abs(s.m + d * 3.3 - c) < 6.4]; d = min(free, key=lambda d: abs(s.m + d * 3.3 - h.x)); x = s.m + d * 3.3; h.want = 0 if abs(h.x - x) < .3 else 1 if x > h.x else -1
P.Man = Man
def fight(r, falls, answers, life):
    P.LATE = r.uniform(.17, .28); Man.life = life; return P.Fight(False, dict(falls=falls, answers=answers), x=r.uniform(138.5, 142.5), hpmax=135., life=life)
def falls(f):                                           # every counted Fall: part, answer or '', what she says at the end of it, hit, shadow
    o = []; part = 1
    for t, w, x in f.log:
        if w.startswith('part '): part = int(w[5:])
        if w.startswith('ANSWER'): o.append(dict(t=t, part=part, ans=w[7:], end=None))
        elif w.startswith('counts'): o.append(dict(t=t, part=part, ans='', end=w))
        elif w in ('he fell for it', 'fooled') and o: o[-1].update(end=w, te=t)
        elif w.startswith('count2, tap 2') and o: o[-1]['two'] = True
    for a in o:
        if a['ans'] and a['end']:
            a['hit'] = any(k == 'land' and a['t'] < u <= a['te'] for u, k in f.hits); still = [q for q in f.fr if a['t'] < q['t'] < a['te'] and q['mark'] and q['mark'][2]]; a['shadow'] = still[0]['mark'][0]; a['him'] = still[0]['hero'][2]; a['last'] = still[-1]['hero'][2] - still[-1]['mark'][0]
    return o
if __name__ == '__main__':
    n = int(sys.argv[1]); r = random.Random(int(sys.argv[2]) if len(sys.argv) > 2 else 7); P.arts(); tot = []; bad = []
    for i in range(N):
        life = r.choice((100., 60.)); habit = 'cross' if n == 1 or n == 3 and i % 2 == 0 else 'left' if n == 2 or i % 4 == 1 else 'right'
        f = fight(r, [habit] * 99, [('save' if n == 3 else 'fool' if habit == 'cross' else habit)] * 99, life); L = falls(f); A = [a for a in L if a['ans'] and a['end']]; tot += A
        for k, a in enumerate(L):
            if a['ans'] and a['part'] == 1: bad.append((i, 'answer in part 1', a))
            if a['ans'] and (k == 0 or not L[k - 1].get('two')): bad.append((i, 'no two clangs before it', a))
            if a['ans'] and k and L[k - 1]['ans']: bad.append((i, 'two running', a))
            if a['ans'] and a['end'] and n == 2:
                c = P.Pans.C[P.Pans.sideof(None, a['shadow'])]; d = a['him'] - a['shadow']; free = c + 6.7 - a['shadow']
                if abs(d - 1.5) > .35 or free < 2.: bad.append((i, f'shadow {-d:.2f} from him, {free:.1f} free on the right', round(a['him'] - c, 1)))
            if a['ans'] and a['end'] and n == 3 and a['hit']: bad.append((i, 'NOT SAVED', habit, {k: round(v, 2) if isinstance(v, float) else v for k, v in a.items()}))
        print(f"{i:2} {habit:5} life {life:.0f} late {P.LATE:.2f}: {max(t for t, w, _ in f.log if w == 'dead'):5.1f} s, counted Falls {len(L)}, by what he did {''.join(('!' if a['ans'] else (a['end'].split()[1][0])) for a in L)}, answers {len(A)}, hit in them {sum(a['hit'] for a in A)}, all hits {len(f.hits)}")
    print(f'TEST {n}: {N} fights, {len(tot)} answers, hit in {sum(a["hit"] for a in tot)}; against the rules: {len(bad)}'); [print('  ', b) for b in bad]
