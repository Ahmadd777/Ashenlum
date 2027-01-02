"""Asks the animator's own fight (Animation/foes/preview_weigher.py, only read) what the events file does not say: where the hero runs, which tier he is in, and what happens in the old fight of seconds 0-6. python3 weigher_see.py -> /tmp/weigher_see.json"""
import sys, os, json; sys.dont_write_bytecode = True; D = os.path.dirname(os.path.abspath(__file__)) + '/../Animation/'; sys.path[:0] = [os.path.abspath(D + 'foes'), os.path.abspath(D)]
os.environ.setdefault('OMP_NUM_THREADS', '1')
import preview_weigher as W
a, b = W.both(); S = W.seconds(a, b); fr = []
for f, i, _ in S: q = f.fr[i]; fr.append((round(float(q["hero"][2]), 3), round(float(q["hero"][3]), 3), q['T'], round(float(q["life"]), 1), bool(q["fl"] is not None and abs(q["hero"][3] - q["fl"]) < .05), q['clip'], round(float(q["she"][1]), 2), int(q["part"]), round(float(q["pans"][0]), 2)))
json.dump(dict(frames=fr, old=[(round(float(t), 3), w, float(x)) for t, w, x in a.log if t < 6]), open('/tmp/weigher_see.json', 'w')); print(len(fr), a.log[:40])
