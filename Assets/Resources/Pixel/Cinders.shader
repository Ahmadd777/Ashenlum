// A creature that burns away dot by dot. The rule is the drawing's own: Docs/Studio/Art/dima/life/cinders.py, when() and burn().
Shader "Ashenlum/Cinders" {
    Properties {
        _MainTex ("Picture", 2D) = "white" {}
        _Noise ("Sixteen steps, 64 by 64", 2D) = "gray" {}
        _Cell ("The picture on its sheet, in dots", Vector) = (0,0,1,1)
        _Body ("What is drawn of it, in dots: corner and size", Vector) = (0,0,1,1)
        _Side ("1: eaten from the left of the sheet", Float) = 1
        _Line ("What is older than this is gone", Float) = 0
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
            #pragma target 3.5
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "Packages/com.unity.render-pipelines.core/ShaderLibrary/Color.hlsl"
            TEXTURE2D(_MainTex);
            TEXTURE2D(_Noise);
            float4 _MainTex_TexelSize, _Cell, _Body;
            float _Side, _Line;

            struct A { float4 p : POSITION; float2 uv : TEXCOORD0; };
            struct V { float4 p : SV_POSITION; float2 uv : TEXCOORD0; };
            // The renderer's own flip comes in here, not in the mesh.
            V vert(A i) {
                V o;
                i.p.xy *= unity_SpriteProps.xy;
                o.p = TransformObjectToHClip(i.p.xyz);
                o.uv = i.uv;
                return o;
            }

            float4 Dot(int2 d) {
                if (any(d < (int2)_Cell.xy) || any(d >= (int2)_Cell.zw)) return 0;
                return LOAD_TEXTURE2D(_MainTex, d);
            }
            // 0 to 15.
            int Grain(int2 d) {
                int2 at = (d - (int2)_Cell.xy) & 63;
                return (int)round(LOAD_TEXTURE2D(_Noise, at).r * 15);
            }
            float When(int2 d) {
                float2 at = saturate((d - _Body.xy) / max(1, _Body.zw - 1));
                if (_Side < 0) at.x = 1 - at.x;
                return 0.74 * (0.85 * at.x + 0.15 * at.y) + 0.26 * Grain(d) / 15.0;
            }
            bool Gone(int2 d) { return Dot(d).a > 0.5 && When(d) <= _Line; }

            half4 frag(V i) : SV_Target {
                int2 d = (int2)floor(i.uv * _MainTex_TexelSize.zw);
                float4 c = Dot(d);
                float when = When(d);
                if (c.a < 0.5 || when <= _Line) discard;
                float3 show = LinearToSRGB(c.rgb);
                // Before the fire there is black.
                if (when < _Line + 0.2) show = float3(0.110, 0.075, 0.082) + dot(show, float3(0.3, 0.59, 0.11)) * 0.133;
                int near = 4;
                for (int y = -3; y <= 3; y++)
                    for (int x = -3; x <= 3; x++) {
                        int far = abs(x) + abs(y);
                        if (far > 0 && far < near && Gone(d + int2(x, y))) near = far;
                    }
                uint grain = (uint)Grain(d);
                float3 gold = float3(1, 0.914, 0.627), orange = float3(0.941, 0.478, 0.110), red = float3(0.541, 0.141, 0.086);
                if (near == 1) show = grain % 3 == 0 ? orange : gold;
                else if (near == 2) show = grain % 4 == 0 ? red : orange;
                else if (near == 3 && grain % 2 == 0) show = red;
                return half4(SRGBToLinear(show), 1);
            }
            ENDHLSL
        }
    }
}
