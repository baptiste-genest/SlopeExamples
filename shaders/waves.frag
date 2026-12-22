// There is no #version line, so slope adds its prelude before the code, with
// iResolution, iTime, iHovered, fragColor and the TimeObject of the deck.
#include <colormap.glsl>

// their values come from the snippet sections with the same name, written
// without a type in deck.yaml
uniform vec2 src_a;
uniform vec2 src_b;

// declared with a type in deck.yaml, so each one has a slider in the Tuner
uniform float freq;
uniform float falloff;
uniform float amplitude;
uniform vec4  tint;   // declared as `color` in the deck, so it has a color picker

// `view:` in deck.yaml gives the part of the plane that this shader draws.
// iWorld() is the point at the fragment, and the sources use the same space.
float ripple(vec2 p, vec2 s)
{
    float d = length(p - s);
    return sin(freq * d - from_begin * 1.6) / (1.0 + falloff * d * d);
}

void main()
{
    vec2 p = iWorld();

    float v = ripple(p, src_a) + ripple(p, src_b);

    // sinceKeyframe takes the keyframe name from the deck. It goes from 0 to 1
    // during the transition to that frame, then stays at 1. from_action would
    // start again at each step.
    float lines = sinceKeyframe("contours");
    v += lines * 0.30 * sin(16.0 * v);

    vec3 col = plasma(signedRemap(v, amplitude)) * tint.rgb;

    // the deck puts a label on each of these with `follow:`
    col = mix(col, vec3(1.0), smoothstep(0.05, 0.035, length(p - src_a)));
    col = mix(col, vec3(1.0), smoothstep(0.05, 0.035, length(p - src_b)));

    // iHovered is 1 while the cursor is over the rect
    col += 0.05 * iHovered;

    // the deck fades the whole primitive, so this shader draws without alpha
    fragColor = vec4(col, 1.0);
}
