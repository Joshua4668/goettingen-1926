extends RefCounted
# Setzt die neuen Oberflächen aus texturen_neu nur in der laufenden Szene ein. Genutzt von probe.gd und probe_pflanzen.gd.

static func _bild(p: String, normal: bool) -> ImageTexture:
	var i := Image.load_from_file(p)
	i.generate_mipmaps(normal)
	i.compress(Image.COMPRESS_BPTC if not normal else Image.COMPRESS_S3TC, Image.COMPRESS_SOURCE_GENERIC)
	return ImageTexture.create_from_image(i)

static func anwenden(t: String) -> void:
	var mat = load("res://karte/skripte/materialien.gd")
	for n in ["putz", "bruchstein", "ziegel", "backstein", "sandstein", "klinker", "schiefer"]:
		var m: ShaderMaterial = mat.hol(n)
		m.set_shader_parameter("farbe", _bild(t + "/" + n + ".png", false))
		m.set_shader_parameter("normale", _bild(t + "/" + n + "_n.png", true))
		m.set_shader_parameter("ruhe", 0.0)
	var b: ShaderMaterial = mat.hol("boden")
	var s := Shader.new()
	var c: String = b.shader.code.replace("max(ru, 0.62)", "max(ru, 0.2)").replace("mix(0.62, 0.18,", "mix(0.12, 0.0,")
	var i0 := c.find("vec3 c = ruhig(pflaster")
	var i1 := c.find("c = mix(c, texture(asphalt")
	assert(i0 > 0 and i1 > i0)
	s.code = c.substr(0, i0) + """
	vec2 u1 = q / 2.4;
	vec2 u2 = vec2(0.37, 0.21) - u1;
	float dr = smoothstep(0.2279, 0.2436, textureLod(gras, p / 31.0, 4.0).g);
	float mo = smoothstep(0.2414, 0.2824
, textureLod(gras, p / 47.0 + 0.3, 3.0).g);
	vec3 c = mix(mix(texture(reihen, u1).rgb, texture(bogen, u1).rgb, mo), mix(texture(reihen, u2).rgb, texture(bogen, u2).rgb, mo), dr);
	vec3 n1 = texture(reihen_n, u1).rgb;
	vec3 n2 = texture(reihen_n, u2).rgb;
	n2.xy = 1.0 - n2.xy;
	vec3 n = mix(n1, n2, dr);
	""" + c.substr(i1).replace("texture(kies, p / 1.9)", "mix(texture(kies, p / 1.05), texture(kies, mat2(vec2(0.34, 0.94), vec2(-0.94, 0.34)) * p / 1.05 + 0.3), dr)").replace("texture(kies_n, p / 1.9)", "texture(kies_n, p / 1.05)").replace("texture(gras, p / 3.1).rgb", "mix(texture(rasen, p / 3.1), texture(rasen, mat2(vec2(0.79, 0.61), vec2(-0.61, 0.79)) * p / 2.7 + 0.4), dr).rgb").replace("texture(asphalt, p / 7.0)", "mix(texture(asphalt, p / 3.4), texture(asphalt, mat2(vec2(0.79, 0.61), vec2(-0.61, 0.79)) * p / 2.9 + 0.6), dr)").replace("texture(asphalt_n, p / 7.0)", "texture(asphalt_n, p / 3.4)")
	s.code = s.code.replace("varying vec3 welt;", "uniform sampler2D rasen : source_color, filter_linear_mipmap_anisotropic, repeat_enable;\nvarying vec3 welt;")
	var werte := {}
	for p in ["gras"]:
		werte[p] = b.get_shader_parameter(p)
	b.shader = s
	for p in werte:
		b.set_shader_parameter(p, werte[p])
	for p in [["reihen", "pflaster"], ["bogen", "pflaster_moos"], ["platten", "platten"], ["kies", "kies"], ["rasen", "rasen"], ["asphalt", "asphalt"]]:
		b.set_shader_parameter(p[0], _bild(t + "/" + p[1] + ".png", false))
		b.set_shader_parameter(p[0] + "_n", _bild(t + "/" + p[1] + "_n.png", true))
	for n in ["holz", "stein"]:
		var f := _bild(t + "/" + n + ".png", false)
		var m: StandardMaterial3D = mat.hol(n)
		m.albedo_texture = f
		m.normal_texture = _bild(t + "/" + n + "_n.png", true)
		mat.hol("balken_" + n).set_shader_parameter("farbe", f)
	mat.hol("pholz").set_shader_parameter("farbe", mat.hol("holz").albedo_texture)
	for n in ["innenwand", "dielen"]:
		mat.hol(n).set_shader_parameter("holz", mat.hol("holz").albedo_texture)
	# Platten sind auch die Stufen und Säulen am Brunnen
	var pl: StandardMaterial3D = mat.hol("platten")
	pl.albedo_texture = b.get_shader_parameter("platten")
	pl.normal_texture = b.get_shader_parameter("platten_n")
	for q in [["stoff", ["stoff", "stoffhell"]], ["metall", ["metall", "bronze"]]]:
		var f := _bild(t + "/" + q[0] + ".png", false)
		var fn := _bild(t + "/" + q[0] + "_n.png", true)
		for n in q[1]:
			mat.hol(n).albedo_texture = f
			mat.hol(n).normal_texture = fn
		mat.hol("tuch" if q[0] == "stoff" else "pmetall").set_shader_parameter("farbe", f)
