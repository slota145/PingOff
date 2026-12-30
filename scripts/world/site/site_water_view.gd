class_name SiteWaterView
extends Node3D
## Draws the water of SiteWater: one flat sheet for every hole (the ground hides what is too wide), the jets of the fire engine and of the pumps as strings of drops,
## a rainbow over the jet, and penguins who jump into big pools.

const DROPS := 260
## A pool so big (points) and so deep gets a swimmer.
const BIG := 50
const DEEP := 0.95

var game: SiteGame
var crumbs: SiteBlocksView
var look := ShaderMaterial.new()
var _sheets: Dictionary[int, MeshInstance3D] = {}
var _shapes: Dictionary[int, int] = {}
var _swimmers: Dictionary[int, Penguin] = {}
var _drops: MultiMeshInstance3D
var _used := 0
var _time := 0.0
var _look_time := 0.0
var _rainbow: MeshInstance3D
var _shine := 0.0
var _splash := 0.0


func build(game_: SiteGame, crumbs_: SiteBlocksView, high: Texture2D) -> void:
	game = game_
	crumbs = crumbs_
	look.shader = load("res://assets/shaders/site_water.gdshader")
	look.set_shader_parameter("high", high)
	_drops = SiteModel.many(Puff.ball(Color.WHITE, 1.0), DROPS, true)
	(_drops.multimesh.mesh.surface_get_material(0) as StandardMaterial3D).vertex_color_use_as_albedo = true
	_drops.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_drops.custom_aabb = AABB(Vector3(-40, -5, -40), Vector3(80, 40, 80))
	add_child(_drops)
	_rainbow = MeshInstance3D.new()
	_rainbow.mesh = _bow()
	_rainbow.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_rainbow.hide()
	add_child(_rainbow)
	game.water.removed.connect(func(pool: SiteWater.Pool) -> void:
		if _sheets.has(pool.number):
			_sheets[pool.number].queue_free()
			_sheets.erase(pool.number)
			_shapes.erase(pool.number)
		_out(pool.number))


## The strips of the net that the hole covers, one step wider than the hole.
func _sheet(pool: SiteWater.Pool) -> ArrayMesh:
	var wide := pool.area.grow(1).intersection(Rect2i(0, 0, SiteGround.NX - 1, SiteGround.NZ - 1))
	var inside: Dictionary[int, bool] = {}
	for i in pool.cells:
		for by: int in [0, -1, -SiteGround.NX, -SiteGround.NX - 1]:
			inside[i + by] = true
	var points := PackedVector3Array()
	for z in range(wide.position.y, wide.end.y):
		var x := wide.position.x
		while x < wide.end.x:
			if not inside.has(z * SiteGround.NX + x):
				x += 1
				continue
			var from := x
			while x < wide.end.x and inside.has(z * SiteGround.NX + x):
				x += 1
			var a := SiteGround.place(from, z)
			var b := SiteGround.place(x, z + 1)
			points.append_array([Vector3(a.x, 0, a.y), Vector3(b.x, 0, a.y), Vector3(b.x, 0, b.y), Vector3(a.x, 0, a.y), Vector3(b.x, 0, b.y), Vector3(a.x, 0, b.y)])
	var normals := PackedVector3Array()
	normals.resize(points.size())
	normals.fill(Vector3.UP)
	var all := []
	all.resize(Mesh.ARRAY_MAX)
	all[Mesh.ARRAY_VERTEX] = points
	all[Mesh.ARRAY_NORMAL] = normals
	var out := ArrayMesh.new()
	out.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, all)
	return out


