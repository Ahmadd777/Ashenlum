# menu, pause and the Old Bird on the real screens, before and after.   python3 look.py
from letters import *
sys.path.insert(0, f'{H}/../keys'); from keys import text as small
R3 = '/root/real3/Docs/Studio/Test/real_screens_3/'; shot = lambda n: Image.open(R3 + n).convert('RGB').resize((640, 360), 0)
def put(v, a, x, y): q = Image.fromarray(a); v.paste(q, (int(x), int(y)), q)
def button(v, word, cx, y, w, state='normal'):
    d = state == 'pressed'; put(v, grow(plate(state), w, PL, 12, 0, 12, 0), cx - w // 2, y); text(v, word, cx, y + 6 + d, dict(normal='bone', chosen='ember', pressed='ember', disabled='dim')[state], 1, True)
    if state in ('chosen', 'pressed'): put(v, pic(SKULL[0]), cx - measure(word.upper()) // 2 - 21, y + 4 + d)
def menu():
    v = np.array(shot('n_menu.png'))
    for y in range(58, 90): l, r = v[y, 214].copy(), v[y, 424].copy(); v[y, 215:320] = l; v[y, 320:424] = r
    for i in range(5):
        y = 151 + round(i * 33.3)
        for a, b in ((-3, -5), (-2, -5), (-1, -5), (0, -5), (22, 27), (23, 27), (24, 27), (25, 27)): v[y + a, 240:400] = v[y + b, 240:400]
    v = Image.fromarray(v); t = title()[0]; put(v, t, 320 - t.shape[1] // 2, 52)
    for i, w in enumerate(('Continue', 'New Game', 'Saves', 'Options', 'Quit')): button(v, w, 320, 151 + round(i * 33.3), 164, 'chosen' if i == 0 else 'normal')
    return v
def panel(v, x, y, w, h): put(v, grow(frame(), w, h, 24, 24, 24, 24), x, y)
def pause():
    v = shot('s_pause.png'); panel(v, 200, 84, 240, 192); text(v, 'Paused', 320, 104, k=2, centre=True); put(v, rule(), 260, 132)
    for i, w in enumerate(('Resume', 'Options', 'Exit')): button(v, w, 320, 150 + i * 34, 164, 'chosen' if i == 1 else 'normal')
    return v
def talk():
    b = Image.open('/root/bird/Docs/Studio/Test/round3/before_after.jpg').convert('RGB').crop((0, 550, 960, 1090)).resize((640, 360), 0); v = b.copy(); panel(v, 148, 10, 344, 98); text(v, 'Old Bird', 168, 24)
    for i, l in enumerate(('Bring it back,',)): a = small(l); o = np.zeros(a.shape + (4,), 'u1'); o[a] = P['w']; put(v, o, 168, 48 + i * 13)
    return b, v
if __name__ == '__main__':
    b, c = talk(); S = [(shot('n_menu.png'), menu()), (shot('s_pause.png'), pause()), (b, c)]; o = Image.new('RGB', (1290, 1090), P['k'][:3])
    for i, (p, q) in enumerate(S): o.paste(p, (0, i * 365)); o.paste(q, (650, i * 365))
    o.save(f'{H}/real3_before_after.png'); S[0][1].crop((180, 40, 500, 290)).resize((1280, 1000), 0).save('/tmp/a1.png'); S[1][1].crop((190, 76, 450, 286)).resize((1040, 840), 0).save('/tmp/a2.png')
    v = Image.new('RGB', (420, 232), (34, 48, 54)); ImageDraw.Draw(v).rectangle((250, 0, 420, 112), fill=(206, 120, 50))
    for i, s in enumerate(('ABCDEFGHIJKLMNOPQ', 'RSTUVWXYZ 012345', "6789 . , : ' - ! ? ( )", '12% + 3/4')): text(v, s, 8, 8 + i * 18)
    text(v, 'The Hanging Town', 8, 84, k=2); text(v, 'Continue', 262, 8); text(v, 'Continue', 262, 26, 'ember'); text(v, 'Continue', 262, 44, 'dim')
    for i, s in enumerate(('normal', 'chosen', 'pressed', 'disabled')): button(v, s, 90 + i % 2 * 170, 124 + i // 2 * 30, 156, s)
    panel(v, 8, 186, 404, 40); v.resize((1260, 696), 0).save(f'{H}/letters_look.png')
