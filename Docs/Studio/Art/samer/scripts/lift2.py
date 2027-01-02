# THE LIFT TIED DOWN: he cuts the knot at his right hand and the weight pulls him up.   python3 lift2.py -> lift/*.png, lift.json, look2.png
import sys; sys.dont_write_bytecode = True
from lift import *
from PIL import ImageDraw
HW, HH, HX, RING = 76, 66, 38, 53; X, Y = 78.6, 14.5; LINE = Y - .05     # RING: dots from the floor to the ring. LINE: what he stands on
def yarn(s, x0, y0, y1, w=2): box(s, x0 - 1, y0, x0 + w + 1, y1, K); box(s, x0, y0, x0 + w, y1, B4); s.put((s.xx >= x0) & (s.xx < x0 + w) & (s.yy >= y0) & (s.yy < y1) & ((s.xx + s.yy) % 4 < 2), B5)
def hooks2(k):                                           # the way in is on the left: nothing stands there but one rope behind him. The lamp hangs from the ring, over his head
    s = P(HW, HH); x, y = s.xx, s.yy; t = HH - RING
    for e in (-1, 1): cord(s, (HX - .5 + e, t + 2), (HX - .5 + e * 21, HH - 1), True)
    yarn(s, HX - 1, 0, t - 3)
    arm = sp([(HX - 3, t), (HX - 12, t - 4), (HX - 20, t - 5), (HX - 23, t - 2)], 8); s.stroke(arm, 3.6, K); s.line(arm, IR2); s.line([(HX - 6, t + 4), (HX - 13, t - 2)], K, 2); s.line([(HX - 6, t + 4), (HX - 13, t - 2)], IR1)
    r = np.hypot(x - HX + .5, y - t); s.put(r < 5, K); s.put(r < 4, IR2); s.put((r < 4) & (x + y < HX + t - 2), IR3); s.put((r < 4) & (x + y > HX + t + 2), IR1); s.put(r < 1.8, K)
    e = HX - 22; box(s, e - 1, HH - 6, e + 4, HH, K); box(s, e, HH - 5, e + 3, HH, RED); box(s, e, HH - 5, e + 1, HH, REDL)
    p = HX + 19; box(s, p - 1, HH - 29, p + 5, HH, K); box(s, p, HH - 28, p + 4, HH, IR1); box(s, p, HH - 28, p + 1, HH, IR3); box(s, p + 3, HH - 28, p + 4, HH, IR); box(s, p - 2, HH - 30, p + 6, HH - 26, K); box(s, p - 1, HH - 29, p + 5, HH - 27, IR2); box(s, p - 1, HH - 29, p + 3, HH - 28, IR3); box(s, p, HH - 5, p + 4, HH - 1, RED); box(s, p, HH - 5, p + 1, HH - 1, REDL)
    lx, ly = HX - 23, t - 1; box(s, lx - 1, ly, lx + 1, ly + 2, K); box(s, lx - 3, ly + 2, lx + 3, ly + 3, K); box(s, lx - 5, ly + 3, lx + 5, ly + 5, K); box(s, lx - 3, ly + 3, lx + 3, ly + 4, IR2); box(s, lx - 5, ly + 5, lx + 5, ly + 15, K); box(s, lx - 4, ly + 5, lx + 4, ly + 14, LY); box(s, lx - 5, ly + 14, lx + 5, ly + 17, K); box(s, lx - 4, ly + 15, lx + 4, ly + 16, IR2)
    h = (6, 7, 5)[k]; dx = (0, 1, -1)[k]; box(s, lx - 3, ly + 13 - h, lx + 3, ly + 13, LYL); box(s, lx - 1, ly + 14 - h, lx + 1, ly + 14, WHI); s.a[ly + 13 - h, lx + dx] = WHI; box(s, lx - 4, ly + 5, lx + 4, ly + 6, LYD if k != 1 else LY); k == 2 and box(s, lx + 3, ly + 5, lx + 4, ly + 10, LYD); return s