## Seven coloured stripes, half a circle of radius 1.
static func _bow() -> ArrayMesh:
	var colors: Array[Color] = [Color("#ff5a5a"), Color("#ff9d3c"), Color("#ffe04a"), Color("#6fdc5a"), Color("#4fc3ff"), Color("#4f7dff"), Color("#b06bff")]
	var points := PackedVector3Array()
	var paint := PackedColorArray()
	for k in colors.size():
		var r := 1.0 - k * 0.042
		for i in 24:
			var a := PI * i / 24.0
			var b := PI * (i + 1) / 24.0
			var fade := func(t: float) -> Color: return Color(colors[k], 0.62 * smoothstep(0.0, 0.5, t) * smoothstep(PI, PI - 0.5, t))
			var p := [Vector3(cos(a), sin(a), 0) * r, Vector3(cos(b), sin(b), 0) * r, Vector3(cos(b), sin(b), 0) * (r - 0.042), Vector3(cos(a), sin(a), 0) * (r - 0.042)]
			points.append_array([p[0], p[1], p[2], p[0], p[2], p[3]])
			paint.append_array([fade.call(a), fade.call(b), fade.call(b), fade.call(a), fade.call(b), fade.call(a)])
	var all := []
	all.resize(Mesh.ARRAY_MAX)
	all[Mesh.ARRAY_VERTEX] = points
	all[Mesh.ARRAY_COLOR] = paint
	var out := ArrayMesh.new()
	out.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, all)
	var skin := StandardMaterial3D.new()
	skin.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	skin.vertex_color_use_as_albedo = true
	skin.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	skin.cull_mode = BaseMaterial3D.CULL_DISABLED
	out.surface_set_material(0, skin)
	return out


func frame(delta: float) -> void:
	_time += delta
	for pool in game.water.pools:
		if _shapes.get(pool.number, -1) != pool.shape:
			_shapes[pool.number] = pool.shape
			if not _sheets.has(pool.number):
				var one := MeshInstance3D.new()
				one.material_override = look
				one.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				add_child(one)
				_sheets[pool.number] = one
			_sheets[pool.number].mesh = _sheet(pool)
		_sheets[pool.number].position.y = pool.level
		_sheets[pool.number].visible = pool.deep > 0.03
	_used = 0
	_splash -= delta
	var m := game.machine
	var splash := _splash <= 0.0
	if splash:
		_splash = 0.07
	if m.jet > 0.0:
		_stream(m.jet_way, m.mouth().distance_to(m.jet_at), m.jet, 0.17, 0.34)
		if m.jet >= 1.0 and splash:
			crumbs.dust(m.jet_at + Vector3(0, 0.3, 0), 1, 1.0, Color("#e4f7ff"), 0.5)
	for toy in game.toys.all:
		if toy.kind == "pump" and toy.flows:
			var ahead := SiteMachine.way(toy.yaw)
			var from := toy.place() + Vector3(ahead.x * 1.98, 0.36, ahead.y * 1.98)
			var to := Vector3(toy.goal.x, game.water.top(toy.goal), toy.goal.y)
			_stream(func(t: float) -> Vector3: return from.lerp(to, t) + Vector3(0, sin(t * PI) * 0.35 + (from.y - to.y) * (t - t * t) * 0.8, 0), from.distance_to(to), 1.0, 0.11, 0.17)
	_drops.multimesh.visible_instance_count = _used
	_shine = move_toward(_shine, 1.0 if m.jet >= 1.0 and m.held else 0.0, delta * (0.45 if m.jet >= 1.0 else 1.2))
	_rainbow.visible = _shine > 0.35
	if _rainbow.visible:
		var middle := m.jet_way(0.55)
		var out := smoothstep(0.35, 1.0, _shine)
		_rainbow.position = Vector3(middle.x, minf(0.0, m.high) - 0.4, middle.z)
		_rainbow.scale = Vector3(5.6, 5.6 * out, 5.6)
		_rainbow.transparency = 1.0 - out
		var camera := get_viewport().get_camera_3d()
		if camera:
			_rainbow.rotation.y = camera.global_rotation.y
	_swim(delta)


## A string of drops that runs along a way; thick at its end.
func _stream(path: Callable, long: float, part: float, thin: float, thick: float) -> void:
	var many := clampi(int(long * 5.5), 8, 110)
	for i in many:
		if _used >= DROPS:
			return
		var t := fposmod((i + _time * 16.0 * 5.5 * 0.37) / many, 1.0)
		if t > part:
			continue
		var at: Vector3 = path.call(t)
		var next: Vector3 = path.call(minf(t + 0.03, 1.03))
		var ahead := (next - at).normalized() if next.distance_to(at) > 0.001 else Vector3.DOWN
		var wide := lerpf(thin, thick, t) * (0.8 + 0.4 * absf(sin(i * 7.3)))
		at += Vector3(sin(i * 12.9), cos(i * 4.1), sin(i * 5.7)) * wide * 0.55 * t
		var aside := ahead.cross(Vector3.UP).normalized() if absf(ahead.y) < 0.98 else Vector3.RIGHT
		_drops.multimesh.set_instance_transform(_used, Transform3D(Basis(aside * wide, aside.cross(ahead) * wide, ahead * maxf(0.34, wide * 1.3)), at))
		_drops.multimesh.set_instance_color(_used, [Color("#7fd6f7"), Color("#a9e7fb"), Color("#ffffff"), Color("#58c2ef")][i % 4])
		_used += 1


