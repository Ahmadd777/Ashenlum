// The finished picture, made dark so that it can still be read (Docs/study/art.md). Not strokes over everything: one
// calm curve. Walls and air are pressed down into a dim, smooth ash fog, what lives or matters stays above it, solid
// rock stays black, and only fire keeps a colour. Uses the same numbers from Warmth as the ink did.
Shader "Ashenlum/Ash" {
    Properties {
        _Low ("Light below this is black", Range(0, 0.3)) = 0.035
        _Air ("Brightest that a wide place may get", Range(0.1, 0.8)) = 0.36
        _Body ("Brightest that a small thing may get", Range(0.3, 1)) = 0.86
        _Curve ("How fast it falls into the dark", Range(0.5, 3)) = 1.25
        _Calm ("How much small marks on wide walls are smoothed away", Range(0, 1)) = 0.6
        _Fog ("Ash in the air round the hero", Range(0, 0.4)) = 0.13
        _Tint ("Colour left where no hearth burns", Range(0, 1)) = 0.16
        _Edge ("Black at the edge of the screen", Range(0, 1)) = 0.35
    }
    SubShader {
        Tags { "RenderPipeline" = "UniversalPipeline" }
        ZWrite Off ZTest Always Cull Off Blend Off
        Pass {
            Name "Ash"
            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment Frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "Packages/com.unity.render-pipelines.core/ShaderLibrary/Color.hlsl"
            #include "Packages/com.unity.render-pipelines.core/Runtime/Utilities/Blit.hlsl"

            float _Low, _Air, _Body, _Curve, _Calm, _Fog, _Tint, _Edge;
            float4 _InkView, _InkHero;
            float _InkLife, _InkGain;
            // Set by PixelWorld: a room in dots has every colour chosen already.
            float _PixelRoom;
            float4 _InkDoors[8], _InkDoorTints[8];

            float3 See(float2 uv) { return LinearToSRGB(saturate(SAMPLE_TEXTURE2D_X(_BlitTexture, sampler_LinearClamp, uv).rgb)); }
            float Grey(float3 c) { return lerp(dot(c, float3(0.3, 0.59, 0.11)), max(c.r, max(c.g, c.b)), 0.4); }

            half4 Frag(Varyings input) : SV_Target {
                float2 uv = input.texcoord;
                if (_PixelRoom > 0.5) return half4(SAMPLE_TEXTURE2D_X(_BlitTexture, sampler_PointClamp, uv).rgb, 1);
                float3 c = See(uv);
                float2 at = _InkView.xy + (uv - 0.5) * 2 * _InkView.zw, unit = 0.5 / max(1, _InkView.zw);

                // The place: how bright it is a few units round this dot. The dot itself is what stands in it.
                float3 placeC = 0; float close = 0, wide = 0;
                for (int i = 0; i < 20; i++) {
                    float a = i * 2.39996, far = 0.25 + 0.16 * i;
                    float3 q = See(uv + float2(cos(a), sin(a)) * far * unit);
                    placeC += q; wide += Grey(q); if (i < 6) close += Grey(q);
                }
                placeC /= 20; wide /= 20; close /= 6;
                float gain = _InkGain > 0 ? _InkGain : 1;
                float own = Grey(c);
                // Small light marks on a light wall melt into it; a light thing on dark, or a dark one on light, stays.
                float apart = abs(own - wide);
                float quiet = _Calm * (1 - smoothstep(0.10, 0.26, apart)) * smoothstep(0.08, 0.2, wide);
                // Only ever downwards: lifting the dark beside a light edge leaves specks round every body.
                float light = lerp(own, min(own, lerp(close, wide, 0.4)), quiet) * gain;

                float top = max(c.r, max(c.g, c.b)), low = min(c.r, min(c.g, c.b)), full = (top - low) / (top + 0.001);
                float gold = saturate((c.r - c.g) * 6 + 0.35) * step(c.b, c.g + 0.02) * step(c.g, c.r);
                float fire = gold * smoothstep(0.38, 0.72, full) * smoothstep(0.05, 0.2, top);

                float door = 0; float3 beyond = 0;
                for (int k = 0; k < 8; k++) {
                    if (_InkDoors[k].z < 0.5) continue;
                    float2 q = (at - _InkDoors[k].xy) / _InkDoors[k].zw;
                    float d = exp(-dot(q * q, q * q));
                    door += d; beyond += d * _InkDoorTints[k].rgb;
                }
                beyond /= max(0.001, door); door = saturate(door);

                // Two ceilings: a wide bright wall may be fog, a small bright thing may shine.
                float small = smoothstep(0.10, 0.34, own - wide);
                // A flame is small. A sky full of gold is a wall like any other.
                fire *= max(small, 1 - smoothstep(0.25, 0.5, wide));
                float ceiling = lerp(_Air, _Body, max(small, fire));
                ceiling = lerp(ceiling, max(ceiling, 0.5), door);
                float v = pow(saturate((light - _Low) / (1 - _Low)), _Curve);
                v = ceiling * (1 - exp(-v / max(0.05, ceiling) * 1.15));

                float2 to = at - _InkHero.xy;
                float there = step(0.001, _InkHero.w), reach = max(1, _InkHero.z);
                float near = exp(-dot(to, to) / (reach * reach * 1.6)) * there;
                // Ash hangs only in open air: solid rock is black in the middle of black.
                float open = smoothstep(0.03, 0.13, wide * gain);
                v += _Fog * near * open * (1 - smoothstep(0.02, 0.3, wide - own) * 0.9) * (1 - small);

                float3 ash = lerp(float3(0.86, 0.93, 1.06), float3(1.04, 1.0, 0.94), smoothstep(0.1, 0.7, v));
                float3 own3 = c / (own + 0.02);
                float3 hue = lerp(ash, own3, lerp(_Tint, 0.45, _InkLife));
                hue = lerp(hue, beyond * 1.25, door * 0.55 * (1 - small));
                float3 flame = float3(1.25, 0.72, 0.28);
                hue = lerp(hue, flame, near * near * _InkHero.w * 0.35 * open);
                float3 o = v * hue;
                o = lerp(o, c * 1.04, fire);
                float his = exp(-dot(to, to) / 2.2) * there;
                o = lerp(o, c, saturate(his * 1.6) * smoothstep(0.35, 0.6, full) * gold);
                // Near death his flames are taller than he is, and the rule for wide golden walls dulled their hearts to lemon.
                float torch = exp(-dot(to, to) / 14) * there * gold * smoothstep(0.70, 0.80, full) * smoothstep(0.6, 0.85, top);
                o = lerp(o, c, saturate(torch * 1.8));

                float2 e = (uv - 0.5) * 2;
                o *= 1 - _Edge * smoothstep(0.55, 1.35, dot(e, e) * 0.75);
                return half4(SRGBToLinear(saturate(o + float3(0.012, 0.012, 0.017))), 1);
            }
            ENDHLSL
        }
    }
}
