#version 440
// GENERADO por fondo/construir.py
layout(location = 0) in vec4 qt_Vertex;
layout(location = 1) in vec2 qt_MultiTexCoord0;
layout(location = 0) out vec2 qt_TexCoord0;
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
void main() {
    qt_TexCoord0 = qt_MultiTexCoord0;
    gl_Position = qt_Matrix * qt_Vertex;
}
