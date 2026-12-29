class_name KartRamp
extends RefCounted
## What a track needs when it is driven the other way round or at night: the slope up to the back of every ramp, lanterns beside the road.

const PLANKS: Array[Color] = [Color("#e9b36b"), Color("#dca057")]
const SIDES: Array[Color] = [Color("#ff8fb0"), Color("#ffd257"), Color("#5fb8e8")]
const ARROW := Color("#fff3c4")
const ROWS := 12
const LAMPS: Array[Color] = [Color("#ffe08a"), Color("#ff9ac8"), Color("#8fe4ff"), Color("#b6ff9a")]
## Metres between two lanterns.
const GAP := 13.0

static var _films: Dictionary[String, StandardMaterial3D] = {}


static func _film(shines: bool) -> StandardMaterial3D:
	var key := "shines" if shines else "wood"
	if not _films.has(key):
		var film := StandardMaterial3D.new()
		film.vertex_color_use_as_albedo = true
		film.vertex_color_is_srgb = true
		film.cull_mode = BaseMaterial3D.CULL_DISABLED
		if shines:
			film.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		_films[key] = film
	return _films[key]


## The slope that ends at the ramp number i of a track driven backwards. Points are places in the world.
static func slope(track: KartTrack, edge: float, cut: int) -> MeshInstance3D:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	var far := track.ramp_long * track.pace(edge - 1.0, cut)
	var high := func(t: float) -> float: return track.ramp_high * pow(clampf(t, 0.0, 1.0), 1.6)
	var spot := func(t: float, side: float, up: float) -> Vector3:  # side: -1..1
		var s := edge - far * (1.0 - minf(t, 0.9999))
		return track.at(s, side * track.half_at(s, cut), cut) + Vector3.UP * up
	for i in ROWS:
		var a := float(i) / ROWS
		var b := float(i + 1) / ROWS
		var bands: Array = [[-1.0, -0.94, Color.WHITE], [-0.94, 0.94, PLANKS[i % 2]], [0.94, 1.0, Color.WHITE]]
		for band: Array in bands:
			_quad(tool, [spot.call(a, band[0], high.call(a) + 0.02), spot.call(a, band[1], high.call(a) + 0.02), spot.call(b, band[1], high.call(b) + 0.02), spot.call(b, band[0], high.call(b) + 0.02)], band[2], Vector3.UP)
		for side: float in [-1.0, 1.0]:
			for k in SIDES.size():
				var low := float(k) / SIDES.size()
				var top := float(k + 1) / SIDES.size()
				var out: Vector3 = ((spot.call(b, side, 0.0) as Vector3) - (spot.call(b, 0.0, 0.0) as Vector3)).normalized()
				_quad(tool, [spot.call(a, side, high.call(a) * low), spot.call(b, side, high.call(b) * low), spot.call(b, side, high.call(b) * top), spot.call(a, side, high.call(a) * top)], SIDES[k], out)
	for middle: float in [-0.56, 0.0, 0.56]:
		for first: float in [0.24, 0.48, 0.72]:
			for side: float in [-1.0, 1.0]:
				var points: Array = []
				for one: Array in [[0.0, 0.0], [1.0, 0.0], [1.0, 0.12], [0.0, 0.12]]:
					var t: float = first + 0.10 * (1.0 - one[0]) + one[1]
					points.append(spot.call(t, middle + side * one[0] * 0.2, high.call(t) + 0.07))
				_quad(tool, points, ARROW, Vector3.UP)
	# down again, over the ramp that belongs to the other way
	for i in ROWS:
		if cut == 0 and track.no_road(edge + 1.0):
			break
		var points: Array = []
		var down := track.ramp_long * track.pace(edge + 1.0, cut)
		for one: Array in [[i, -1.0], [i, 1.0], [i + 1, 1.0], [i + 1, -1.0]]:
			var t := float(one[0]) / ROWS
			var s := edge + 0.02 + down * t
			points.append(track.at(s, float(one[1]) * track.half_at(s, cut) * 0.985, cut) + Vector3.UP * (high.call(1.0 - t) + 0.05))
		_quad(tool, points, PLANKS[i % 2], Vector3.UP)
	# the back, where nothing holds it: over the canyon
	if cut == 0 and track.no_road(edge + 1.0):
		for k in SIDES.size():
			var way := track.way_at(edge)
			_quad(tool, [spot.call(1.0, -1.0, track.ramp_high * k / 3.0), spot.call(1.0, 1.0, track.ramp_high * k / 3.0), spot.call(1.0, 1.0, track.ramp_high * (k + 1) / 3.0), spot.call(1.0, -1.0, track.ramp_high * (k + 1) / 3.0)], SIDES[k], Vector3(way.x, 0, way.y))
	var out_ := MeshInstance3D.new()
	out_.mesh = tool.commit()
	out_.material_override = _film(false)
	return out_


