#version 440
// PaleBlue: la escena entera a resolución lógica (un fragmento = un píxel de pixel art).
// Traducción de herramientas/maqueta.py. GENERADO a escena.frag por fondo/construir.py.
layout(location = 0) in vec2 qt_TexCoord0;
layout(location = 0) out vec4 fragColor;
layout(std140, binding = 0) uniform buf {
    mat4 qt_Matrix;
    float qt_Opacity;
    mat4 camM;        // cámara -> Tierra
    mat4 camC;        // cámara -> cielo
    vec4 lienzo;      // ancho, alto, CX, CY
    vec4 optica;      // R, F, DIST, k (alto/600)
    vec4 solT;        // dirección del Sol (Tierra), w = fase de la Luna
    vec4 lunaT;       // dirección de la Luna (Tierra)
    vec4 usuario;     // vector del usuario, w = lluvia real sobre él (0..1)
    vec4 solP;        // x, y en pantalla, visible, altura
    vec4 lunaP;       // x, y, radio (0 = oculta), ángulo de los mares
    vec4 lunaL;       // luz sobre la Luna (ejes de pantalla)
    vec4 capaA;       // nubes: edad, peso, semilla
    vec4 capaB;
    vec4 tiempo;      // día del año, desvío de auroras, tic, tic lento
    vec4 plan0; vec4 plan1; vec4 plan2; vec4 plan3; vec4 plan4; vec4 plan5; vec4 plan6;  // x, y, número de planeta (0 = oculto)
};
layout(binding = 1) uniform sampler2D mapa;      // R = color de día + 128 si es tierra, G = luces, B = resplandor
layout(binding = 2) uniform sampler2D relieve;   // R, G = pendiente, B = altura / 32
layout(binding = 3) uniform sampler2D estrellas; // 6x32x32 celdas, 16 huecos de 2 téxeles
layout(binding = 4) uniform sampler2D planetas;  // 7 celdas de 25x17, R = color + 1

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

const float PI = 3.14159265358979;
int ix, iy;
float bay;

float bayer(int x, int y) {
    const float B[16] = float[16](0.,8.,2.,10., 12.,4.,14.,6., 3.,11.,1.,9., 15.,7.,13.,5.);
    return B[(y & 3) * 4 + (x & 3)] / 16.0 + 1.0 / 32.0;
}

uint hashu(uint x, uint y, uint z, uint s) {
    uint n = (x * 73856093u) ^ (y * 19349663u) ^ (z * 83492791u) ^ (s * 2654435761u);
    n = (n ^ (n >> 13)) * 1274126177u;
    return n ^ (n >> 16);
}
float h01(ivec3 p, int s) { return float(hashu(uint(p.x), uint(p.y), uint(p.z), uint(s)) & 65535u) / 65535.0; }

float ruido3(vec3 p, float escala, int semilla) {
    p = p * escala + vec3(0.37, 0.61, 0.13);        // la semilla ya entra en el hash: sumarla aquí perdía precisión
    vec3 fl = floor(p);
    ivec3 i = ivec3(fl);
    vec3 f = p - fl;
    f = f * f * (3.0 - 2.0 * f);
    float c00 = mix(h01(i, semilla), h01(i + ivec3(1,0,0), semilla), f.x);
    float c10 = mix(h01(i + ivec3(0,1,0), semilla), h01(i + ivec3(1,1,0), semilla), f.x);
    float c01 = mix(h01(i + ivec3(0,0,1), semilla), h01(i + ivec3(1,0,1), semilla), f.x);
    float c11 = mix(h01(i + ivec3(0,1,1), semilla), h01(i + ivec3(1,1,1), semilla), f.x);
    return mix(mix(c00, c10, f.y), mix(c01, c11, f.y), f.z);
}

float viento(float lat) {   // grados de longitud por día
    float a = abs(lat);
    if (a < 20.0) return -9.0;
    if (a < 30.0) return mix(-9.0, 6.0, (a - 20.0) / 10.0);
    if (a < 45.0) return mix(6.0, 16.0, (a - 30.0) / 15.0);
    if (a < 60.0) return mix(16.0, 12.0, (a - 45.0) / 15.0);
    if (a < 75.0) return mix(12.0, 4.0, (a - 60.0) / 15.0);
    return mix(4.0, 0.0, clamp((a - 75.0) / 15.0, 0.0, 1.0));
}

