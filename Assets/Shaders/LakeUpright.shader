// The hero while the picture turns over: he is drawn past the turned matrix, upright, once head over heels around his own middle.
Shader "Ashenlum/LakeUpright" {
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
            float4 _LakeEye, _LakeRoll;
            struct A { float3 at : POSITION; float2 uv : TEXCOORD0; half4 tint : COLOR; };
            struct V { float4 at : SV_POSITION; float2 uv : TEXCOORD0; half4 tint : COLOR; };
            V Vert(A i) {
                V o;
                float2 local = i.at.xy * unity_SpriteProps.xy;
                float2 at = TransformObjectToWorld(float3(local, i.at.z)).xy - _LakeRoll.xy;
                float s = sin(_LakeRoll.z), c = cos(_LakeRoll.z);
                at = float2(at.x * c - at.y * s, at.x * s + at.y * c) + _LakeRoll.xy;
                o.at = float4((at - _LakeEye.xy) / _LakeEye.zw, 0.5, 1);
                o.at.y *= _ProjectionParams.x;
                o.uv = i.uv;
                o.tint = i.tint * unity_SpriteColor;
                return o;
            }
            half4 Frag(V i) : SV_Target { return SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, i.uv) * i.tint; }
            ENDHLSL
        }
    }
}
