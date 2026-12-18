// Shader de l'eau (LW) : mer, lagon, récif, rivières et cascades, animés sans texture (calculs simples, léger pour le web).
//   - ondulations : petites vagues calculées dans le pixel (sinus croisés), reflets du soleil qui scintillent ;
//   - _Courant > 0 : l'eau coule (traînées claires qui défilent : rivières, cascades) ;
//   - _Mousse > 0 : écume qui « respire » (récif, pied des cascades).
// Reçoit les ombres de l'île et la brume.
Shader "LW/Eau"
{
    Properties
    {
        _BaseColor ("Couleur", Color) = (0, 0.6, 0.8, 1)
        _CouleurCreux ("Couleur des creux de vagues", Color) = (0, 0.45, 0.7, 1)
        _Echelle ("Taille des vagues (m)", Range(1, 80)) = 14
        _Vitesse ("Vitesse des vagues", Range(0, 3)) = 0.6
        _Reflets ("Reflets du soleil", Range(0, 3)) = 1
        _Courant ("Courant (rivière, cascade)", Range(0, 4)) = 0
        _SensCourant ("Sens : 0 = à plat, 1 = vers le bas", Range(0, 1)) = 0
        _Mousse ("Écume", Range(0, 1)) = 0
    }
    SubShader
    {
        Tags { "RenderType" = "Opaque" "RenderPipeline" = "UniversalPipeline" "Queue" = "Geometry" }

        HLSLINCLUDE
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
        CBUFFER_START(UnityPerMaterial)
            half4 _BaseColor;
            half4 _CouleurCreux;
            float _Echelle;
            float _Vitesse;
            half _Reflets;
            float _Courant;
            half _SensCourant;
            half _Mousse;
        CBUFFER_END
        ENDHLSL

        Pass
        {
            Name "ForwardLit"
            Tags { "LightMode" = "UniversalForward" }

            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE _MAIN_LIGHT_SHADOWS_SCREEN
            #pragma multi_compile_fragment _ _SHADOWS_SOFT _SHADOWS_SOFT_LOW _SHADOWS_SOFT_MEDIUM _SHADOWS_SOFT_HIGH
            #pragma multi_compile_fog
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"

            struct Attributes { float4 positionOS : POSITION; float3 normalOS : NORMAL; };
            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float3 positionWS : TEXCOORD0;
                half3 normalWS : TEXCOORD1;
                half fog : TEXCOORD2;
            };

            Varyings vert(Attributes v)
            {
                Varyings o;
                o.positionWS = TransformObjectToWorld(v.positionOS.xyz);
                o.positionCS = TransformWorldToHClip(o.positionWS);
                o.normalWS = TransformObjectToWorldNormal(v.normalOS);
                o.fog = ComputeFogFactor(o.positionCS.z);
                return o;
            }

            // hauteur de vague et sa pente, somme de 3 sinus croisés
            float Vague(float2 p, float t, out float2 pente)
            {
                float2 d1 = float2(0.8, 0.6), d2 = float2(-0.5, 0.85), d3 = float2(0.15, -0.99);
                float a1 = dot(p, d1) * 1.0 + t, a2 = dot(p, d2) * 1.7 + t * 1.3, a3 = dot(p, d3) * 2.9 + t * 1.9;
                pente = d1 * cos(a1) + d2 * cos(a2) * 0.6 * 1.7 + d3 * cos(a3) * 0.3 * 2.9;
                return sin(a1) + sin(a2) * 0.6 + sin(a3) * 0.3;
            }

            half4 frag(Varyings i) : SV_Target
            {
                float t = _Time.y * _Vitesse;
                float2 p = i.positionWS.xz / _Echelle;
                float2 pente;
                float h = Vague(p, t, pente);                                    // entre -1,9 et 1,9

                float2 pente2; Vague(p * 3.7 + 11.0, t * 1.6, pente2);                // petites rides par-dessus
                half3 n = normalize(half3(-(pente.x + pente2.x * 0.6) * 0.1, 1, -(pente.y + pente2.y * 0.6) * 0.1));
                half3 nGeo = normalize(i.normalWS);
                if (nGeo.y < 0.7) n = nGeo;                                       // cascades (verticales) : normale du maillage

                half3 c = lerp(_CouleurCreux.rgb, _BaseColor.rgb, saturate(h * 0.3 + 0.55));

                if (_Courant > 0)                                                 // traînées qui défilent dans le sens du courant
                {
                    float axe = lerp(i.positionWS.x * 0.35 + i.positionWS.z * 0.2, i.positionWS.y * 0.6, _SensCourant);
                    float s = frac(axe + _Time.y * _Courant * lerp(0.25, -0.6, _SensCourant) + sin(i.positionWS.z * 0.9 + i.positionWS.x * 0.4) * 0.3);
                    c = lerp(c, half3(1, 1, 1), smoothstep(0.82, 0.95, s) * 0.45);
                }
                if (_Mousse > 0)
                {
                    float m = 0.75 + 0.25 * sin(_Time.y * 1.6 + i.positionWS.x * 0.21 + i.positionWS.z * 0.17);
                    c = lerp(c, half3(1, 1, 1), _Mousse * m);
                }

                Light soleil = GetMainLight(TransformWorldToShadowCoord(i.positionWS));
                half ombre = soleil.shadowAttenuation * soleil.distanceAttenuation;
                half ndl = saturate(dot(nGeo, soleil.direction));
                half3 lum = c * (soleil.color * (0.55 + 0.45 * ndl) * lerp(0.6, 1.0, ombre) + SampleSH(n) * 0.5);

                // scintillement du soleil sur les crêtes
                half3 vue = normalize(GetWorldSpaceViewDir(i.positionWS));
                half3 r = reflect(-soleil.direction, n);
                half reflet = pow(saturate(dot(r, vue)), 400) * 0.8 * _Reflets * ombre;   // petits éclats, pas de grandes taches
                reflet += smoothstep(1.75, 1.9, h) * 0.05 * _Reflets * ombre;    // crêtes à peine plus claires
                lum += soleil.color * reflet;

                lum = MixFog(lum, i.fog);
                return half4(lum, 1);
            }
            ENDHLSL
        }

        Pass
        {
            Name "DepthOnly"
            Tags { "LightMode" = "DepthOnly" }
            ZWrite On ColorMask R
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            struct Attributes { float4 positionOS : POSITION; };
            struct Varyings { float4 positionCS : SV_POSITION; };
            Varyings vert(Attributes v) { Varyings o; o.positionCS = TransformObjectToHClip(v.positionOS.xyz); return o; }
            half frag(Varyings i) : SV_Target { return 0; }
            ENDHLSL
        }
    }
    FallBack Off
}
