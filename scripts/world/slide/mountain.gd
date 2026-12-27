extends SlideWoods
## Sunny mountains with a winter festival (docs/references/race_scene.jpg); in later rounds of the endless slide the sun goes down.

const WONDERS: Array[String] = ["hut", "bridge", "hares", "lift"]
const FANS: Array[String] = ["FanA", "FanB"]

## What comes next to look at, and where.
var _bag: Array[String] = []
var _wonder_at := 34.0
var _bunting_at := 8.0


func _init() -> void:
	moods = [
		[Color(0.20, 0.55, 0.92), Color(0.76, 0.91, 1.00), Color(1.00, 0.95, 0.86), 0.80, Color(0.62, 0.78, 1.00)],
		[Color(0.36, 0.58, 0.90), Color(1.00, 0.84, 0.64), Color(1.00, 0.84, 0.62), 0.78, Color(0.74, 0.79, 1.00)],
		[Color(0.36, 0.32, 0.72), Color(1.00, 0.62, 0.68), Color(1.00, 0.70, 0.66), 0.66, Color(0.76, 0.66, 0.96)],
	]
	bed = Color("#a2d8f3")
	wall = Color("#74bbe2")


func dress_up() -> void:
	SlidePaint.dress(_models, ["FanA", "FanB", "Hare"], ["Bunting"], ["Range", "Cloud"])


func scenery(track: SlideTrack, from: float, to: float) -> void:
	_forget(from)
	_wonders(track, from, to)
	_spectators(track, to)
	_buntings(track, from, to)
	_woods(track, from, to)
	_hills(track, from, to)


## The fence with the friends, and behind them a crowd that jumps for joy.
func _spectators(track: SlideTrack, to: float) -> void:
	var last := float(track.seats.back().s) if not track.seats.is_empty() else -INF
	audience(track, to - SlideTrack.SCENE, to)
	var crowd: Array[Array] = [[], []]
	var end := -INF
	for seat in track.seats:
		var s: float = seat.s
		if s <= last:
			continue
		_taken.append(Vector3(s, seat.u, 0.8))
		if s < end:
			continue
		end = s + 9.0
		var way := signf(seat.u)
		for i in track.random.randi_range(3, 5):
			var at := s + track.random.randf_range(-2.0, 6.0)
			var u := way * (track.half_at(at) + track.random.randf_range(4.0, 5.2))
			if _free(at, u, 0.55):
				_taken.append(Vector3(at, u, 0.55))
				# they look at the way, a bit towards the coming penguin
				crowd[track.random.randi_range(0, 1)].append(track.beside(at, u, track.random.randf_range(0.85, 1.2), -way * track.random.randf_range(0.5, 1.1)))
	for i in FANS.size():
		var all: Array[Transform3D] = []
		all.assign(crowd[i])
		_near(track.plant(mesh(FANS[i]), all, to + 12.0), 95.0)


## Long lines of flags between high posts, now on one side, now on the other, sometimes across the way.
func _buntings(track: SlideTrack, from: float, to: float) -> void:
	var poles: Array[Transform3D] = []
	var lines: Array[Transform3D] = []
	_bunting_at = maxf(_bunting_at, from + 3.0 if from > 0.0 else 8.0)  # the penguin was in other climates meanwhile
	while _bunting_at < to:
		var s := _bunting_at
		var across := s > 30.0 and track.random.randf() < 0.3 and track.border(s) - s > 14.0
		if across:
			if _free(s, 0.0, 5.0):
				var ends: Array[Vector3] = []
				for way: float in [-1.0, 1.0]:
					var pole := track.beside(s, way * (track.half_at(s) + 1.5), 1.32, 0.0)
					poles.append(pole)
					ends.append(pole * Vector3(0, 3.42, 0))
				lines.append(SlidePaint.line(ends[0], ends[1]))
			_bunting_at += track.random.randf_range(20.0, 30.0)
			continue
		var side := -1.0 if track.random.randf() < 0.5 else 1.0
		var before := Vector3.INF
		for i in track.random.randi_range(3, 5):
			var at := s + i * 7.6
			var u := side * (track.half_at(at) + 5.6)
			if not _free(at, u, 0.4):
				before = Vector3.INF
				continue
			_taken.append(Vector3(at, u, 0.9))
			var pole := track.beside(at, u, 1.05, 0.0)
			poles.append(pole)
			var top := pole * Vector3(0, 3.4, 0)
			if before != Vector3.INF:
				lines.append(SlidePaint.line(before, top))
			before = top
			_bunting_at = at
		_bunting_at += track.random.randf_range(16.0, 30.0)
	_near(track.plant(mesh("Pole"), poles, _bunting_at + 10.0), 130.0)
	_airy(track.plant(mesh("Bunting"), lines, _bunting_at + 10.0))


# --- something to look at every now and then ---

func _wonders(track: SlideTrack, from: float, to: float) -> void:
	while _wonder_at < to:
		var s := maxf(_wonder_at, from)
		_wonder_at = s + track.random.randf_range(48.0, 68.0)
		if track.border(s) - s < 16.0 or (s > SlideTrack.START + 60.0 and s - track.border(s) + SlideTrack.LEVEL < 14.0):
			_wonder_at = s + 18.0
			continue
		if _bag.is_empty():
			_bag = WONDERS.duplicate()
		match _bag.pop_front():
			"hut":
				_hut(track, s)
			"bridge":
				_bridge(track, s)
			"hares":
				_hares(track, s)
			"lift":
				_lift(track, s)


