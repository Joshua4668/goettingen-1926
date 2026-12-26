// Schaufenster, eingebunden mitten in fragment() von fenster.gdshader und scheibe.gdshader
		// Laden: warmer Raum hinter der Scheibe, vorn Waren auf der Auslage, dahinter ein Regal
		float wa = floor(art_ware * 32.0 + 0.5);
		int ia = int(clamp(wa, 0.0, 25.0));
		vec2 ub = u + blick * 0.85;
		// Rückwand der Auslage aus gestrichenen Brettern, in jedem Laden anders. Darüber sieht man ins dunkle Geschäft
		float tonwahl = h1(wa * 3.7 + 0.9);
		vec3 ton = tonwahl < 0.28 ? vec3(0.095, 0.150, 0.115) : tonwahl < 0.52 ? vec3(0.200, 0.062, 0.052) : tonwahl < 0.78 ? vec3(0.215, 0.130, 0.072) : vec3(0.110, 0.140, 0.175);
		float fuge = smoothstep(0.40, 0.49, abs(fract(ub.x * masse.x / 0.24) - 0.5));
		vec3 wand = ton * (0.72 + 0.5 * pinsel) * (0.70 + 0.55 * ub.y) * (1.0 - 0.45 * fuge);
		vec3 raum = mix(vec3(0.050, 0.040, 0.042), vec3(0.125, 0.092, 0.070), smoothstep(0.62, 1.0, ub.y)) * (0.8 + 0.4 * pinsel);
		c = mix(wand, raum, smoothstep(0.660, 0.668, ub.y));
		c = mix(c, vec3(0.46, 0.33, 0.15), smoothstep(0.014, 0.008, abs(ub.y - 0.672)));   // Messingstange
		an = 1.0;
		c *= 1.0 - 0.40 * smoothstep(0.25, 0.62, abs(ub.x - 0.5));
		c = mix(c, c * vec3(1.45, 0.98, 0.50) + vec3(0.085, 0.040, 0.011) * (0.45 + 0.75 * ub.y), 0.85 * abend);
		for (int r = 1; r >= 0; r--) {
			float tief = (r == 0 ? 0.16 : 0.55) * (FRONT_FACING ? 1.0 : -1.0);
			vec2 v = u + blick * tief;
			float y0 = r == 0 ? 0.045 : 0.50;
			float gr = r == 0 ? 0.66 : 0.46;   // Größe einer Ware in Metern
			float meter = max(masse.x, 0.5);
			float n = max(floor(meter / (gr * (r == 0 ? 0.98 : 1.10))), 1.0);
			float brett = step(y0 - 0.030, v.y) * step(v.y, y0);
			c = mix(c, vec3(0.30, 0.175, 0.095) * (r == 0 ? 1.0 : 0.75) * mix(vec3(1.0), licht * 1.25, abend), brett);
			float x = v.x * n;
			float i = floor(x);
			float a1 = h1(i + z1 * 71.0 + float(r) * 13.0 + 3.0);
			float a2 = h1(i * 1.7 + z2 * 53.0 + float(r) * 5.0 + 1.0);
			int feld = WAREN[ia][int(a1 * 3.999)];
			vec2 l = vec2((fract(x) - 0.5) * meter / n / gr + 0.5 + (a2 - 0.5) * 0.12, (v.y - y0) * masse.y / gr + FUSS[feld] - 0.004);
			if (a2 > 0.55 && feld != 5 && feld != 7 && feld != 23) { l.x = 1.0 - l.x; }
			vec2 g = vec2(float(feld % 4 + (feld / 16) * 4), float((feld % 16) / 4));
			vec2 ab = vec2(meter / gr, -masse.y / gr) * vec2(0.125, 0.25);
			vec4 w = textureGrad(waren, (g + vec2(l.x, 1.0 - l.y)) * vec2(0.125, 0.25), dFdx(UV) * ab, dFdy(UV) * ab);
			float da = w.a * step(0.0, l.x) * step(l.x, 1.0) * step(0.02, l.y) * step(l.y, 1.0) * step(0.0, i) * step(i, n - 1.0) * step(r == 0 ? 0.10 : 0.16, a2);
			// weicher Schatten auf dem Brett und an der Rückwand
			c *= 1.0 - 0.45 * smoothstep(0.42, 0.10, abs(l.x - 0.5)) * smoothstep(0.24, 0.07, abs(l.y - 0.10)) * step(0.0, i) * step(i, n - 1.0);
			c = mix(c, w.rgb * (r == 0 ? 1.0 : 0.62) * mix(vec3(0.92, 0.86, 0.76), vec3(0.74, 0.50, 0.27), abend), da);
			if (r == 0) { vorn = vec4(c, max(da, brett)); }
		}
