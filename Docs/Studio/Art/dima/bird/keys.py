# keys for the clip 'stir': she hears him strike the roots at her right.   python3 keys.py -> keys.png, .json, palette.json, keys_look.png
from look import *
MID = [(76, 49), (88, 44), (92, 32), (88, 19), (79, 9), (70, 5), (62, 7)]; EAST = [(76, 49), (86, 43), (88, 31), (84, 20), (78, 10), (76, .5), (79, -7)]      # the neck of the awake pictures (sleeper_flow.py)
EAST_IN = [(x, y - 1.2 * i / 6) for i, (x, y) in enumerate(EAST)]
KEYS = dict(key_eye=dict(b=.3, lid=2, crest=.5, glow=.35), key_half=dict(b=1., neck=MID, ang=12, lid=2, crest=.5, glow=.5, lit=True), key_listen=dict(b=.3, neck=EAST, d=-1, ang=2, lid=2, crest=.2, glow=.4, lit=True), key_listen_in=dict(b=3.2, neck=EAST_IN, d=-1, ang=5, lid=2, crest=.1, glow=1., lit=True))
def pal():
    P = lambda **k: {n.replace('_', ' '): dict(asleep=a, awake=b) for n, (a, b) in k.items()}
    return dict(about='colours by part, asleep and awake. Outline of the sleeping body lies inside its silhouette. awake: null = not there',
        feathers=P(gap=(K, '241a20'), dark=(D1, '40262a'), mid_dark=(D2, '6e3b30'), mid=(D3, 'a15f3c'), light=(D4, 'b97a46'), edge=(D5, 'cf9452')), feathers_lit_in_the_keys=P(dark=(D1, '6e3b30'), mid_dark=(D2, 'a15f3c'), mid=(D3, 'b97a46'), light=(D4, 'cf9452'), edge=(D5, 'cf9452')),
        outline=P(outline=(K, '241a20')), neck=P(dark=(D3, '4c3a3c'), mid_dark=(D4, '83695c'), mid=(D5, 'b59a7c'), light=(N1, 'dcc6a0'), edge=(ED, 'f8ecd0')), ruff=P(dark=(D3, 'b59a7c'), mid=(D4, 'b59a7c'), light=(D5, 'dcc6a0'), edge=(ED, 'f8ecd0')), head=P(shade=(D4, '83695c'), mid=(D5, 'b59a7c'), light=(N1, 'dcc6a0'), edge=(ED, 'f8ecd0')),
        beak=P(under=('7a4a2c', '5a3a22'), mid=('c98a3a', 'c98a3a'), light=('eeb852', 'eeb852'), mouth=(K, '2a1c1a')), crest=P(dark=('7a4a2c', 'b04426'), light=('a8602c', 'f39c40')), ember=P(outer=(R0, None), middle=(R1, None), core=(R2, None), warm_feather_beside_it=('7a4a2c', None)), eye=P(lid=(ED, None), lash=(K, '1a1418'), iris=(R2, 'ffb83c'), pupil=(K, '1a1418'), warm_corner=('f07a1c', None)), breath=P(light=(PUFF, None), shade=(PUFF2, None)), slab=dict(colours=GREY, about='the same in every picture'))
if __name__ == '__main__':
    A = {n: arr(draw(**k, floor=False)) for n, k in KEYS.items()}; o = np.concatenate(list(A.values()), 1); Image.fromarray(o).save(f'{H}/keys.png', optimize=True); json.dump(dict(cw=W, ch=HH, cols=4, pivot=J['pivot'], names=list(A)), open(f'{H}/keys.json', 'w')); json.dump(pal(), open(f'{H}/palette.json', 'w'), indent=1)
    for n, a in A.items(): print(n, 'colours', len(np.unique(a[a[..., 3] > 0], axis=0)), 'top row', np.nonzero(a[..., 3].any(1))[0][0], 'right', np.nonzero(a[:60, :, 3].any(0))[0][-1], 'parts', nd.label(a[..., 3] > 0, np.ones((3, 3)))[1])
    from PIL import ImageOps
    def real(a): v = place(BG.copy(), a); q = ImageOps.mirror(HERO); paste(v, q, 400 - q.width // 2, 306 - q.height); return v
    V = [real(a) for a in A.values()] + [real(old('awake_20')), real(old('wake_18'))]; o = Image.new('RGB', (1930, 1450), (16, 14, 14))
    for i, v in enumerate((V[0], V[2], V[3])): o.paste(v, (i * 645, 0))
    for i, v in enumerate(V): o.paste(v.crop((228, 192, 428, 312)).resize((640, 384), 0) if 0 else v.crop((228, 192, 428, 312)).resize((600, 360), 0), (i % 3 * 645, 365 + i // 3 * 365))
    o.crop((0, 0, 1930, 1095)).save(f'{H}/keys_look.png')
