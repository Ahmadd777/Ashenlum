// Letters made of dots: one dot of the font is one dot of its sheet, and every letter gets a dark dot all round and a second one below,
// so that it can be read on a light sky as well as in a cave. Works for text in the world and on a canvas.
Shader "Ashenlum/Dots" {
    Properties {
        _MainTex ("Sheet", 2D) = "white" {}
        _FaceColor ("Letters", Color) = (1,1,1,1)
        _Rim ("Round them", Color) = (0.078,0.035,0.055,1)
        _Padding ("Room for the rim", Float) = 2
        _ClipRect ("Clip Rect", vector) = (-32767, -32767, 32767, 32767)
        _StencilComp ("Stencil Comparison", Float) = 8
        _Stencil ("Stencil ID", Float) = 0
        _StencilOp ("Stencil Operation", Float) = 0
        _StencilWriteMask ("Stencil Write Mask", Float) = 255
        _StencilReadMask ("Stencil Read Mask", Float) = 255
        _CullMode ("Cull Mode", Float) = 0
        _ColorMask ("Color Mask", Float) = 15
    }
    SubShader {
        Tags { "Queue"="Transparent" "IgnoreProjector"="True" "RenderType"="Transparent" }
        Stencil { Ref [_Stencil] Comp [_StencilComp] Pass [_StencilOp] ReadMask [_StencilReadMask] WriteMask [_StencilWriteMask] }
        Lighting Off Cull [_CullMode] ZTest [unity_GUIZTestMode] ZWrite Off Fog { Mode Off }
        Blend SrcAlpha OneMinusSrcAlpha
        ColorMask [_ColorMask]
        Pass {
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile __ UNITY_UI_CLIP_RECT
            #pragma multi_compile __ UNITY_UI_ALPHACLIP
            #include "UnityCG.cginc"
            #include "UnityUI.cginc"
            struct appdata { float4 vertex : POSITION; fixed4 color : COLOR; float4 uv : TEXCOORD0; };
            struct v2f { float4 pos : SV_POSITION; fixed4 color : COLOR; float2 uv : TEXCOORD0; float2 at : TEXCOORD1; };
            sampler2D _MainTex; float4 _MainTex_TexelSize; fixed4 _FaceColor, _Rim; float4 _ClipRect; int _UIVertexColorAlwaysGammaSpace;
            v2f vert (appdata v) {
                v2f o;
                o.at = v.vertex.xy;
                // Whole pixels, or a letter in the middle of a line would have thick and thin dots.
                o.pos = UnityPixelSnap(UnityObjectToClipPos(v.vertex));
                if (_UIVertexColorAlwaysGammaSpace && !IsGammaSpace()) v.color.rgb = UIGammaToLinear(v.color.rgb);
                o.color = v.color * _FaceColor;
                o.uv = v.uv.xy;
                return o;
            }
            fixed ink (float2 uv, float x, float y) { return tex2Dlod(_MainTex, float4(uv + float2(x, y) * _MainTex_TexelSize.xy, 0, 0)).a; }
            fixed4 frag (v2f i) : SV_Target {
                fixed here = ink(i.uv, 0, 0), near = 0;
                for (int y = -1; y <= 2; y++) for (int x = -1; x <= 1; x++) near = max(near, ink(i.uv, x, y));
                // Dark letters stand on something light and need no dark round them.
                fixed4 c = here > 0.5 ? i.color : fixed4(_Rim.rgb, _Rim.a * i.color.a * step(0.12, max(i.color.r, max(i.color.g, i.color.b))));
                c.a *= step(0.5, max(here, near));
                #if UNITY_UI_CLIP_RECT
                c.a *= UnityGet2DClipping(i.at, _ClipRect);
                #endif
                #if UNITY_UI_ALPHACLIP
                clip(c.a - 0.001);
                #endif
                return c;
            }
            ENDCG
        }
    }
}