static func _quad(tool: SurfaceTool, points: Array, color: Color, normal: Vector3) -> void:
	var turned: bool = (points[1] - points[0]).cross(points[2] - points[0]).dot(normal) > 0.0  # the front of a face is clockwise
	for i: int in ([0, 2, 1, 0, 3, 2] if turned else [0, 1, 2, 0, 2, 3]):
		tool.set_color(color)
		tool.set_normal(normal)
		tool.add_vertex(points[i])


## Coloured lanterns on both sides: one sees where the road goes.
static func lanterns(track: KartTrack) -> MultiMeshInstance3D:
	var places: Array[Vector3] = []
	var count := int(track.long / GAP)
	for i in count:
		var s := track.long * i / count
		if track.no_road(s):
			continue
		for side: float in [-1.0, 1.0]:
			if absf(track.room_at(s, side) - track.half_at(s)) < 0.05:  # not in the way to the shortcut
				places.append(track.at(s, side * (track.half_at(s) + 0.75)) + Vector3.UP * 1.0)
	for i in track.sides.size():
		var road := track.sides[i]
		var s := road.split + 6.0
		while s < road.join - 6.0:
			for side: float in [-1.0, 1.0]:
				places.append(track.at(s, side * (road.broad + 0.75), i + 1) + Vector3.UP * 1.0)
			s = track.go(s, GAP, i + 1)
	var ball := SphereMesh.new()
	ball.radius = 0.26
	ball.height = 0.52
	ball.radial_segments = 10
	ball.rings = 5
	var many := MultiMesh.new()
	many.transform_format = MultiMesh.TRANSFORM_3D
	many.use_colors = true
	many.mesh = ball
	many.instance_count = places.size()
	for i in places.size():
		many.set_instance_transform(i, Transform3D(Basis.IDENTITY, places[i]))
		many.set_instance_color(i, LAMPS[(i / 2) % LAMPS.size()])
	var out := MultiMeshInstance3D.new()
	out.multimesh = many
	out.material_override = _film(true)
	out.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return out


## Light of the lamps on the road in front of a kart.
static func beam() -> MeshInstance3D:
	if not _films.has("beam"):
		var film := StandardMaterial3D.new()
		film.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		film.vertex_color_use_as_albedo = true
		film.cull_mode = BaseMaterial3D.CULL_DISABLED
		film.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		film.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
		film.disable_fog = true
		_films["beam"] = film
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	var light := Color(0.42, 0.34, 0.18)
	for lamp: float in [-0.45, 0.45]:
		for i in 8:
			var a := (i / 8.0 - 0.5) * 0.62 + lamp * 0.12
			var b := ((i + 1) / 8.0 - 0.5) * 0.62 + lamp * 0.12
			var foot := Vector3(lamp, 0.10, 1.2)
			for one: Array in [[0.0, a, 1.0], [6.0, a, 0.75], [6.0, b, 0.75], [0.0, a, 1.0], [6.0, b, 0.75], [0.0, b, 1.0], [6.0, a, 0.75], [13.0, a, 0.0], [13.0, b, 0.0], [6.0, a, 0.75], [13.0, b, 0.0], [6.0, b, 0.75]]:
				tool.set_color(light * float(one[2]) * (1.0 - pow(clampf(absf(float(one[1]) - lamp * 0.12) / 0.31, 0.0, 1.0), 2.0)))
				tool.set_normal(Vector3.UP)
				tool.add_vertex(foot + Vector3(sin(one[1]), 0, cos(one[1])) * float(one[0]))
	var out := MeshInstance3D.new()
	out.mesh = tool.commit()
	out.material_override = _films["beam"]
	out.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return out
