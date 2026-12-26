// His other self under the ice: what is warm on him is cold on it.
Shader "Ashenlum/LakePale" {
    Properties { [NoScaleOffset] _MainTex ("Sprite", 2D) = "white" {} }
    SubShader {
        Tags { "Queue" = "Transparent" "RenderType" = "Transparent" "RenderPipeline" = "UniversalPipeline" }
        Blend SrcAlpha OneMinusSrcAlpha, One OneMinusSrcAlpha
        ZWrite Off ZTest Always Cull Off
        Pass {
            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment Frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            TEXTURE2D(_MainTex); SAMPLER(sampler_MainTex);
            struct A { float3 at : POSITION; float2 uv : TEXCOORD0; half4 tint : COLOR; };
            struct V { float4 at : SV_POSITION; float2 uv : TEXCOORD0; half4 tint : COLOR; };
            V Vert(A i) { V o; o.at = TransformObjectToHClip(float3(i.at.xy * unity_SpriteProps.xy, i.at.z)); o.uv = i.uv; o.tint = i.tint * unity_SpriteColor; return o; }
            half4 Frag(V i) : SV_Target {
                half4 c = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, i.uv) * i.tint;
                // The fire turns blue, the bone of his face turns to frost, the black of his cloak stays black.
                c.rgb = lerp(c.rgb, c.bgr * half3(1, 1.08, 1.05), 0.92);
                return c;
            }
            ENDHLSL
        }
    }
}
