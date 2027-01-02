# The eye, the mark of who struck him, and the key prompts that stood behind a card. Read by apply.py.
files['Assets/Scripts/Enemy/Town/PanEye.cs'] = open(H + 'PanEye.cs.txt', encoding='utf-8').read()
edit(W,
('    private const float Leave = 0.42f,', '    [Tooltip("The eye in her shadow. Empty: the plain one PanEye makes itself")] [SerializeField] private PanEye.Clip[] eyeClips;\n\n    private const float Leave = 0.42f,'),
('PanEye.Make(scales, eyes, eyeClips)', 'PanEye.Make(eyeClips)'),
('if (answered) eye.Shut(fooled);', 'if (answered) eye.Shut(fooled, scales.Holder(side));'),
('        int life = Life;\n', '        if (answered) eye.Ride(scales.Holder(side));\n        int life = Life;\n'),
('        landing.gameObject.SetActive(false);\n        scoop', '        if (eye != null) eye.Hide();\n        landing.gameObject.SetActive(false);\n        scoop'),
('        base.OnDestroy();\n', '        base.OnDestroy();\n        if (eye != null) Destroy(eye.gameObject);\n'))
edit('BlowMark.cs',
('glows orange for a moment and stands', 'is only ink and bone for a moment and stands'),
('    // Not whole, or the drawing is lost and only a blot is left.\n    private const float Strong = 0.8f;\n', '    private const float Strong = 1f;\n'))
S = 'Assets/Shaders/Foe.shader'
edit(S,
('half Edge(float2 uv, half here) {\n                float step = _EdgeWidth *', 'half Edge(float2 uv, half here, half width) {\n                float step = width *'),
('                half edge = Edge(input.uv, SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, input.uv).a);\n', '                half here = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, input.uv).a, edge = Edge(input.uv, here, _EdgeWidth);\n'),
('                c.rgb = lerp(lerp(c.rgb, half3(1, 0.195, 0.045), _BlowAmount), 1, _FlashAmount);\n                return c;\n            }\n            ENDHLSL\n        }\n\n        // The Scene view',
'''                // Its blow landed: only ink and bone, seen before any sky. Its edge (3 pixels are one dot) and its own bright dots stay, so the drawing does too.
                half keep = max(step(0.5, Edge(input.uv, here, 3)), step(0.3, dot(own.rgb, half3(0.3, 0.59, 0.11))));
                half3 mark = lerp(half3(0.0044, 0.0033, 0.006), half3(0.807, 0.716, 0.527), keep);
                c.rgb = lerp(lerp(c.rgb, mark, _BlowAmount), 1, _FlashAmount);
                return c;
            }
            ENDHLSL
        }

        // The Scene view'''))
edit('Lessons.cs', ('            shown = Mathf.MoveTowards(shown, 0f, Time.deltaTime * fade * 2f);', '            // A card stops the time, and the prompt would stand behind it until it closes.\n            shown = Mathf.MoveTowards(shown, 0f, Time.unscaledDeltaTime * fade * 2f);'))

edit('SoundBank.cs', ('IronLand, FireTongue,\n', 'IronLand, FireTongue, WeigherEye,\n'))
edit('SoundManager.cs',
('"WeigherHopTell", "WeigherCount" }', '"WeigherHopTell", "WeigherCount", "WeigherEye" }'),
('SoundId.WeigherCount or SoundId.WeigherCountTwo ? 0.3f', 'SoundId.WeigherCount or SoundId.WeigherCountTwo or SoundId.WeigherEye ? 0.6f'))
edit('AudioBuilder.cs', ('"WeigherCount", "WeigherOutwitted"', '"WeigherCount", "WeigherEye", "WeigherOutwitted"'), ('{ "WeigherCountTwo", 1f },', '{ "WeigherCountTwo", 1f }, { "WeigherEye", 1f },'))
edit('WeigherBuilder.cs',
('        string[][] belt = ', """        // The eye in her shadow: a sheet of its own, with its times beside it.
        Dictionary<string, Sprite> lids = Cut("WeigherEye");
        string[] rows = File.ReadAllLines(Notes + "WeigherEye.txt").Where(l => l != "").ToArray();
        SerializedProperty eyes = so.FindProperty("eyeClips");
        eyes.arraySize = rows.Length;
        for (int i = 0; i < rows.Length; i++) {
            string[] p = rows[i].Split(' ');
            SerializedProperty c = eyes.GetArrayElementAtIndex(i);
            c.FindPropertyRelative("name").stringValue = p[0];
            c.FindPropertyRelative("loop").boolValue = false;
            Fill(c.FindPropertyRelative("frames"), Row(lids, p[0]));
            Fill(c.FindPropertyRelative("times"), p.Skip(1).Select(float.Parse).ToArray(), 0.001f);
        }
        string[][] belt = """))

def bring():
    import json, shutil, glob as g
    a = 'Docs/Studio/Animation/foes/Weigher/WeigherEye'; notes = 'Tools/art/pixel/sheets/foes/'
    shutil.copy(a + '.png', 'Assets/Sprites/Pixel/Foes/'); shutil.copy(a + '.json', notes)
    clips = json.load(open(a + '.json'))['clips']
    open(notes + 'WeigherEye.txt', 'w', newline='\n').write('\n'.join(n + ' ' + ' '.join(map(str, c['time'])) for n, c in clips.items()) + '\n')
    for w in g.glob('Docs/Studio/Sound/Effects/WeigherEye_*.wav'): shutil.copy(w, 'Assets/Sound/Effects/')
# Her leaving would cover the lid that opens.
edit(W, ('        SoundManager.Play(SoundId.WeigherLeave);\n', '        if (answered) SoundManager.PlayFrom(SoundId.WeigherLeave, transform.position, 0.6f);\n        else SoundManager.Play(SoundId.WeigherLeave);\n'))
