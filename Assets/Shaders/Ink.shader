// The whole picture as ink: black paper, and light scratched out of it stroke by stroke. Only fire has a colour, and a
// region gets its own back when its hearth is lit. The strokes lie on the world, not on the screen, so nothing crawls
// when the camera moves. The pictures of the story are made the same way (Tools/art/dark).
Shader "Ashenlum/Ink" {
    Properties {
        _Hatch ("Strokes", 2D) = "gray" {}
        _Tile ("World units per picture of strokes", Float) = 62
        _Black ("Light below this is black", Range(0, 0.5)) = 0.17
        _White ("Light above this is white", Range(0.3, 1.5)) = 0.95
        _Curve ("How fast it falls into the dark", Range(0.5, 3)) = 1.35
        _Wash ("Grey under the strokes", Range(0, 1)) = 0.34
        _Edge ("Softness of a stroke", Range(0.01, 0.4)) = 0.12
        _Far ("Light left far from the hero", Range(0, 1)) = 0.74
        _Wide ("How much a wide bright place is held down", Range(0, 1)) = 0.72
    }
    SubShader {
        Tags { "RenderPipeline" = "UniversalPipeline" }
        ZWrite Off ZTest Always Cull Off Blend Off
        Pass {
            Name "Ink"
            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment Frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "Packages/com.unity.render-pipelines.core/ShaderLibrary/Color.hlsl"
            #include "Packages/com.unity.render-pipelines.core/Runtime/Utilities/Blit.hlsl"

            TEXTURE2D(_Hatch); SAMPLER(sampler_Hatch);
            float _Tile, _Black, _White, _Curve, _Wash, _Edge, _Far, _Wide;
            // The camera, x, y and half its width and height. unity_OrthoParams is not to be trusted in this pass: the
            // strokes slid over the walls and the hero's circle lay beside him.
            float4 _InkView;
            // Set by Warmth. x, y: where the hero stands. z: how far his fire reaches. w: how hot it burns, 0 without a hero.
            float4 _InkHero;
            // 0: the world is cold and only fire has a colour. 1: a hearth burns here.
            float _InkLife;
            // More light for a room that was painted nearly black. 0 counts as 1.
            float _InkGain;
            // The ways out. x, y: where, z, w: how wide and how high the light of the next region stands in them.
            float4 _InkDoors[8], _InkDoorTints[8];

            // How bright the place is, not the dot: a lamp is small and may shine, a white wall may not.
            float Around(float2 uv, float2 unit) {
                float sum = 0;
                for (int i = 0; i < 12; i++) {
                    float a = i * 2.39996, far = 1.6 + 0.7 * i;
                    float3 q = LinearToSRGB(saturate(SAMPLE_TEXTURE2D_X(_BlitTexture, sampler_LinearClamp, uv + float2(cos(a), sin(a)) * far * unit).rgb));
                    sum += max(q.r, max(q.g, q.b));
                }
                return sum / 12;
            }

            half4 Frag(Varyings input) : SV_Target {
                float2 uv = input.texcoord;
                float3 c = LinearToSRGB(saturate(SAMPLE_TEXTURE2D_X(_BlitTexture, sampler_LinearClamp, uv).rgb));
                float2 at = _InkView.xy + (uv - 0.5) * 2 * _InkView.zw;
                float2 pen = SAMPLE_TEXTURE2D(_Hatch, sampler_Hatch, at / _Tile).rg;

                float top = max(c.r, max(c.g, c.b)), low = min(c.r, min(c.g, c.b));
                float full = (top - low) / (top + 0.001);
                // Orange and gold, and only when they really are: brown stone is stone.
                float gold = saturate((c.r - c.g) * 6 + 0.35) * step(c.b, c.g + 0.02) * step(c.g, c.r);
                float fire = gold * smoothstep(0.38, 0.72, full) * smoothstep(0.05, 0.2, top);

                float2 to = at - _InkHero.xy;
                float near = exp(-dot(to, to) / max(1, _InkHero.z * _InkHero.z)), around = exp(-dot(to, to) / max(1, _InkHero.z * _InkHero.z * 5));
                float there = step(0.001, _InkHero.w);

                float door = 0; float3 beyond = 0;
                for (int i = 0; i < 8; i++) {
                    if (_InkDoors[i].z < 0.5) continue;
                    float2 q = (at - _InkDoors[i].xy) / _InkDoors[i].zw;
                    float d = exp(-dot(q * q, q * q));
                    door += d; beyond += d * _InkDoorTints[i].rgb;
                }
                beyond /= max(0.001, door);
                door = saturate(door);

                float light = lerp(dot(c, float3(0.3, 0.59, 0.11)), top, 0.5);
                light *= _InkGain > 0 ? _InkGain : 1;
                float wide = Around(uv, 0.5 / max(1, _InkView.zw));
                light *= 1 - _Wide * smoothstep(0.22, 0.72, wide) * (1 - 0.35 * near * there) * (1 - 0.6 * door);
                float own = smoothstep(0.55, 0.8, light); // a lamp needs nobody to be seen
                light *= lerp(1, max(own, max(fire, lerp(lerp(_Far, 1, door), 1, around))), there);
                light *= 1 + 0.45 * near * there;

                float v = pow(saturate((light - _Black) / (_White - _Black)), _Curve);
                v = saturate((1 - exp(-v * 2)) * 1.12);

                float ink = saturate((v * 1.1 - pen.x) / _Edge * 0.5 + 0.5) * saturate(v * 14);
                ink = max(ink, saturate((v * 1.35 - 0.55 - pen.y) / _Edge * 0.5 + 0.5));

                float3 stone = lerp(float3(0.66, 0.72, 0.80), float3(0.95, 0.92, 0.85), v);
                float3 own3 = lerp(stone, c / (top + 0.001), 0.75);
                float3 flame = float3(1, 0.40 + 0.46 * v, 0.08 + 0.52 * v * v);
                float3 hue = lerp(stone, own3, _InkLife);
                hue = lerp(hue, beyond * lerp(0.8, 1.05, v), door * 0.6);
                hue = lerp(hue, flame, max(fire, near * near * _InkHero.w * (1 - 0.6 * v)));

                float3 paper = float3(0.018, 0.018, 0.026);
                float3 o = paper + hue * (ink * (0.3 + 0.7 * v) + _Wash * pow(v, 1.35)) * (1 - paper);
                // He carries his own light in the drawing. The pen that scratches the walls would only tear him up.
                float his = exp(-dot(to, to) / 2.2) * there;
                o = lerp(o, paper + c * 1.05, saturate(his * 1.6) * smoothstep(0.35, 0.6, full) * gold);
                return half4(SRGBToLinear(saturate(o)), 1);
            }
            ENDHLSL
        }
    }
}
