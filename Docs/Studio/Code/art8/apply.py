# نور's eighth delivery (Docs/Studio/Art/HANDOFF.md), the quick part. Same use as minds/apply.py: out <folder> | go. After minds/apply.py and minds/round3.py.
# Then: py -3 Tools/art/pixel/world.py Emberfall ground, refresh, FirstArea.Paint(), ArtEight.Build(), bake the map.
import os, sys, glob, json, shutil, uuid
from PIL import Image
A = 'Docs/Studio/Art/samer/'; S = 'Assets/Sprites/Pixel/World/Shop/'; todo = []; bad = 0
def put(src, dst, known=True):
    global bad
    if known and (not os.path.exists(dst) or Image.open(src).size != Image.open(dst).size): bad += 1; print('!!', src, '->', dst)
    todo.append((src, dst))
put(A + 'Town/throats/Emberfall_Town.png', 'Assets/Sprites/Pixel/Places/Throats/Emberfall_Town.png')
put(A + 'Emberfall/back_open_0.png', 'Assets/Sprites/Pixel/World/Emberfall/back_open_0.png')
put(A + 'menu/Temp-MenuBG.png', 'Assets/Sprites/Background/Temp-MenuBG.png')
for q in ('01_00', '01_01', '02_00', '02_01'): put(A + f'shop/g_{q}.png', S + f'g_{q}.png')
book = json.load(open(A + 'shop/shop_pieces.json', encoding='utf-8'))
for p in book['pieces']:
    for f in p['files']:
        if list(Image.open(A + f'shop/{f}.png').size) != p['size']: bad += 1; print('!! size', f)
        put(A + f'shop/{f}.png', S + f + '.png', False)
T = 'Tools/art/pixel/themes.py'; t = open(T, encoding='utf-8').read(); old = '(True, 147.9, 148.4, 141.5)'
if t.count(old) != 1: bad += 1; print('!! bird house', t.count(old))
t = t.replace(old, '(True, 147.9, 148.4, 137.5)')
rows = ',\n'.join('            (new[] { %s }, new[] { %s }, new Vector2(%sf, %sf))' % (', '.join(f'"{f}"' for f in p['files']), ', '.join(map(str, p.get('ms', [1000]))), *p['at']) for p in book['pieces'])
cs = '''using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

// Docs/Studio/Art/HANDOFF.md, eighth delivery: the shop's own fire, candles and counter, its prompt, and the menu picture at whole dots. Can be run again.
public static class ArtEight {
    private const string Shop = "Assets/Sprites/Pixel/World/Shop/";

    [MenuItem("Ashenlum/Art/Eighth delivery")]
    public static void Build() {
        // It was still cut to the size of the picture before it, and the piece was stretched over the whole screen.
        PixelThings.Whole("Assets/Sprites/Background/Temp-MenuBG.png", 100f, new Vector2(0.5f, 0.5f));

        var pieces = new (string[] files, int[] ms, Vector2 at)[] {
''' + rows + '''
        };
        foreach (var p in pieces) foreach (string f in p.files) PixelThings.Whole(Shop + f + ".png", PixelWorld.DotsPerUnit, Vector2.zero);

        var scene = EditorSceneManager.OpenScene("Assets/Scenes/Shop.unity");
        GameObject old = GameObject.Find("Shop pieces");
        if (old != null) Object.DestroyImmediate(old);
        Transform all = new GameObject("Shop pieces").transform;
        foreach (var p in pieces) {
            var go = new GameObject(p.files[0]);
            go.transform.SetParent(all, false);
            go.transform.position = p.at;
            var r = go.AddComponent<SpriteRenderer>();
            r.sharedMaterial = PixelWorld.Plain;
            r.sortingOrder = -5;
            var pictures = new Sprite[p.files.Length];
            for (int i = 0; i < pictures.Length; i++) pictures[i] = AssetDatabase.LoadAssetAtPath<Sprite>(Shop + p.files[i] + ".png");
            r.sprite = pictures[0];
            if (pictures.Length > 1) Burns(go.AddComponent<TimedClips>(), r, pictures, p.ms);
        }

        // It hung on the big lamp: now over the trader, a little above his goods.
        foreach (Shop s in Object.FindObjectsByType<Shop>(FindObjectsInactive.Include, FindObjectsSortMode.None)) {
            Transform prompt = s.GetComponentInChildren<InteractPrompt>(true).transform;
            foreach (SpriteRenderer plate in prompt.GetComponentsInChildren<SpriteRenderer>(true)) {
                if (plate.name != "Plate") continue;
                Vector3 off = new Vector3(203f, 31.4f + 3.4f, 0f) - plate.transform.position;
                prompt.position += new Vector3(off.x, off.y, 0f);
                break;
            }
            PrefabUtility.RecordPrefabInstancePropertyModifications(prompt);
            Debug.Log("[ART8] prompt at " + prompt.position);
        }
        EditorSceneManager.MarkSceneDirty(scene);
        EditorSceneManager.SaveScene(scene);
        Debug.Log("[ART8] done");
    }

    private static void Burns(TimedClips clips, SpriteRenderer target, Sprite[] pictures, int[] each) {
        var so = new SerializedObject(clips);
        so.FindProperty("target").objectReferenceValue = target;
        so.FindProperty("first").stringValue = "burns";
        SerializedProperty list = so.FindProperty("clips");
        list.arraySize = 1;
        SerializedProperty c = list.GetArrayElementAtIndex(0), f = c.FindPropertyRelative("frames"), ms = c.FindPropertyRelative("ms");
        c.FindPropertyRelative("name").stringValue = "burns";
        c.FindPropertyRelative("loop").boolValue = true;
        f.arraySize = ms.arraySize = pictures.Length;
        for (int i = 0; i < pictures.Length; i++) {
            f.GetArrayElementAtIndex(i).objectReferenceValue = pictures[i];
            ms.GetArrayElementAtIndex(i).intValue = each[i];
        }
        so.ApplyModifiedPropertiesWithoutUndo();
    }
}
'''
print(len(todo), 'files', bad, 'problems')
if bad: sys.exit(1)
if sys.argv[1] == 'out':
    os.makedirs(sys.argv[2], exist_ok=True); open(sys.argv[2] + '/ArtEight.cs', 'w', encoding='utf-8', newline='\n').write(cs); sys.exit(0)
for a, b in todo: shutil.copyfile(a, b)
open(T, 'w', encoding='utf-8', newline='\n').write(t)
C = 'Assets/Editor/ArtEight.cs'; open(C, 'w', encoding='utf-8', newline='\n').write(cs)
if not os.path.exists(C + '.meta'): open(C + '.meta', 'w', newline='\n').write('fileFormatVersion: 2\nguid: %s\n' % uuid.uuid4().hex)
print('in')
