// Light in a room of dots: flat rings that are added to what lies under them. Black adds nothing.
Shader "Ashenlum/PixelLight" {
    Properties { [NoScaleOffset] _MainTex ("Light", 2D) = "black" {} }
    SubShader {
        Tags { "Queue" = "Transparent" "RenderType" = "Transparent" "RenderPipeline" = "UniversalPipeline" }
        Blend One One ZWrite Off ZTest Always Cull Off
        Pass {
            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment Frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            TEXTURE2D(_MainTex); SAMPLER(sampler_MainTex);
            struct A { float3 at : POSITION; float2 uv : TEXCOORD0; half4 tint : COLOR; };
            struct V { float4 at : SV_POSITION; float2 uv : TEXCOORD0; half4 tint : COLOR; };
            V Vert(A i) { V o; o.at = TransformObjectToHClip(i.at); o.uv = i.uv; o.tint = i.tint * unity_SpriteColor; return o; }
            half4 Frag(V i) : SV_Target { return half4(SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, i.uv).rgb * i.tint.rgb * i.tint.a, 0); }
            ENDHLSL
        }
    }
}