def tied():                                              # dima's knot; the rope above it is gone, the one below it pulls
    a = np.asarray(load(KN + 'knot_tied.png').convert('RGBA')).copy(); a[:5, 8:15] = 0; a[27:, 8:15] = 0; s = P(23, 36); yarn(s, 11, 26, 36); b = np.asarray(s.image()); m = (b[..., 3] > 0) & (a[..., 3] == 0); a[m] = b[m]; a[26, 10:14] = b[26, 10:14]; return Image.fromarray(a)
def cut():                                               # the turns hang open on the post, the cut end stands off; below it nothing
    s = P(23, 36)
    for cy, rx, ry in ((7, 7, 4), (16, 8, 6)):          # two slack turns, the front half of each, and the post bare between them
        q = [(11.5 + rx * np.cos(a), cy + ry * np.sin(a)) for a in np.linspace(-.35, np.pi + .35, 14)]; s.stroke(q, 5.6, K); s.stroke(q, 3.8, CRE); s.stroke([(a, b - .6) for a, b in q], 2.2, WHI); m = s.S(q, 3.8); s.put(m & ((s.xx * 2 + s.yy) % 8 == 0), B4)
    for p, l in (([(5, 9), (2.5, 14), (3, 22)], 7), ([(17, 20), (19, 24), (18, 27)], 5)):
        q = sp(p, 7); s.stroke(q, 4.8, K); s.stroke(q, 3, CRE); s.stroke([(a - .5, b) for a, b in q], 1.4, WHI); ex, ey = p[-1]
        for d in (-1.5, 0, 1.5): s.line([(ex + d, ey), (ex + d * 1.7, ey + l - abs(d))], WHI if d < 1 else B4)
    m = s.M([(13, 22), (17, 22), (16, 31), (14, 29), (11, 34), (11, 27)]); s.put(nd.binary_dilation(m) & ~m & (s.a < 0), K); s.put(m, RED); s.put(m & (s.xx > 14), REDD); return s
