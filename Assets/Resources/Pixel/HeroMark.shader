// The hero as he is drawn, no lamp on him. Struck, he is only ink and bone for a moment like the one who struck him; his flame alone keeps its colour.
Shader "Ashenlum/HeroMark" {
    Properties {
        _MainTex ("Picture", 2D) = "white" {}
        _BlowAmount ("Struck", Range(0, 1)) = 0
    }
    SubShader {
        Tags { "Queue" = "Transparent" "RenderType" = "Transparent" "RenderPipeline" = "UniversalPipeline" }
        Blend SrcAlpha OneMinusSrcAlpha
        Cull Off
        ZWrite Off
        Pass {
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            TEXTURE2D(_MainTex); SAMPLER(sampler_MainTex);
            float4 _MainTex_TexelSize;
            half _BlowAmount;
            struct A { float4 p : POSITION; half4 color : COLOR; float2 uv : TEXCOORD0; };
            struct V { float4 p : SV_POSITION; half4 color : COLOR; float2 uv : TEXCOORD0; };
            V vert(A i) {
                V o;
                i.p.xy *= unity_SpriteProps.xy;
                o.p = TransformObjectToHClip(i.p.xyz);
                o.color = i.color * unity_SpriteColor;
                o.uv = i.uv;
                return o;
            }
            half Solid(float2 uv) { return SAMPLE_TEXTURE2D_LOD(_MainTex, sampler_MainTex, uv, 0).a; }
            half4 frag(V i) : SV_Target {
                half4 raw = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, i.uv), c = raw * i.color;
                float2 s = _MainTex_TexelSize.xy;
                half least = min(min(Solid(i.uv + float2(s.x, 0)), Solid(i.uv - float2(s.x, 0))), min(Solid(i.uv + float2(0, s.y)), Solid(i.uv - float2(0, s.y))));
                half bone = max(step(least, 0.5), step(0.3, dot(raw.rgb, half3(0.3, 0.59, 0.11))));
                half flame = step(0.35, raw.r - raw.b);
                half3 mark = lerp(lerp(half3(0.0044, 0.0033, 0.006), half3(0.807, 0.716, 0.527), bone), raw.rgb, flame);
                c.rgb = lerp(c.rgb, mark, _BlowAmount);
                return c;
            }
            ENDHLSL
        }
    }
}
