# Kiwi and Weaver in يزن's colours, and one prompt at a time (نور, after real_screens_4). out <folder> | go, once.
# Then: cd Tools/art/pixel, py -3 flesh.py; refresh; PixelFoes.Build(), RoundThree.Build() (the beak's box), TwoBirds.Weaver().
# The kiwi's RUN (run, skid, peck ...) is design step 3: with it come other numbers and longer floors. Until then it strikes as today, with the new pictures of that blow.
import os, sys, json, shutil, uuid
N = 'Docs/Studio/Animation/foes/'; S = 'Tools/art/pixel/sheets/foes/'; F = 'Assets/Sprites/Pixel/Foes/'; files = []
def text(p): raw = open(p, 'rb').read(); return raw.decode('utf-8-sig').replace('\r\n', '\n'), raw[:3] == b'\xef\xbb\xbf', b'\r\n' in raw
def keep(p, t, bom=False, crlf=False): files.append((p, (b'\xef\xbb\xbf' if bom else b'') + (t.replace('\n', '\r\n') if crlf else t).encode('utf-8')))
def edit(p, *subs):
    t, bom, crlf = text(p)
    for a, b in subs: assert t.count(a) == 1, (p, t.count(a), a); t = t.replace(a, b)
    keep(p, t, bom, crlf)
for n in ('Kiwi', 'Weaver'):
    old, new = json.load(open(S + n + '.json')), json.load(open(N + f'{n}/{n}.json')); assert set(old['names']) <= set(new['names']) and set(old) <= set(new), n
    for k in ('k', 'reach', 'below', 'above'): assert old.get(k) == new.get(k), (n, k)
clips = json.load(open(S + 'Clips.json')); fresh = {c['clip']: c for c in json.load(open(N + 'Clips_kiwi.json'))['items']}; done = 0
for i, c in enumerate(clips['items']):
    if c['sheet'] != 'Kiwi' or c['clip'] == 'Kiwi/Attack/attack': continue
    f = dict(fresh[c['clip']]); done += 1
    # Its warning is .85 in the prefab, his pictures run .75: stretched, so that the last one does not stand.
    if c['clip'].endswith('Prepare'): f['at'] = [round(a * 85 / 75) for a in f['at']]; f['end'] = 86
    clips['items'][i] = f
assert done == 3, done; keep(S + 'Clips.json', json.dumps(clips))
rows = []
for name, c in json.load(open(N + 'Clips_weaver.json'))['clips'].items():
    rows.append('        ("%s", %sf, %s, "%s"),' % (name, c['frameTime'], str(c['loop']).lower(), ' '.join(c['frames'])))
cs = '''using System.Collections.Generic;
using UnityEditor;
using UnityEngine;

// The Weaver's clips as they were filmed (Docs/Studio/Animation/foes/Clips_weaver.json), laid into her prefab. Everything else about her stays. Can be run again.
public static class TwoBirds {
    private const string Png = "Assets/Sprites/Pixel/Foes/Weaver.png", Prefab = "Assets/prefabs/Enemies/Town/Weaver.prefab";

    private static readonly (string name, float time, bool loop, string frames)[] Runs = {
''' + '\n'.join(rows) + '''
    };

    [MenuItem("Ashenlum/Pixel world/Weaver: her new pictures")]
    public static void Weaver() {
        ArtSheetImporter.Import(Png, "Tools/art/pixel/sheets/foes/Weaver.json", PixelWorld.DotsPerUnit);
        var importer = (TextureImporter)AssetImporter.GetAtPath(Png);
        PixelThings.Sharp(importer);
        importer.SaveAndReimport();
        Dictionary<string, Sprite> art = ArtSheetImporter.Load(Png);
        GameObject root = PrefabUtility.LoadPrefabContents(Prefab);
        var so = new SerializedObject(root.GetComponentInChildren<SpriteClips>(true));
        SerializedProperty list = so.FindProperty("clips");
        list.arraySize = Runs.Length;
        for (int i = 0; i < Runs.Length; i++) {
            SerializedProperty c = list.GetArrayElementAtIndex(i), frames = c.FindPropertyRelative("frames");
            string[] names = Runs[i].frames.Split(' ');
            c.FindPropertyRelative("name").stringValue = Runs[i].name;
            c.FindPropertyRelative("frameTime").floatValue = Runs[i].time;
            c.FindPropertyRelative("loop").boolValue = Runs[i].loop;
            frames.arraySize = names.Length;
            for (int n = 0; n < names.Length; n++) frames.GetArrayElementAtIndex(n).objectReferenceValue = art[names[n]];
        }
        so.ApplyModifiedPropertiesWithoutUndo();
        root.GetComponentInChildren<SpriteRenderer>(true).sprite = art["hang_0"];
        PrefabUtility.SaveAsPrefabAsset(root, Prefab);
        PrefabUtility.UnloadPrefabContents(root);
        Debug.Log("[BIRDS] the weaver");
    }
}
'''
keep('Assets/Editor/TwoBirds.cs', cs); keep('Assets/Editor/TwoBirds.cs.meta', 'fileFormatVersion: 2\nguid: %s\n' % uuid.uuid4().hex)
edit('Assets/Editor/TownAssets.cs', ('        Debug.Log("[TOWN] the weaver is ready");', '        TwoBirds.Weaver();\n        Debug.Log("[TOWN] the weaver is ready");'))
edit('Assets/Scripts/World/Interactable.cs',
 ('    private bool inRange;\n', '    private bool inRange;\n    private static int asked = -9;\n\n    // Somewhere a key is being offered. Whatever else wants to teach him one waits.\n    public static bool Asks => Time.frameCount <= asked + 1;\n\n'),
 ('        if (available && LifePrice > 0)', '        if (available) asked = Time.frameCount;\n        if (available && LifePrice > 0)'))
edit('Assets/Scripts/UI/Lessons.cs', ('if (!Learned(healId) && healSaid < HealStays &&', 'if (!Learned(healId) && !Interactable.Asks && healSaid < HealStays &&'))
if sys.argv[1] == 'out':
    for p, b in files:
        if p.endswith('.cs'): os.makedirs(sys.argv[2], exist_ok=True); open(os.path.join(sys.argv[2], os.path.basename(p)), 'wb').write(b)
else:
    assert not os.path.exists('Assets/Editor/TwoBirds.cs'), 'already in'
    for p, b in files: open(p, 'wb').write(b)
    for n in ('Kiwi', 'Weaver'): shutil.copyfile(N + f'{n}/{n}.png', F + n + '.png'); shutil.copyfile(N + f'{n}/{n}.json', S + n + '.json')
print(len(files), 'files')