float climaNubes(float a) {
    if (a < 8.0) return mix(0.06, 0.04, a / 8.0);
    if (a < 22.0) return mix(0.04, -0.07, (a - 8.0) / 14.0);
    if (a < 32.0) return mix(-0.07, -0.02, (a - 22.0) / 10.0);
    if (a < 50.0) return mix(-0.02, 0.06, (a - 32.0) / 18.0);
    if (a < 65.0) return mix(0.06, 0.04, (a - 50.0) / 15.0);
    return mix(0.04, -0.04, clamp((a - 65.0) / 25.0, 0.0, 1.0));
}

float capaNubes(vec3 nt, float lat, vec4 capa) {
    float a = radians(-viento(lat) * capa.x);
    float ca = cos(a), sa = sin(a);
    int sem = int(capa.z);
    vec3 p = vec3(nt.x * ca - nt.y * sa, nt.x * sa + nt.y * ca, nt.z);
    vec3 w = vec3(ruido3(p, 3.0, sem + 5), ruido3(p, 3.0, sem + 6), ruido3(p, 3.0, sem + 7)) - 0.5;
    vec3 q = p + w * 0.22;
    return ruido3(q, 6.0, sem + 1) * 0.55 + ruido3(q, 15.0, sem + 2) * 0.30 + ruido3(q, 40.0, sem + 4) * 0.15;
}

float nubes(vec3 nt, float lat) {
    float total = capaA.y * capaNubes(nt, lat, capaA) + capaB.y * capaNubes(nt, lat, capaB);
    float n = 0.5 + (total - 0.5) * 1.35 + climaNubes(abs(lat));
    return n - clamp(2.0 - (1.0 - dot(nt, usuario.xyz)) / 0.012, 0.0, 1.0) * 0.32;   // claro sobre el usuario
}

// ---------------------------------------------------------------- cielo
vec2 proyecta(vec3 vc) { return vec2(lienzo.z + optica.y * vc.x / -vc.z, lienzo.w - optica.y * vc.y / -vc.z); }

void cara(vec3 d, out int c, out vec2 uv) {
    vec3 a = abs(d);
    if (a.x >= a.y && a.x >= a.z) { c = d.x > 0.0 ? 0 : 1; uv = d.yz / a.x; }
    else if (a.y >= a.z)          { c = d.y > 0.0 ? 2 : 3; uv = d.xz / a.y; }
    else                          { c = d.z > 0.0 ? 4 : 5; uv = d.xy / a.z; }
}
vec3 desdeCara(int c, vec2 uv) {
    float s = (c & 1) == 0 ? 1.0 : -1.0;
    vec3 d = c < 2 ? vec3(s, uv.x, uv.y) : (c < 4 ? vec3(uv.x, s, uv.y) : vec3(uv.x, uv.y, s));
    return normalize(d);
}

bool titila(ivec2 e) { return ((e.x * 7 + e.y * 13 + int(tiempo.z)) % 11) == 0; }

