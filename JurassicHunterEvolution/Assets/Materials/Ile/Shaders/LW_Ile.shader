// Shader de l'île (LW) : couleurs en aplats lues dans les sommets (export Blender), ombrage des creux déjà calculé
// dans ces couleurs, soleil + ombres, brume, vent dans la végétation, lave lumineuse.
//   couleur de sommet RVB = couleur x ombrage des creux (sRVB) ; A = poids du vent (0 fixe, 1 bouge le plus).
// Léger pour le web : pas de texture, une seule lumière, compatible SRP Batcher et GPU instancing.
Shader "LW/Ile"
{
    Properties
    {
        _BaseColor ("Teinte", Color) = (1, 1, 1, 1)
        _Ambiance ("Force de la lumière ambiante", Range(0, 2)) = 1
        _VentForce ("Vent : amplitude (m)", Range(0, 2)) = 0.35
        _VentVitesse ("Vent : vitesse", Range(0, 5)) = 1.2
        _VentDirection ("Vent : direction (x, z)", Vector) = (1, 0, 0.4, 0)
        _Emission ("Lumière propre (lave)", Range(0, 4)) = 0
        _Pulsation ("Pulsation de la lumière", Range(0, 1)) = 0
    }
    SubShader
    {
        Tags { "RenderType" = "Opaque" "RenderPipeline" = "UniversalPipeline" "Queue" = "Geometry" }

        HLSLINCLUDE
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

        CBUFFER_START(UnityPerMaterial)
            half4 _BaseColor;
            half _Ambiance;
            float _VentForce;
            float _VentVitesse;
            float4 _VentDirection;
            half _Emission;
            half _Pulsation;
        CBUFFER_END

        // déplacement du vent, en coordonnées monde ; la phase dépend de la position de l'objet (chaque arbre bouge à son rythme)
        float3 Vent(float3 positionWS, float poids)
        {
            if (poids <= 0.0) return positionWS;
            float3 origine = TransformObjectToWorld(float3(0, 0, 0));
            float phase = dot(origine.xz, float2(0.113, 0.071));
            float t = _Time.y * _VentVitesse;
            float balance = sin(t + phase) * 0.6 + sin(t * 2.3 + phase * 1.7) * 0.3;
            float frisson = sin(t * 5.1 + positionWS.x * 0.7 + positionWS.z * 0.5) * 0.12;
            float2 dir = normalize(_VentDirection.xz + 1e-4);
            positionWS.xz += dir * (balance + frisson) * _VentForce * poids;
            positionWS.y -= abs(balance) * 0.15 * _VentForce * poids;
            return positionWS;
        }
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
            #pragma multi_compile_instancing
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"

            struct Attributes
            {
                float4 positionOS : POSITION;
                float3 normalOS : NORMAL;
                half4 color : COLOR;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };
            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float3 positionWS : TEXCOORD0;
                half3 normalWS : TEXCOORD1;
                half4 color : COLOR;
                half fog : TEXCOORD2;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            Varyings vert(Attributes v)
            {
                Varyings o = (Varyings)0;
                UNITY_SETUP_INSTANCE_ID(v);
                UNITY_TRANSFER_INSTANCE_ID(v, o);
                float3 ws = Vent(TransformObjectToWorld(v.positionOS.xyz), v.color.a);
                o.positionWS = ws;
                o.positionCS = TransformWorldToHClip(ws);
                o.normalWS = TransformObjectToWorldNormal(v.normalOS);
                half3 c = v.color.rgb;
                #if !defined(UNITY_COLORSPACE_GAMMA)
                    c = SRGBToLinear(c);
                #endif
                o.color = half4(c * _BaseColor.rgb, v.color.a);
                o.fog = ComputeFogFactor(o.positionCS.z);
                return o;
            }

            half4 frag(Varyings i) : SV_Target
            {
                UNITY_SETUP_INSTANCE_ID(i);
                half3 n = normalize(i.normalWS);
                Light soleil = GetMainLight(TransformWorldToShadowCoord(i.positionWS));
                half ndl = saturate(dot(n, soleil.direction));
                half3 direct = soleil.color * ndl * soleil.shadowAttenuation * soleil.distanceAttenuation;
                half3 ambiant = SampleSH(n) * _Ambiance;
                half3 c = i.color.rgb * (direct + ambiant);
                if (_Emission > 0)
                {
                    half p = 1.0 + _Pulsation * sin(_Time.y * 2.2 + i.positionWS.y * 0.15 + i.positionWS.x * 0.05);
                    c += i.color.rgb * _Emission * p;
                }
                c = MixFog(c, i.fog);
                return half4(c, 1);
            }
            ENDHLSL
        }

        Pass
        {
            Name "ShadowCaster"
            Tags { "LightMode" = "ShadowCaster" }
            ZWrite On ZTest LEqual ColorMask 0

            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_instancing
            #pragma multi_compile_vertex _ _CASTING_PUNCTUAL_LIGHT_SHADOW
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Shadows.hlsl"

            float3 _LightDirection;
            float3 _LightPosition;

            struct Attributes { float4 positionOS : POSITION; float3 normalOS : NORMAL; half4 color : COLOR; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct Varyings { float4 positionCS : SV_POSITION; };

            Varyings vert(Attributes v)
            {
                Varyings o;
                UNITY_SETUP_INSTANCE_ID(v);
                float3 ws = Vent(TransformObjectToWorld(v.positionOS.xyz), v.color.a);
                float3 nws = TransformObjectToWorldNormal(v.normalOS);
                #if _CASTING_PUNCTUAL_LIGHT_SHADOW
                    float3 dirLumiere = normalize(_LightPosition - ws);
                #else
                    float3 dirLumiere = _LightDirection;
                #endif
                float4 cs = TransformWorldToHClip(ApplyShadowBias(ws, nws, dirLumiere));
                #if UNITY_REVERSED_Z
                    cs.z = min(cs.z, UNITY_NEAR_CLIP_VALUE);
                #else
                    cs.z = max(cs.z, UNITY_NEAR_CLIP_VALUE);
                #endif
                o.positionCS = cs;
                return o;
            }
            half4 frag(Varyings i) : SV_Target { return 0; }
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
            #pragma multi_compile_instancing

            struct Attributes { float4 positionOS : POSITION; half4 color : COLOR; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct Varyings { float4 positionCS : SV_POSITION; };

            Varyings vert(Attributes v)
            {
                Varyings o;
                UNITY_SETUP_INSTANCE_ID(v);
                o.positionCS = TransformWorldToHClip(Vent(TransformObjectToWorld(v.positionOS.xyz), v.color.a));
                return o;
            }
            half frag(Varyings i) : SV_Target { return 0; }
            ENDHLSL
        }
    }
    FallBack Off
}