func _hut(track: SlideTrack, s: float) -> void:
	var way := -1.0 if track.random.randf() < 0.5 else 1.0
	var u := way * (track.half_at(s) + 7.4)
	_taken.append(Vector3(s, u, 3.6))
	var node := _one(track, "Hut", track.beside(s, u, 1.05, -way * 0.55), s + 8.0)
	SlidePaint.smoke(node, Vector3(1.15, 4.7, -0.5))


func _bridge(track: SlideTrack, s: float) -> void:
	var wide := (track.half_at(s) + 3.0) / 5.6
	for way: float in [-1.0, 1.0]:
		_taken.append(Vector3(s, way * 8.4 * wide, 4.2))
		_taken.append(Vector3(s, way * 5.6 * wide, 2.4))
	_taken.append(Vector3(s, 0.0, 6.0))
	var where := Transform3D(Basis(Vector3.UP, -track.heading(s)) * Basis.from_scale(Vector3(wide, 1.0, 1.0)), track.place(s, 0.0, 0.0))
	_one(track, "Bridge", where, s + 8.0)
	var crowd: Array[Transform3D] = []
	for x: float in [-2.4, 0.3, 2.1]:
		var on := where * Vector3(x, 5.46 - 1.35 * pow(x / 6.4, 2.0), 0.15)
		crowd.append(Transform3D(Basis(Vector3.UP, -track.heading(s)).scaled(Vector3.ONE * 1.15), on))
	track.plant(mesh("FanA"), crowd, s + 8.0)


func _hares(track: SlideTrack, s: float) -> void:
	var way := -1.0 if track.random.randf() < 0.5 else 1.0
	var all: Array[Transform3D] = []
	for i in 4:
		var at := s + i * 1.5
		var u := way * (track.half_at(at) + 1.9 + 1.3 * (i % 2))
		_taken.append(Vector3(at, u, 0.8))
		all.append(track.beside(at, u, track.random.randf_range(0.9, 1.35), -way * track.random.randf_range(0.3, 1.0)))
	_near(track.plant(mesh("Hare"), all, s + 12.0), 90.0)


## Cabins with penguins float over the way.
func _lift(track: SlideTrack, s: float) -> void:
	var wide := (track.half_at(s) + 9.4) / 12.0
	for way: float in [-1.0, 1.0]:
		_taken.append(Vector3(s, way * 12.0 * wide, 2.0))
	var where := Transform3D(Basis(Vector3.UP, -track.heading(s)), track.place(s, 0.0, 0.0))
	var node := _one(track, "Lift", where * Transform3D(Basis.from_scale(Vector3(wide, 1.0, 1.0)), Vector3.ZERO), s + 8.0)
	node.visibility_range_end = 160.0
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	for i in 2:
		var cabin := _one(track, ["CabinA", "CabinB"][i], where, s + 8.0)
		cabin.visibility_range_end = 120.0
		var row := 1.3 if i == 0 else -1.3
		var way := 1.0 if i == 0 else -1.0
		var begin := track.random.randf_range(0.2, 0.5)
		var ride := cabin.create_tween().set_loops()
		ride.tween_method(func(t: float) -> void:
			var x := lerpf(-24.0, 24.0, fposmod(t + begin, 1.0)) * way * wide
			cabin.transform = where * Transform3D(Basis(Vector3.BACK, 0.07 * sin(t * 40.0)), Vector3(x, 8.6 + 0.5 * pow(x / (12.0 * wide), 2.0), row)), 0.0, 1.0, 15.0)


# --- the horizon ---

func around() -> Node3D:
	if not has("Range"):
		return null
	var node := Node3D.new()
	var sun := SlidePaint.far(SlidePaint.halo(92.0, PackedColorArray([Color(1, 0.98, 0.88, 1), Color(1, 0.97, 0.84, 1), Color(1, 0.94, 0.75, 0.42), Color(1, 0.92, 0.7, 0.0)]),
		PackedFloat32Array([0.0, 0.17, 0.215, 1.0])))
	sun.name = "Sun"
	sun.position = Vector3(-86, 48, -218)
	node.add_child(sun)
	var peaks := SlidePaint.far(mesh("Range"))
	peaks.name = "Range"
	node.add_child(peaks)
	var clouds := Node3D.new()
	clouds.name = "Clouds"
	node.add_child(clouds)
	for spot: Array in [[-68, 40, 1.2], [-43, 47, 0.8], [-6, 36, 1.0], [22, 46, 0.85], [49, 41, 1.3], [84, 44, 1.1]]:
		var cloud := SlidePaint.far(mesh("Cloud"))
		var a := deg_to_rad(spot[0])
		cloud.position = Vector3(196.0 * sin(a), spot[1], -196.0 * cos(a))
		cloud.rotation.y = -a
		cloud.scale = Vector3.ONE * float(spot[2])
		clouds.add_child(cloud)
	return node


func breathe(node: Node3D, part: float, time: float) -> void:
	var peaks := node.get_node("Range") as MeshInstance3D
	SlidePaint.tune(node, peaks.mesh.surface_get_material(0) as ShaderMaterial)
	# they grow out of the horizon when the penguin comes, and sink when it leaves
	var gone := 1.0 - smoothstep(0.0, 1.0, part)
	peaks.position.y = -62.0 * gone
	var clouds := node.get_node("Clouds") as Node3D
	clouds.rotation.y = 0.12 * sin(time * 0.02)
	clouds.position.y = 90.0 * gone
	var climate := node.get_parent() as SlideClimate
	var warm := climate.sun.light_color if climate and climate.sun else Color.WHITE
	((node.get_node("Sun") as MeshInstance3D).mesh as QuadMesh).material.set("albedo_color", Color(warm * warm, 1.0 - gone))
