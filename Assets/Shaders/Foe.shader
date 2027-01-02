// Everything that lives and can hurt: lit like any sprite, white for a moment when it is struck, and with a thin bone
// edge that no darkness takes away. The rule for the player's eye: what has a white edge matters.
// The first pass is the engine's own Sprite-Lit-Default with two lines added.
Shader "Ashenlum/Foe" {
    Properties {
        _MainTex ("Diffuse", 2D) = "white" {}
        _MaskTex ("Mask", 2D) = "white" {}
        _NormalMap ("Normal Map", 2D) = "bump" {}
        _FlashAmount ("Flash Amount", Range(0, 1)) = 0
        _BlowAmount ("Its blow landed", Range(0, 1)) = 0
        _Lean ("Thrown back by a blow, to the right", Range(-1, 1)) = 0
        _EdgeLight ("Edge", Range(0, 1)) = 0.45
        _Own ("Its own colours, seen without any lamp", Range(0, 1)) = 0.3
        _EdgeWidth ("Edge in pixels at 1080 lines", Range(0, 6)) = 2.6
        [HideInInspector] _Color ("Tint", Color) = (1,1,1,1)
        [HideInInspector] _RendererColor ("RendererColor", Color) = (1,1,1,1)
    }
    SubShader {
        Tags { "Queue" = "Transparent" "RenderType" = "Transparent" "RenderPipeline" = "UniversalPipeline" }
        Blend SrcAlpha OneMinusSrcAlpha, One OneMinusSrcAlpha
        Cull Off
        ZWrite Off

        Pass {
            Tags { "LightMode" = "Universal2D" }
            HLSLPROGRAM
            #include "Packages/com.unity.render-pipelines.universal/Shaders/2D/Include/Core2D.hlsl"
            #pragma vertex LitVertex
            #pragma fragment LitFragment
            #include_with_pragmas "Packages/com.unity.render-pipelines.universal/Shaders/2D/Include/ShapeLightShared.hlsl"
            #pragma multi_compile_instancing
            #pragma multi_compile _ DEBUG_DISPLAY
            #pragma multi_compile _ SKINNED_SPRITE

            struct Attributes {
                COMMON_2D_INPUTS
                half4 color : COLOR;
                UNITY_SKINNED_VERTEX_INPUTS
            };
            struct Varyings {
                COMMON_2D_LIT_OUTPUTS
                half4 color : COLOR;
            };

            #include "Packages/com.unity.render-pipelines.universal/Shaders/2D/Include/Lit2DCommon.hlsl"

            CBUFFER_START(UnityPerMaterial)
                half4 _Color;
                half _FlashAmount, _BlowAmount, _EdgeLight, _EdgeWidth, _Own, _Lean;
            CBUFFER_END

            Varyings LitVertex(Attributes input) {
                UNITY_SKINNED_VERTEX_COMPUTE(input);
                SetUpSpriteInstanceProperties();
                input.positionOS = UnityFlipSprite(input.positionOS, unity_SpriteProps.xy);
                input.positionOS.x += _Lean * input.positionOS.y * sign(UNITY_MATRIX_M._m00);
                Varyings o = CommonLitVertex(input);
                o.color = input.color * _Color * unity_SpriteColor;
                return o;
            }

            // How much more solid it is here than a step away. A soft glow changes too slowly to get an edge.
            half Edge(float2 uv, half here, half width) {
                float step = width * _ScreenParams.y / 1080;
                float2 x = ddx(uv) * step, y = ddy(uv) * step;
                half least = here;
                least = min(least, SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, uv + x).a);
                least = min(least, SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, uv - x).a);
                least = min(least, SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, uv + y).a);
                least = min(least, SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, uv - y).a);
                least = min(least, SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, uv + (x + y) * 0.7).a);
                least = min(least, SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, uv - (x + y) * 0.7).a);
                least = min(least, SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, uv + (x - y) * 0.7).a);
                least = min(least, SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, uv - (x - y) * 0.7).a);
                return smoothstep(0.3, 0.65, here - least);
            }

            half4 LitFragment(Varyings input) : SV_Target {
                half4 c = CommonLitFragment(input, input.color);
                half here = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, input.uv).a, edge = Edge(input.uv, here, _EdgeWidth);
                // Never black on black: a living thing keeps a little of its own colour in the darkest corner.
                half4 own = input.color * SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, input.uv);
                c.rgb = max(c.rgb, own.rgb * _Own);
                c.rgb = lerp(c.rgb, half3(0.90, 0.86, 0.78), edge * _EdgeLight);
                // Its blow landed: only ink and bone, seen before any sky. Its edge (3 pixels are one dot) and its own bright dots stay, so the drawing does too.
                half keep = max(step(0.5, Edge(input.uv, here, 3)), step(0.3, dot(own.rgb, half3(0.3, 0.59, 0.11))));
                half3 mark = lerp(half3(0.0044, 0.0033, 0.006), half3(0.807, 0.716, 0.527), keep);
                c.rgb = lerp(lerp(c.rgb, mark, _BlowAmount), 1, _FlashAmount);
                return c;
            }
            ENDHLSL
        }

        // The Scene view and previews without lights.
        Pass {
            Tags { "LightMode" = "UniversalForward" }
            HLSLPROGRAM
            #include "Packages/com.unity.render-pipelines.universal/Shaders/2D/Include/Core2D.hlsl"
            #pragma vertex UnlitVertex
            #pragma fragment UnlitFragment
            struct Attributes {
                COMMON_2D_INPUTS
                half4 color : COLOR;
                UNITY_SKINNED_VERTEX_INPUTS
            };
            struct Varyings {
                COMMON_2D_OUTPUTS
                half4 color : COLOR;
            };
            #include "Packages/com.unity.render-pipelines.universal/Shaders/2D/Include/2DCommon.hlsl"
            #pragma multi_compile_instancing
            #pragma multi_compile _ DEBUG_DISPLAY SKINNED_SPRITE

            CBUFFER_START(UnityPerMaterial)
                half4 _Color;
                half _FlashAmount, _BlowAmount, _EdgeLight, _EdgeWidth, _Own, _Lean;
            CBUFFER_END

            Varyings UnlitVertex(Attributes input) {
                UNITY_SKINNED_VERTEX_COMPUTE(input);
                SetUpSpriteInstanceProperties();
                input.positionOS = UnityFlipSprite(input.positionOS, unity_SpriteProps.xy);
                Varyings o = CommonUnlitVertex(input);
                o.color = input.color * _Color * unity_SpriteColor;
                return o;
            }
            half4 UnlitFragment(Varyings input) : SV_Target {
                half4 c = CommonUnlitFragment(input, input.color);
                c.rgb = lerp(lerp(c.rgb, half3(1, 0.195, 0.045), _BlowAmount), 1, _FlashAmount);
                return c;
            }
            ENDHLSL
        }
    }
}