LW, LC = 40, 20                                          # hold_*: width, and the dot column of the rope's middle
def hold(tight, H=104, N=98):                            # N: the row of the net's own rope
    s = P(LW, H); x, y = s.xx, s.yy; r = np.hypot(x - LC + .5, y - N + 6)
    def ring(): s.put((r < 6) & (r > 2), K); s.put((r < 5) & (r > 3), IR2); s.put((r < 5) & (r > 3) & (x + y < LC + N - 8), IR3); s.put((r < 5) & (r > 3) & (x + y > LC + N - 2), IR1)
    for e in (-4, 0, 4): yarn(s, LC - 1 + e, N - 3, N + 4, 2)          # lashed to the net
    ring(); box(s, LC - 6, N - 3, LC + 6, N, K); box(s, LC - 5, N - 2, LC + 5, N - 1, CRE)
    if tight:
        yarn(s, LC - 1, 0, N - 12); box(s, LC - 4, N - 20, LC + 4, N - 10, K)          # wound three times over the ring
        for j in range(3): box(s, LC - 3, N - 19 + j * 3, LC + 3, N - 17 + j * 3, CRE); box(s, LC - 3, N - 19 + j * 3, LC + 1, N - 18 + j * 3, WHI)
        for a in (N // 3, N // 3 * 2): s.a[a, LC + 1] = WHI; s.line([(LC + 1, a), (LC + 4, a - 3)], B5)          # strained: single yarns have sprung
    else:
        q = sp([(LC, N - 11), (LC - 4, N - 16), (LC - 9, N - 12), (LC - 7, N - 6), (LC - 1, N - 5), (LC + 7, N - 9), (LC + 12, N - 7), (LC + 14, N)], 8); s.stroke(q, 4, K); s.stroke(q, 2.2, B4); m = s.S(q, 2.2); s.put(m & ((x + y) % 4 < 2), B5); ex, ey = LC + 14, N
        for d in (-1, 1, 3): s.line([(ex, ey), (ex + d, ey + 5)], WHI)
        box(s, LC - 4, N - 13, LC + 4, N - 8, K); box(s, LC - 3, N - 12, LC + 3, N - 9, CRE); box(s, LC - 3, N - 12, LC + 2, N - 11, WHI)
    return s
def grey():                                              # the basket of the other side: the old one, bleached, two weavers broken
    a = np.asarray(load(f'{ART}/Town/basket_open.png')).copy(); l = a[..., :3].mean(-1); q = np.array([[int(c[i:i + 2], 16) for i in (0, 2, 4)] for c in ('1b0f16', '33222a', '5a4a42', '77655a', '97857a', 'b9aa98')]); i = np.searchsorted([35, 62, 92, 122, 158], l); m = a[..., 3] > 0; a[m, :3] = q[i[m]]
    for x0, y0, w in ((8, 9, 5), (25, 13, 4)): a[y0:y0 + 2, x0:x0 + w, :3] = q[0]; a[y0 + 2, x0 + 1:x0 + w - 1, :3] = q[1]
    return Image.fromarray(a)
def strip(v, eye, p):
    s = load(f'{ART}/Town/{p["strip"]}.png'); A, B = p['from'], p['to']; n = int((B[0] - A[0]) * 16)
    for i in range(n): u = i / n; x = A[0] + i / 16; y = A[1] + (B[1] - A[1]) * u - p['sag'] * 4 * u * (1 - u); v.alpha_composite(s.crop((i % s.width, 0, i % s.width + 1, s.height)), (round((x - eye[0]) * 16) + 320, round((eye[1] - y) * 16) + 180 - s.height + p['foot']))
PLACE = dict(basket=(X - 1.625, LINE - 1.625), hooks=(X - HX / 16, LINE), rope=(X - .125, LINE + HH / 16), knot=(X + 21 / 16 - .75, LINE + 31 / 16 - 36 / 16)); KX = X + 21 / 16; HT = LINE - 5 / 16      # HT: where the knot's picture ends and the hold begins
def frames(I):
    (f, b), eye = REAL['lift']; r = Image.open('/root/r5/Docs/Studio/Test/round5/' + f).convert('RGB').crop(b).resize((640, 360), Image.BOX); base = r.copy().convert('RGBA')
    V.CUR['lifts'][0]['low'] = V.CUR['lifts'][0]['high'] = 300; V.CUR['pieces'] = [p for p in V.CUR['pieces'] if p['file'] != 'tray']; pk = V.pick; V.pick = lambda n: Image.new('RGBA', (4, 4)) if n.startswith('knot') else pk(n); e = V.scene(eye)
    # what is under the old pieces; the net itself stays the real one. The line of the new lift and of its weight are drawn again below
    for q in ((262, 0, 312, 212), (286, 80, 346, 262)): base.paste(e.crop(q), q[:2])
    net = np.asarray(r)[262:, 245:392]; base.paste(Image.fromarray(net), (245, 262)); out = []
    nl = round((eye[1] - HT) * 16) + 180; deep = 268 - nl          # the net of this picture is at 268: the hold is drawn that long here
    HO = {k: hold(k, deep + 6, deep).image() for k in (True, False)}
    for name, hx, up, tight in (('run_2', 76.2, 0, True), ('strike_2', 78.75, 0, True), ('strike_4', 78.5, .0, False), ('idle_0', 78.45, 3, False)):
        v = base.copy(); P_ = {k: (a, b + up) for k, (a, b) in PLACE.items()}; put = lambda n, k: v.alpha_composite(I[n], (round((P_[k][0] - eye[0]) * 16) + 320, round((eye[1] - P_[k][1]) * 16) + 180 - I[n].height))
        put('lift_basket', 'basket'); v.alpha_composite(HO[tight], (round((KX - eye[0]) * 16) + 320 - LC, nl)); y = round((eye[1] - P_['rope'][1]) * 16) + 180 - 16
        while y > -16: v.alpha_composite(I['lift_rope'].crop((0, max(0, -y), 4, 16)), (round((P_['rope'][0] - eye[0]) * 16) + 320, max(0, y))); y -= 16
        put(f'lift_hooks_{len(out) % 3}', 'hooks'); put('lift_knot_tied' if tight else 'lift_knot_loose', 'knot'); strip(v, eye, dict(strip='strip_bridge', sag=.12, foot=5, **{'from': [75, 14.5], 'to': [77.3, 14.5]}))
        figure(v, 'Hero', name, eye, hx, LINE + up + .05); out.append(v.convert('RGB'))
    return out
if __name__ == '__main__':
    I = {f'lift_hooks_{k}': hooks2(k).image() for k in range(3)}; I.update(lift_knot_tied=tied(), lift_knot_loose=cut().image(), hold_tight=hold(True).image(), hold_slack=hold(False).image(), right_basket=grey()); [i.save(f'{OUT}/{n}.png', optimize=True) for n, i in I.items()]
    I.update(lift_basket=basket().image(), lift_rope=rope().image()); F = frames(I); o = Image.new('RGB', (1290, 2400), (205, 125, 58))
    for i, f in enumerate(F): o.paste(f, (i % 2 * 650, i // 2 * 370)); o.paste(f.crop((190, 60, 400, 280)).resize((630, 660), 0), (i % 2 * 650, 740 + i // 2 * 670))
    x = 10
    for n in ('lift_hooks_0', 'lift_knot_tied', 'lift_knot_loose', 'right_basket'): q = I[n].resize((I[n].width * 3, I[n].height * 3), 0); o.paste(q, (x, 2090), q); x += q.width + 20
    old = load(f'{ART}/Town/basket_open.png'); old = old.resize((old.width * 3, old.height * 3), 0); o.paste(old, (x, 2090), old); x += 140
    for n in ('hold_tight', 'hold_slack'): q = I[n].resize((I[n].width * 3, I[n].height * 3), 0).crop((0, 60, 120, 312)); o.paste(q, (x, 2090), q); x += 140
    o.save(f'{OUT}/look2.png', optimize=True); R = lambda p: [round(p[0], 4), round(p[1], 4)]
    json.dump(dict(note='Lower left corners in units while it waits at y 14.5. moves: goes up with the basket.', lift=dict(x=X, y=Y, line=round(LINE, 4)),
        lift_basket=dict(size=[52, 28], at=R(PLACE['basket']), order=2, moves=True), hold=dict(files=['hold_tight', 'hold_slack'], size=[LW, 104], at=R((KX - LC / 16, HT - 104 / 16)), order=2.5, moves=False, net_rope_at_y=round(HT - 98.5 / 16, 4)),
        lift_hooks=dict(files=['lift_hooks_0', 'lift_hooks_1', 'lift_hooks_2'], size=[HW, HH], at=R(PLACE['hooks']), order=3, moves=True, seconds=[.18, .12, .15], lamp_middle=R((X - 23 / 16, LINE + (RING - 8.5) / 16))),
        lift_rope=dict(size=[4, 16], at=R(PLACE['rope']), tile='upward', order=3, moves=True), lift_knot=dict(files=['lift_knot_tied', 'lift_knot_loose'], size=[23, 36], at=R(PLACE['knot']), top_middle=R((KX, LINE + 31 / 16)), strike_middle=R((KX, LINE + 14 / 16)), order=3.5, moves=True),
        right_basket=dict(size=[40, 22], instead_of='basket_open on the right side'), tray=dict(files=['tray', 'tray_b'], size=[52, 80], line_row=60, instead_of='tray')), open(f'{OUT}/lift.json', 'w'), indent=1)
