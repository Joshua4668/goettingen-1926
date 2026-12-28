// Blick in ein Wohnzimmer, eingebunden mitten in fragment() von fenster.gdshader und scheibe.gdshader
		// Haus mit eigenem Geschmack: die meisten Fenster gleich, einige anders, manche ohne Gardine
		float hs = h1(hausnr * 0.137 + 0.31);
		float m = echt.y / echt.x;
		float z3 = h1(z1 * 5.3 + z2 * 3.1);
		float z4 = h1(z2 * 8.7 + z1 * 2.9);
		c = mix(vec3(0.080, 0.066, 0.075), vec3(0.17, 0.165, 0.19), clamp(u.y, 0.0, 1.0)) * (0.85 + 0.4 * pinsel);
		an = step(z2, 0.36);
		float glut = an * abend;
		// Stube am Abend: warme Wand, heller um die Lampe, unten dunkler
		vec2 lampe = z3 < 0.5 ? vec2(0.5, 0.80) : vec2(0.34 + 0.32 * z4, 0.42);
		float r = length((u - lampe) * vec2(1.0, m) * 1.15);
		vec3 innen = mix(vec3(0.92, 0.52, 0.19), vec3(0.42, 0.155, 0.042), smoothstep(0.05, 0.95, r)) * (0.72 + 0.3 * pinsel);
		innen *= hs > 0.7 ? vec3(0.92, 1.18, 1.9) : vec3(1.0);   // Petroleum oder schon elektrisches Licht
		c = mix(c, innen, glut);
		// Alle Dinge sind im Verhältnis zur Scheibe gemalt, werden in breiten Fenstern aber nicht größer als in Wirklichkeit
		vec2 g = vec2(1.0, m);
		if (!wohnung) {
			// nur dunkles Glas, abends mit Licht dahinter
		} else if (z3 < 0.5) {   // Hängelampe
			float gr = min(0.52, 0.72 / echt.x);
			vec4 t = feld(13.0, vec2((v.x - 0.5) / gr + 0.5, v.y * m / gr + 0.12), dx * g / gr, dy * g / gr);
			c = mix(c, t.rgb * mix(0.22, 1.15, glut), t.a);
		} else if (z3 < 0.78) {   // Tischlampe
			float gr = min(0.50, 0.68 / echt.x);
			vec4 t = feld(12.0, vec2((v.x - lampe.x) / gr + 0.5, (v.y - 1.0) * m / gr + 1.0), dx * g / gr, dy * g / gr);
			c = mix(c, t.rgb * mix(0.25, 1.30, glut), t.a);
		}
		if (wohnung && z4 > 0.72 && glut > 0.01) {   // Schattenriss: Leserin oder Standuhr mit Sessel
			float seite = z4 > 0.86 ? 14.0 : 15.0;
			float gr = min(0.80, 1.20 / echt.x);
			vec4 t = feld(seite, vec2((v.x - 0.5) / gr + 0.5, (v.y - 1.0) * m / gr + 1.0), dx * g / gr, dy * g / gr);
			c = mix(c, vec3(0.17, 0.065, 0.025), t.a * 0.88 * glut);
		}
		if (gardinen) {
			float art_g = z1 < 0.80 ? floor(hs * 8.0) : floor(h1(z1 * 13.7) * 8.0);
			if (z1 > 0.12) {
				// In schmalen Fenstern fällt die Mitte weg, sonst wären die Gardinen gequetscht
				float sch = min(1.0, 2.1 / m);
				vec4 t = feld(art_g, vec2(v.x < 0.5 ? v.x * sch : 1.0 - (1.0 - v.x) * sch, v.y), dx * vec2(sch, 1.0), dy * vec2(sch, 1.0));
				vec3 tuch = t.rgb * mix(0.42, 0.66, u.y);
				// abends leuchtet der Stoff durch
				tuch = mix(tuch, t.rgb * vec3(0.86, 0.45, 0.17) * (0.50 + 0.55 * smoothstep(0.9, 0.1, r)), glut);
				c = mix(c, tuch, t.a * 0.97);
			}
			if (z4 < 0.30) {   // Fensterbank
				float ding = z4 < 0.13 ? 8.0 : z4 < 0.24 ? 9.0 : z4 < 0.27 ? 11.0 : 10.0;
				float gr = min(0.54, 0.62 / echt.x);
				float px = 0.30 + 0.40 * h1(z4 * 31.0);
				vec4 t = feld(ding, vec2((v.x - px) / gr + 0.5, (v.y - 0.985) * m / gr + 1.0), dx * g / gr, dy * g / gr);
				c = mix(c, t.rgb * mix(0.62, 0.38, abend) * mix(vec3(1.0), vec3(1.0, 0.62, 0.36), glut), t.a);
			}
		}
