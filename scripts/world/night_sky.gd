class_name NightSky
extends RefCounted
## Stars and a round moon as one cheap mesh, for every scene that can be dark.


## moon = where it hangs, far = how far the stars are (nearer than the end of the camera), size = of the moon.
static func make(moon: Vector3, far := 480.0, size := 1.0) -> MeshInstance3D:
	var luck := RandomNumberGenerator.new()
	luck.seed = 7
	var scale := far / 480.0
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in 240:
		var way := Vector3.UP.rotated(Vector3.RIGHT, luck.randf_range(0.2, 1.42)).rotated(Vector3.UP, luck.randf() * TAU)
		var side := way.cross(Vector3.UP).normalized()
		var up := side.cross(way)
		var big := luck.randf_range(0.7, 1.9) if i % 9 else 3.2
		var color := Color("#fff6cf").lerp(Color("#bfe0ff"), luck.randf())
		for k: int in [0, 1, 2, 0, 2, 3, 4, 5, 6, 4, 6, 7]:  # two thin diamonds, crossed
			var a := k % 4 * PI / 2
			var out := 1.0 if (k % 2 == 0) == (k < 4) else 0.28
			tool.set_color(color)
			tool.add_vertex((way * 480.0 + (side * cos(a) + up * sin(a)) * big * out) * scale)
	moon = moon.normalized()
	var right := moon.cross(Vector3.UP).normalized()
	var top := right.cross(moon)
	for layer: Array in [[31.0, Color("#6f86d8"), 0.0, 0.0], [25.0, Color("#fff2c0"), 0.0, 1.0], [5.0, Color("#eed99a"), 9.0, 2.0], [3.5, Color("#eed99a"), -10.0, 2.0]]:
		for i in 28:
			for one: float in [-1.0, float(i), float(i + 1)]:
				var off := Vector2(layer[2], float(layer[2]) * 0.6) + (Vector2.ZERO if one < 0.0 else Vector2.from_angle(one * TAU / 28) * float(layer[0]))
				off *= size
				tool.set_color(layer[1])
				tool.add_vertex((moon * (470.0 - float(layer[3]) * 2.0) + right * off.x + top * off.y) * scale)
	var node := MeshInstance3D.new()
	node.mesh = tool.commit()
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var film := StandardMaterial3D.new()
	film.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	film.vertex_color_use_as_albedo = true
	film.vertex_color_is_srgb = true
	film.cull_mode = BaseMaterial3D.CULL_DISABLED
	film.disable_fog = true
	node.material_override = film
	return node
