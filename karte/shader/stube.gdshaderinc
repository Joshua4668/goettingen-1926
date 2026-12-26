// Blick in ein Wohnzimmer, eingebunden mitten in fragment() von fenster.gdshader und scheibe.gdshader
		// Haus mit eigenem Geschmack: die meisten Fenster gleich, einige anders, manche ohne Gardine
		float hs = h1(hausnr * 0.137 + 0.31);
		vec2 dx = dFdx(UV);
		vec2 dy = dFdy(UV);
		float m = masse.y / max(masse.x, 0.2);
		float z3 = h1(z1 * 5.3 + z2 * 3.1);
		float z4 = h1(z2 * 8.7 + z1 * 2.9);
		c = mix(vec3(0.080, 0.066, 0.075), vec3(0.17, 0.165, 0.19), u.y) * (0.85 + 0.4 * pinsel);
		an = step(z2, 0.36);
		float glut = an * abend;
		// Stube am Abend: warme Wand, heller um die Lampe, unten dunkler
		vec2 lampe = z3 < 0.5 ? vec2(0.5, 0.80) : vec2(0.34 + 0.32 * z4, 0.42);
		float r = length((u - lampe) * vec2(1.0, m) * 1.15);
		vec3 innen = mix(vec3(0.92, 0.52, 0.19), vec3(0.42, 0.155, 0.042), smoothstep(0.05, 0.95, r)) * (0.72 + 0.3 * pinsel);
		innen *= hs > 0.7 ? vec3(0.92, 1.18, 1.9) : vec3(1.0);   // Petroleum oder schon elektrisches Licht
		c = mix(c, innen, glut);
		vec2 v = vec2(UV.x, UV.y);
		if (z3 < 0.5) {   // Hängelampe
			vec4 t = feld(13.0, vec2((v.x - 0.5) / 0.52 + 0.5, v.y * m / 0.52 + 0.12), dx / 0.52, dy * m / 0.52);
			c = mix(c, t.rgb * mix(0.22, 1.15, glut), t.a);
		} else if (z3 < 0.78) {   // Tischlampe
			vec4 t = feld(12.0, vec2((v.x - lampe.x) / 0.50 + 0.5, (v.y - 1.0) * m / 0.50 + 1.0), dx / 0.50, dy * m / 0.50);
			c = mix(c, t.rgb * mix(0.25, 1.30, glut), t.a);
		}
		if (z4 > 0.72 && glut > 0.01) {   // Schattenriss: Leserin oder Standuhr mit Sessel
			float seite = z4 > 0.86 ? 14.0 : 15.0;
			vec4 t = feld(seite, vec2((v.x - 0.5) / 0.80 + 0.5, (v.y - 1.0) * m / 0.80 + 1.0), dx / 0.80, dy * m / 0.80);
			c = mix(c, vec3(0.17, 0.065, 0.025), t.a * 0.88 * glut);
		}
		if (gardinen) {
			float art_g = z1 < 0.80 ? floor(hs * 8.0) : floor(h1(z1 * 13.7) * 8.0);
			if (z1 > 0.12) {
				vec4 t = feld(art_g, v, dx, dy);
				vec3 tuch = t.rgb * mix(0.42, 0.66, u.y);
				// abends leuchtet der Stoff durch
				tuch = mix(tuch, t.rgb * vec3(0.86, 0.45, 0.17) * (0.50 + 0.55 * smoothstep(0.9, 0.1, r)), glut);
				c = mix(c, tuch, t.a * 0.97);
			}
			if (z4 < 0.30) {   // Fensterbank
				float ding = z4 < 0.13 ? 8.0 : z4 < 0.24 ? 9.0 : z4 < 0.27 ? 11.0 : 10.0;
				float gr = 0.54;
				float px = 0.30 + 0.40 * h1(z4 * 31.0);
				vec4 t = feld(ding, vec2((v.x - px) / gr + 0.5, (v.y - 0.985) * m / gr + 1.0), dx / gr, dy * m / gr);
				c = mix(c, t.rgb * mix(0.62, 0.38, abend) * mix(vec3(1.0), vec3(1.0, 0.62, 0.36), glut), t.a);
			}
		}