# --- swimmers ---

func _swim(delta: float) -> void:
	_look_time -= delta
	if _look_time <= 0.0:
		_look_time = 1.0
		for number: int in _swimmers.keys():
			var pool := game.water._pool(number)
			if pool == null or pool.goal - game.ground.height(pool.at) < DEEP * 0.7:
				_out(number)
		if _swimmers.size() < 2 and not Save.penguins.is_empty():
			for pool in game.water.pools:
				if pool.cells.size() >= BIG and pool.deep > DEEP and not _swimmers.has(pool.number) and game.water.depth(pool.at) > DEEP * 0.9:
					_in(pool)
					break
	for number in _swimmers:
		var who := _swimmers[number]
		var pool := game.water._pool(number)
		if pool == null or who.has_meta("jumps"):
			continue
		var turn := _time * 0.35 + number
		var far := 1.5
		var goal := pool.at + Vector2(sin(turn), cos(turn)) * far
		if game.water.depth(goal) < 0.7:
			goal = pool.at + Vector2(sin(turn), cos(turn)) * 0.3
		var old := who.position
		who.position = old.lerp(Vector3(goal.x, pool.level - 0.72 + 0.07 * sin(_time * 2.2 + number), goal.y), 1.0 - exp(-1.5 * delta))
		var way := who.position - old
		if Vector2(way.x, way.z).length() > 0.002:
			who.rotation.y = lerp_angle(who.rotation.y, atan2(way.x, way.z), 1.0 - exp(-3.0 * delta))


func _in(pool: SiteWater.Pool) -> void:
	var some: Array = Save.penguins.filter(func(id: String) -> bool: return not _swimmers.values().any(func(one: Penguin) -> bool: return one.species == id))
	if some.is_empty():
		return
	var who := Penguin.new()
	who.species = some.pick_random()
	who.playful = false
	who.light = true
	who.pitch = Catalog.PITCH.get(who.species, 1.0)
	add_child(who)
	who.scale = Vector3.ONE * SiteView.size_of(who.species) * 1.15
	_swimmers[pool.number] = who
	var turn := randf() * TAU
	var from := pool.at + Vector2(sin(turn), cos(turn)) * 5.5
	var start := Vector3(from.x, maxf(0.0, game.ground.height(from)), from.y)
	var goal := Vector3(pool.at.x, pool.level - 0.72, pool.at.y)
	who.position = start
	who.rotation.y = turn + PI
	who.set_meta("jumps", true)
	Puff.burst(self, start + Vector3(0, 0.6, 0), 14, 80.0, 4.0, Color.WHITE, 0.12)
	var number := pool.number
	var tween := who.create_tween()
	tween.tween_interval(0.5)
	tween.tween_callback(func() -> void: Sounds.play(self, "quack_1", -10.0, Catalog.PITCH.get(who.species, 1.0)))
	tween.tween_method(func(t: float) -> void: who.position = start.lerp(goal, t) + Vector3(0, sin(t * PI) * 2.8, 0), 0.0, 1.0, 0.75)
	tween.tween_callback(func() -> void:
		who.remove_meta("jumps")
		if game.water._pool(number):
			splash(who.position + Vector3(0, 0.8, 0), 1.0))


func _out(number: int) -> void:
	if not _swimmers.has(number):
		return
	var who := _swimmers[number]
	_swimmers.erase(number)
	Puff.burst(self, who.position + Vector3(0, 0.8, 0), 16, 100.0, 5.0, Color("#c9f3ff"), 0.12)
	who.queue_free()


func splash(at: Vector3, how: float) -> void:
	Sounds.play(self, "splash", lerpf(-16.0, -6.0, how), randf_range(0.9, 1.2))
	Puff.burst(self, at, int(8 + 16 * how), 50.0, 3.0 + 3.0 * how, Color("#c9f3ff"), 0.12)