int cielo(vec3 dcielo) {
    const vec3 POLO = vec3(-0.867666, -0.198076, 0.455984);
    const vec3 CENTRO = vec3(-0.054876, -0.873437, -0.483835);
    float b = degrees(asin(clamp(dot(dcielo, POLO), -1.0, 1.0)));
    float hacia = clamp(dot(dcielo, CENTRO), -1.0, 1.0);
    float via = exp(-pow(b / 11.0, 2.0)) * (0.55 + 0.45 * hacia);
    via = via * (0.45 + 0.75 * ruido3(dcielo, 5.0, 9)) - 0.25 * exp(-pow(b / 2.5, 2.0)) * ruido3(dcielo, 14.0, 3);
    int col = ESPACIO;
    if (via > 0.18 + bay * 0.25) col = ESPACIO + 1;
    if (via > 0.42 + bay * 0.25) col = ESPACIO + 2;
    if (via > 0.70 + bay * 0.20) col = ESPACIO + 3;

    mat3 aCam = transpose(mat3(camC));            // cielo -> cámara
    ivec2 pix = ivec2(ix, iy);
    int c; vec2 uv;
    cara(dcielo, c, uv);

    // polvo de estrellas decorativo: como mucho una por celdilla
    const float GP = 420.0;
    ivec2 cel = ivec2(floor((uv + 1.0) * 0.5 * GP));
    uint hp = hashu(uint(cel.x), uint(cel.y), uint(c), 77u);
    if ((hp & 255u) < 34u) {
        vec2 off = vec2(float((hp >> 8) & 255u), float((hp >> 16) & 255u)) / 255.0 * 0.7 + 0.15;
        vec3 vc = aCam * desdeCara(c, (vec2(cel) + off) / GP * 2.0 - 1.0);
        if (ivec2(floor(proyecta(vc))) == pix) col = (hp >> 24) < 70u ? ESPACIO + 4 : ESPACIO + 3;
    }

    // estrellas reales
    ivec2 cr = clamp(ivec2(floor((uv + 1.0) * 16.0)), ivec2(0), ivec2(31));
    int celda = (c * 32 + cr.y) * 32 + cr.x;
    int mejor = 99;
    for (int k = 0; k < 16; k++) {
        ivec2 p = ivec2((celda % 128) * 32 + k * 2, celda / 128);
        ivec3 a = ivec3(texelFetch(estrellas, p, 0).rgb * 255.0 + 0.5);
        ivec3 e = ivec3(texelFetch(estrellas, p + ivec2(1, 0), 0).rgb * 255.0 + 0.5);
        int clase = e.g;                           // 0 vacío, 1 débil, 2 media, 3 brillante, 4 muy brillante
        if (clase == 0) break;
        vec2 suv = vec2(float(a.r * 256 + a.g), float(a.b * 256 + e.r)) / 65535.0 * 4.0 - 2.0;
        vec3 vc = aCam * desdeCara(c, suv);
        if (vc.z > -0.3) continue;
        ivec2 s = ivec2(floor(proyecta(vc)));
        ivec2 d = pix - s;
        int m = abs(d.x) + abs(d.y);
        if (m > 2 || (d.x != 0 && d.y != 0)) continue;
        int color = e.b == 0 ? CIAN + 3 : (e.b == 1 ? HIELO + 3 : (e.b == 2 ? AMBAR + 3 : CREPUSCULO + 4));
        bool t = titila(s);
        int v = -1;
        if (clase == 1 && m == 0) v = t ? ESPACIO + 4 : HIELO + 1;
        if (clase == 2 && m == 0) v = t ? HIELO + 1 : color;
        if (clase >= 3 && m == 0) v = color;
        if (clase >= 3 && m == 1) v = t ? ESPACIO + 4 : HIELO;
        if (clase == 4 && m == 2) v = ESPACIO + 4;
        if (v >= 0) {
            int orden = m * 10 - clase;            // gana el centro y la más brillante
            if (orden < mejor) { mejor = orden; col = v; }
        }
    }
    return col;
}

int planetaEn(int col, vec4 p, vec2 pc) {
    if (p.z <= 0.0) return col;
    ivec2 d = ivec2(floor(pc)) - ivec2(floor(p.xy)) + ivec2(12, 8);   // celda de 25x17
    if (d.x < 0 || d.x > 24 || d.y < 0 || d.y > 16) return col;
    int v = int(texelFetch(planetas, ivec2((int(p.z) - 1) * 25 + d.x, d.y), 0).r * 255.0 + 0.5);
    return v > 0 ? v - 1 : col;
}

int luzCiudad = -1;

