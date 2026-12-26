// Try-out: everything in the painted cave. There is no light but the fire on his head, in flat rings whose rim flickers.
// Stone never goes quite black, so he always sees where the ground ends. Paint is only there while the fire is on it.
Shader "Ashenlum/CaveFire" {
    Properties {
        [NoScaleOffset] _MainTex ("Picture", 2D) = "white" {}
        [Toggle] _Paint ("Painted on the wall", Float) = 0
        [Toggle] _Secret ("Only seen when he is nearly out", Float) = 0
    }
    SubShader {
        Tags { "Queue" = "Transparent" "RenderType" = "Transparent" "RenderPipeline" = "UniversalPipeline" }
        Blend SrcAlpha OneMinusSrcAlpha ZWrite Off ZTest Always Cull Off
        Pass {
            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment Frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            TEXTURE2D(_MainTex); SAMPLER(sampler_MainTex);
            float _Paint, _Secret;
            float4 _CaveFire;    // where it is, how far it reaches, how near he is to going out
            float4 _CaveSun;     // the same for the bird on the wall
            struct A { float3 at : POSITION; float2 uv : TEXCOORD0; half4 tint : COLOR; };
            struct V { float4 at : SV_POSITION; float2 uv : TEXCOORD0; float2 world : TEXCOORD1; half4 tint : COLOR; };
            V Vert(A i) {
                V o;
                float3 w = TransformObjectToWorld(i.at);
                o.at = TransformWorldToHClip(w);
                o.uv = i.uv; o.world = w.xy; o.tint = i.tint * unity_SpriteColor;
                return o;
            }
            float Hash(float2 p) { return frac(sin(dot(p, float2(127.1, 311.7))) * 43758.5453); }
            float Grain(float2 p) {
                float2 c = floor(p), f = p - c;
                return lerp(lerp(Hash(c), Hash(c + float2(1, 0)), f.x), lerp(Hash(c + float2(0, 1)), Hash(c + 1), f.x), f.y);
            }
            // 1 in the middle of the light, 0 at its rim.
            float Near(float2 p, float4 fire, float beat) {
                float2 d = p - fire.xy;
                float a = atan2(d.y, d.x);
                float reach = fire.z * (1 + 0.045 * sin(a * 5 + beat * 2.1) + 0.03 * sin(a * 11 - beat * 3.7) + 0.025 * sin(beat * 5.3));
                return saturate(1 - length(d * float2(1, 1.12)) / max(reach, 0.01));
            }
            half4 Frag(V i) : SV_Target {
                half4 c = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, i.uv) * i.tint;
                float2 p = (floor(i.world * 16) + 0.5) / 16;
                float beat = floor(_Time.y * 11);
                float n = max(Near(p, _CaveFire, beat), Near(p, _CaveSun, beat + 4));
                // Flat rings, like every light in the game.
                float ring = n > 0.62 ? 4 : n > 0.40 ? 3 : n > 0.21 ? 2 : n > 0.02 ? 1 : 0;
                half3 night = half3(0.15, 0.15, 0.27), rim = half3(0.36, 0.29, 0.34), low = half3(0.62, 0.49, 0.42), mid = half3(0.88, 0.76, 0.62), high = half3(1.12, 1.0, 0.84);
                half3 light = ring > 3.5 ? high : ring > 2.5 ? mid : ring > 1.5 ? low : ring > 0.5 ? rim : night;
                if (_Paint > 0.5) {
                    // The stone shows through where the paint has worn off. The stone stays, the picture moves over it.
                    float worn = Grain(p * 2.6) * 0.65 + Grain(p * 7.3) * 0.35;
                    c.a *= step(worn, 0.70) * (ring > 1.5 ? 0.94 : ring > 0.5 ? 0.6 : 0.0);
                    light = min(light * 1.06, 1.1);
                }
                if (_Secret > 0.5) c.a *= _CaveFire.w;
                c.rgb *= light;
                return c;
            }
            ENDHLSL
        }
    }
}
