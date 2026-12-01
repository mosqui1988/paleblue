#version 440
// PaleBlue: el titilar de las ciudades. Capa barata sobre la foto de la escena:
// escena.frag marca cada luz con alfa = 1 - nivel/255 (nivel 1..3); el resto pasa tal cual.
layout(location = 0) in vec2 qt_TexCoord0;
layout(location = 0) out vec4 fragColor;
layout(std140, binding = 0) uniform buf {
    mat4 qt_Matrix;
    float qt_Opacity;
    float tic;        // octavos de segundo
    vec2 lienzo;
};
layout(binding = 1) uniform sampler2D src;

const int ESPACIO = 0;
const int OCEANO = 5;
const int VERDE = 10;
const int ARENA = 14;
const int HIELO = 18;
const int NOCHE = 22;
const int CREPUSCULO = 26;
const int CIAN = 31;
const int AURORA = 35;
const int AMBAR = 39;
const vec3 PAL[43] = vec3[43](vec3(7.,9.,24.)/255., vec3(12.,15.,36.)/255., vec3(20.,24.,56.)/255., vec3(32.,36.,80.)/255., vec3(52.,52.,108.)/255., vec3(16.,40.,96.)/255., vec3(22.,62.,132.)/255., vec3(34.,92.,166.)/255., vec3(60.,134.,196.)/255., vec3(104.,180.,214.)/255., vec3(30.,62.,64.)/255., vec3(48.,92.,62.)/255., vec3(84.,124.,66.)/255., vec3(132.,154.,78.)/255., vec3(112.,84.,74.)/255., vec3(156.,116.,82.)/255., vec3(198.,156.,102.)/255., vec3(228.,196.,134.)/255., vec3(132.,150.,190.)/255., vec3(178.,196.,222.)/255., vec3(216.,228.,240.)/255., vec3(240.,244.,246.)/255., vec3(9.,14.,38.)/255., vec3(16.,24.,58.)/255., vec3(28.,38.,82.)/255., vec3(44.,54.,108.)/255., vec3(62.,36.,92.)/255., vec3(128.,54.,108.)/255., vec3(206.,82.,110.)/255., vec3(242.,130.,84.)/255., vec3(255.,186.,110.)/255., vec3(28.,92.,156.)/255., vec3(48.,150.,214.)/255., vec3(110.,212.,246.)/255., vec3(196.,242.,255.)/255., vec3(28.,84.,82.)/255., vec3(44.,150.,112.)/255., vec3(96.,220.,150.)/255., vec3(186.,255.,204.)/255., vec3(150.,82.,40.)/255., vec3(226.,140.,52.)/255., vec3(255.,198.,96.)/255., vec3(255.,238.,176.)/255.);
const int OSC[43] = int[43](0, 0, 1, 2, 3, 5, 5, 6, 7, 8, 10, 10, 11, 12, 14, 14, 15, 16, 18, 18, 19, 20, 22, 22, 23, 24, 26, 26, 27, 28, 29, 31, 31, 32, 33, 35, 35, 36, 37, 39, 39, 40, 41);
const int CLA[43] = int[43](1, 2, 3, 4, 4, 6, 7, 8, 9, 9, 11, 12, 13, 13, 15, 16, 17, 17, 19, 20, 21, 21, 23, 24, 25, 25, 27, 28, 29, 30, 30, 32, 33, 34, 34, 36, 37, 38, 38, 40, 41, 42, 42);
const bool CLARA[43] = bool[43](false, false, false, false, false, false, false, false, true, true, false, false, false, true, false, true, true, true, true, true, true, true, false, false, false, false, false, false, true, true, true, false, true, true, true, false, true, true, true, false, true, true, true);

void main() {
    vec4 c = texture(src, qt_TexCoord0);
    int nivel = int((1.0 - c.a) * 255.0 + 0.5);
    if (nivel == 0) { fragColor = c * qt_Opacity; return; }
    uvec2 p = uvec2(qt_TexCoord0 * lienzo);
    uint h = (p.x * 73856093u) ^ (p.y * 19349663u);
    h = (h ^ (h >> 13)) * 1274126177u;
    h ^= h >> 16;
    uint ritmo = 1u + h % 3u;                              // cada luz cambia cada 1, 2 o 3 tics
    uint paso = (uint(tic) + ((h >> 4) & 15u)) / ritmo;
    uint n = (h ^ (paso * 2654435761u)) * 1274126177u;
    n = (n ^ (n >> 15)) % 100u;
    // casi siempre quieta; a veces baja o sube un tono
    int v = nivel + (n < 9u ? -1 : (n >= 94u ? 1 : 0));
    fragColor = vec4(PAL[AMBAR + clamp(v, 0, 3)], 1.0) * qt_Opacity;
}