void main() {
    vec2 q = qt_TexCoord0 * lienzo.xy;
    ix = int(floor(q.x)); iy = int(floor(q.y));
    vec2 pc = vec2(ix, iy) + 0.5;
    bay = bayer(ix, iy);
    float CX = lienzo.z, CY = lienzo.w, R = optica.x, F = optica.y, DIST = optica.z, K = optica.w;
    mat3 M = mat3(camM);
    vec3 s = solT.xyz;
    vec3 d = normalize(vec3((pc.x - CX) / F, (CY - pc.y) / F, -1.0));

    // corte con la Tierra
    float od = DIST * d.z;
    float disc = od * od - (DIST * DIST - 1.0);
    bool dentro = disc > 0.0;

    int img = ESPACIO;
    vec3 libre = vec3(-1.0);
    if (!dentro) {
        img = cielo(normalize(mat3(camC) * d));
        img = planetaEn(img, plan0, pc); img = planetaEn(img, plan1, pc); img = planetaEn(img, plan2, pc);
        img = planetaEn(img, plan3, pc); img = planetaEn(img, plan4, pc); img = planetaEn(img, plan5, pc);
        img = planetaEn(img, plan6, pc);

        // Sol
        if (solP.z > 0.5) {
            float rs = distance(pc, solP.xy);
            float halo = exp(-rs / (26.0 * K));
            float um = (bay - 0.5) * 0.10;
            if (halo > 0.10 + um) img = CREPUSCULO + 1;
            if (halo > 0.22 + um) img = CREPUSCULO + 2;
            if (halo > 0.40 + um) img = CREPUSCULO + 3;
            if (halo > 0.62 + um) img = CREPUSCULO + 4;
            if (halo > 0.85 + um) img = AMBAR + 3;
            if (rs < 8.0 * K) img = AMBAR + 3;
            if (rs < 6.0 * K) libre = vec3(255.0, 250.0, 236.0) / 255.0;
        }
        // Luna
        if (lunaP.z > 0.0) {
            float rl = lunaP.z;
            float dx = (pc.x - lunaP.x) / rl, dy = (lunaP.y - pc.y) / rl;
            float r2 = dx * dx + dy * dy;
            if (r2 < 1.0) {
                libre = vec3(-1.0);
                vec3 nl = vec3(dx, dy, sqrt(1.0 - r2));
                float ilum = dot(nl, lunaL.xyz);
                float ang = lunaP.w;
                float mx = dx * cos(ang) - dy * sin(ang), my = dx * sin(ang) + dy * cos(ang);
                const vec3 MARES[8] = vec3[8](vec3(-0.30,0.45,0.26), vec3(0.20,0.40,0.16), vec3(0.36,0.12,0.20),
                    vec3(0.66,0.30,0.11), vec3(-0.58,0.05,0.33), vec3(-0.15,-0.35,0.16), vec3(0.55,-0.08,0.13), vec3(-0.05,0.15,0.10));
                bool mar = false;
                for (int i = 0; i < 8; i++) { vec2 u = vec2(mx, my) - MARES[i].xy; if (dot(u, u) < MARES[i].z * MARES[i].z) mar = true; }
                img = mar ? HIELO : HIELO + 2;
                if (ilum < 0.12 && ilum > -0.02 && bay < 0.5) img = HIELO;
                if (ilum <= -0.02) img = ESPACIO + 2;
                if (r2 > 0.80 && ilum > 0.0) img = HIELO + 3;
            }
        }
    } else {
        // ------------------------------------------------------------ la Tierra
        float t = -od - sqrt(disc);
        vec3 p = vec3(0.0, 0.0, DIST) + t * d;
        float mu = -dot(p, d);
        vec3 nt = normalize(M * p);
        float luz = dot(nt, s);
        vec3 vista = -(M * d);
        float la = degrees(asin(clamp(nt.z, -1.0, 1.0)));
        float lo = degrees(atan(nt.y, nt.x));
        ivec2 tam = textureSize(mapa, 0);
        int my = clamp(int((90.0 - la) / 180.0 * float(tam.y)), 0, tam.y - 1);
        int mx = int((lo + 180.0) / 360.0 * float(tam.x)) % tam.x;
        ivec3 tx = ivec3(texelFetch(mapa, ivec2(mx, my), 0).rgb * 255.0 + 0.5);
        vec3 tr = texelFetch(relieve, ivec2(mx, my), 0).rgb * 255.0;
        bool tierra = tx.r >= 128;
        int colDia = tx.r & 127;
        int lz = tx.g;
        float resp = float(tx.b);
        float altM = tr.b * 32.0;
        vec2 rel = (tr.rg - 128.0) / 127.0;

        float lor = radians(lo), lar = radians(la);
        vec3 este = vec3(-sin(lor), cos(lor), 0.0);
        vec3 norte = vec3(-sin(lar) * cos(lor), -sin(lar) * sin(lor), cos(lar));
        float se = dot(este, s), sn = dot(norte, s);

        // nieve según la estación (climatología aproximada)
        float invierno = cos(2.0 * PI * (tiempo.x - 20.0) / 365.25);
        float inv = la >= 0.0 ? invierno : -invierno;
        float lineaNieve = max(5200.0 - 62.0 * abs(la) - 1100.0 * inv, 300.0);
        // la nieve del llano entra poco a poco y con borde irregular (a latitud fija salía una raya)
        float llano = smoothstep(-5.0, 7.0, abs(la) - (60.0 - 9.0 * inv) + (ruido3(nt, 22.0, 11) - 0.5) * 16.0);
        bool nieve = tierra && ((altM > lineaNieve + (bay - 0.5) * 300.0) || bay < llano * (0.5 + 0.5 * inv));
        if (nieve) colDia = altM > lineaNieve + 600.0 ? HIELO + 3 : HIELO + 2;

        // relieve
        float luzSuelo = luz + rel.x * se + rel.y * sn - (1.0 - sqrt(clamp(1.0 - dot(rel, rel), 0.0, 1.0))) * luz;
        float dif = (luzSuelo - luz) / max(abs(luz), 0.12);
        if (tierra && dif > 0.10 + bay * 0.25 && luz > 0.0) colDia = CLA[colDia];
        if (tierra && dif < -0.10 - bay * 0.25) colDia = OSC[colDia];
        if (tierra && dif < -0.55 - bay * 0.3) colDia = OSC[colDia];

        // nubes con volumen y sombra
        vec3 sTan = s - dot(nt, s) * nt;
        sTan /= max(length(sTan), 1e-6);
        float nube = nubes(nt, la);
        float haciaSol = nubes(normalize(nt + sTan * 0.006), la);
        float desplaz = clamp(0.004 / max(luz, 0.12), 0.0, 0.03);
        float sombraN = nubes(normalize(nt + sTan * desplaz), la);
        bool hayNube = nube > 0.58 + bay * 0.05;
        bool densa = nube > 0.65 + bay * 0.03;
        float grad = haciaSol - nube;

        int cd = colDia;
        if (!hayNube && sombraN > 0.62 && luz > 0.0) cd = OSC[cd];

        // reflejo del sol en el mar
        vec3 refl = 2.0 * luz * nt - s;
        float espec = clamp(dot(refl, vista), 0.0, 1.0);
        bool marLibre = !tierra && !hayNube && luz > 0.02;
        float chispa = float(hashu(uint(ix), uint(iy), uint(tiempo.w), 31u) & 1023u) / 1023.0;
        float cerca = clamp((espec - 0.975) / 0.025, 0.0, 1.0) * clamp(luz / 0.35, 0.0, 1.0);
        if (marLibre && cerca * 0.7 > bay) cd = OCEANO + 3;
        if (marLibre && cerca * cerca * 0.35 > chispa) cd = CIAN + 3;

        if (hayNube) {
            int cn = densa ? HIELO + 3 : HIELO + 2;
            if (grad > 0.035 + bay * 0.03 && densa) cn = HIELO + 1;
            if (grad > 0.07 + bay * 0.03) cn = HIELO;
            if (grad < -0.03 - bay * 0.03 && !densa) cn = HIELO + 3;
            cd = cn;
        }
        int s1 = OSC[cd];
        int s2 = hayNube ? HIELO : OSC[s1];

        // noche, con luz de luna según la fase
        float faseL = solT.w;
        vec3 lunaU = lunaT.xyz;
        float luzLuna = dot(nt, lunaU);
        int n1 = tierra ? NOCHE + 3 : NOCHE + 1;
        int n2 = tierra ? NOCHE + 2 : NOCHE;
        bool lunada = luzLuna > 0.25 && bay < faseL * 0.4 * clamp(luzLuna, 0.0, 1.0);
        if (lunada) n2 = tierra ? NOCHE + 3 : NOCHE + 1;
        if (hayNube) {
            n1 = NOCHE + 3;
            n2 = (densa && bay < 0.6) ? NOCHE + 3 : NOCHE + 2;
            if (lunada && densa) n2 = NOCHE + 3;
        }

        bool clara = CLARA[cd] || (tierra && rel.x * se + rel.y * sn > 0.02);
        if (tierra && !hayNube && bay < 0.45) s1 = clara ? CREPUSCULO + 3 : ARENA;      // hora dorada
        s2 = hayNube ? AMBAR + 3 : (tierra ? (clara ? CREPUSCULO + 3 : ARENA) : OCEANO);
        int s3 = hayNube ? CREPUSCULO + 4 : (tierra ? (clara ? CREPUSCULO + 2 : CREPUSCULO + 1) : NOCHE + 2);
        int s4 = hayNube ? CREPUSCULO + 2 : (tierra ? (clara ? CREPUSCULO + 1 : CREPUSCULO) : NOCHE + 1);

        const float UM[7] = float[7](0.28, 0.16, 0.07, 0.015, -0.035, -0.09, -0.15);
        float f = luz >= UM[0] ? 0.0 : 6.0;
        for (int i = 0; i < 6; i++)
            if (luz < UM[i] && luz >= UM[i + 1]) f = float(i) + (UM[i] - luz) / (UM[i] - UM[i + 1]);
        int nivel = f >= 6.0 ? 6 : clamp(int(floor(f + bay - 0.5)), 0, 6);
        int g = nivel == 0 ? cd : nivel == 1 ? s1 : nivel == 2 ? s2 : nivel == 3 ? s3 : nivel == 4 ? s4 : nivel == 5 ? n1 : n2;
        float tinte = clamp(1.0 - abs(f - 2.4) / 0.9, 0.0, 1.0) * 0.4;
        if (hayNube && bay < tinte) g = CREPUSCULO + 4;

        // reflejo de la Luna
        vec3 reflL = 2.0 * luzLuna * nt - lunaU;
        float especL = clamp(dot(reflL, vista), 0.0, 1.0);
        bool marNoche = !tierra && !hayNube && luz < -0.12 && luzLuna > 0.05;
        if (marNoche && especL > 0.990 - 0.012 * faseL - bay * 0.006) g = NOCHE + 3;
        if (marNoche && especL > 0.9975 - 0.002 * faseL && faseL > 0.3) g = HIELO;

        // ciudades
        float enciende = clamp(-luz / 0.12, 0.0, 1.0);
        bool nocheOk = enciende > bay && !densa;
        if (nocheOk && resp > 70.0 + bay * 120.0 && lz == 0) g = AMBAR;
        bool on = lz > 0 && nocheOk;
        if (on) g = lz >= 200 ? AMBAR + 2 : AMBAR + 1;
        if (on && lz == 255 && bay < 0.3) g = AMBAR + 3;
        if (on) { luzCiudad = g; }                 // para que brillo.frag las haga titilar
        if (hayNube && !densa && lz > 0 && enciende > bay && bay < 0.5) g = AMBAR;

        // lluvia real donde vive el usuario: nubes translúcidas (tramado) que derivan despacio
        float ll = usuario.w;
        if (ll > 0.0) {
            float lejos = (1.0 - dot(nt, usuario.xyz)) / (0.00030 + 0.00025 * ll);   // < 1 dentro (1,5-2 grados)
            vec3 deriva = vec3(tiempo.w * 0.0003, tiempo.w * -0.00015, 0.0);
            float forma = (1.0 - lejos) * 0.8 + (ruido3(nt + deriva, 90.0, 41) - 0.5) * 1.1
                        + (ruido3(nt + deriva, 260.0, 42) - 0.5) * 0.45;
            bool dia = luz > -0.04;
            // tres densidades de tramado: velo por fuera, más tupida y oscura en el centro
            if (forma > 0.05 && bay < 0.30) g = dia ? HIELO + 1 : NOCHE + 3;
            if (forma > 0.30 && bay < 0.60) g = dia ? HIELO : NOCHE + 3;
            if (forma > 0.55 && bay < 0.85) g = dia ? (bay < 0.4 ? ESPACIO + 4 : HIELO) : NOCHE + 2;
            // cortinas de lluvia en diagonal, bajo la parte densa
            if (forma > 0.40 && ((ix + iy * 2 + int(tiempo.z)) % 7) == 0) g = dia ? CIAN : NOCHE + 3;
            // tormenta: algún destello dentro de la mancha
            if (ll > 0.95 && forma > 0.4) {
                ivec2 b = ivec2(ix / 4, iy / 4);
                if ((hashu(uint(b.x), uint(b.y), uint(tiempo.z), 9u) % 90u) == 0u) g = (ix % 4 == 1 && iy % 4 == 1) ? HIELO + 3 : (bay < 0.5 ? HIELO + 1 : g);
            }
        }

        // relámpagos: destellos sueltos en nubes densas de la cara de noche
        if (densa && luz < -0.1 && abs(la) < 45.0) {
            ivec2 b = ivec2(ix / 5, iy / 5);
            if ((hashu(uint(b.x), uint(b.y), uint(tiempo.z), 5u) % 1400u) == 0u) {
                if (ix % 5 == 2 && iy % 5 == 2) g = HIELO + 3;
                else if (bay < 0.5) g = HIELO + 1;
            }
        }

        // auroras
        for (int i = 0; i < 2; i++) {
            vec3 polo = i == 0 ? vec3(0.048056, -0.154293, 0.986856) : vec3(-0.048056, 0.154293, -0.986856);
            float angA = degrees(acos(clamp(dot(nt, polo), -1.0, 1.0)));
            if (abs(angA - 22.0) > 12.0) continue;
            float cort = ruido3(nt * vec3(1.0, 1.0, 0.3) + tiempo.y, 9.0, 21);
            float banda = exp(-pow((angA - 22.0 - (cort - 0.5) * 6.0) / 2.6, 2.0)) * clamp(-luz / 0.15, 0.0, 1.0) * (0.5 + cort);
            if (banda > 0.30 + bay * 0.35) g = AURORA + 1;
            if (banda > 0.70 + bay * 0.25) g = AURORA + 2;
            if (banda > 1.05 + bay * 0.15) g = AURORA + 3;
        }

        // neblina de atmósfera junto al borde
        if (luz > -0.02) {
            if (mu < 0.22 * bay) g = CIAN + 1;
            if (mu < 0.07 * bay) g = CIAN + 2;
        } else if (mu < 0.05 * bay) g = NOCHE + 3;
        img = g;
    }

    // atmósfera exterior
    float rpx = distance(pc, vec2(CX, CY));
    float rr = rpx - R;
    if (rr >= 0.0 && rr < 7.0 * K) {
        float c = sqrt(1.0 - 1.0 / (DIST * DIST));
        vec3 nb = vec3((pc.x - CX) / rpx * c, (CY - pc.y) / rpx * c, 1.0 / DIST);
        float luzB = dot(M * nb, s);
        float caida = 1.0 - rr / (7.0 * K);
        int v = -1;
        if (luzB > 0.05) {
            if (caida > bay * 1.1) v = CIAN;
            if (caida > 0.35 + bay * 0.6) v = CIAN + 1;
            if (caida > 0.78 + bay * 0.2) v = CIAN + 2;
        } else if (luzB > -0.15) {
            if (caida > bay * 1.1) v = CREPUSCULO;
            if (caida > 0.35 + bay * 0.6) v = CREPUSCULO + 2;
            if (caida > 0.78 + bay * 0.2) v = CREPUSCULO + 3;
        } else if (caida > 0.55 + bay * 0.6) v = ESPACIO + 3;
        if (v >= 0) { img = v; libre = vec3(-1.0); }
    }

    // destello del Sol cuando está bajo
    if (!dentro && solP.z > 0.5 && solP.w < 8.0) {
        float fuerza = 1.0 - abs(solP.w - 1.0) / 9.0;
        if (fuerza > 0.0) {
            ivec2 o = ivec2(ix, iy) - ivec2(int(solP.x), int(solP.y));
            int ax = abs(o.x), ay = abs(o.y);
            if (ax == 0 || ay == 0 || ax == ay) {
                int k = max(ax, ay);
                float largo = ay == 0 ? 90.0 : (ax == 0 ? 40.0 : 22.0);
                int L = int(largo * K * fuerza);
                if (k >= 3 && k < L && bay < 1.0 - float(k) / float(L)) {
                    img = float(k) < float(L) * 0.4 ? AMBAR + 3 : CREPUSCULO + 4;
                    libre = vec3(-1.0);
                }
            }
        }
    }

    // una luz de ciudad que nada ha tapado lleva su nivel en el alfa (ver brillo.frag)
    float marca = libre.x < 0.0 && img == luzCiudad ? float(luzCiudad - AMBAR) / 255.0 : 0.0;
    fragColor = vec4(libre.x >= 0.0 ? libre : PAL[img], 1.0 - marca) * qt_Opacity;
}
