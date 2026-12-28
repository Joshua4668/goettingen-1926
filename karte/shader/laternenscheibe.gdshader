// Die vordere Scheibe einer Laterne: Man sieht hindurch, nur die gemalten Schlieren und ein Schimmer am Rand kommen dazu
shader_type spatial;
render_mode blend_add, cull_back, depth_draw_never, unshaded, shadows_disabled;

uniform sampler2D bild : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform float an = 0.0;

void fragment() {
	vec3 b = texture(bild, UV).rgb;
	float rand = pow(1.0 - clamp(dot(normalize(NORMAL), normalize(VIEW)), 0.0, 1.0), 3.0);
	ALBEDO = b * mix(vec3(0.22, 0.24, 0.27), vec3(0.75, 0.42, 0.14), an) + rand * mix(vec3(0.20, 0.24, 0.28), vec3(0.16, 0.08, 0.02), an);
}
