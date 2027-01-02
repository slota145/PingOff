class_name HeroMightView
extends Node3D
## The picture and the sounds of charged powers (hero_might.gd): the glow that grows round the hero, the comet, the net, lightning out of the sky, the icy breath and the
## stream of water, and the blow in which all of it ends.

const SPARKS := 22
const GOLD := Color("#ffd23c")

var view: HeroView
var _aura: MeshInstance3D
var _look: ShaderMaterial
var _cone: MeshInstance3D
var _sparks: MultiMesh
var _ball: MeshInstance3D
var _nets: Dictionary[HeroMight.Net, MeshInstance3D] = {}
var _rising: AudioStreamPlayer
var _hum: AudioStreamPlayer
var _breath: AudioStreamPlayer
var _hose: AudioStreamPlayer
var _time := 0.0
var _beat := 0.0
var _shown := 0.0
static var _net_mesh: ArrayMesh
static var _snow_mesh: ArrayMesh


func build(from: HeroView) -> void:
	view = from
	_aura = MeshInstance3D.new()
	_aura.mesh = _sphere()
	_look = _light(Color.WHITE, 0.5)
	_aura.material_override = _look
	_aura.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_aura.hide()
	add_child(_aura)
	_sparks = view._many_of(Puff.ball(Color.WHITE, 0.13), SPARKS, false)
	_sparks.visible_instance_count = 0
	_cone = MeshInstance3D.new()
	var funnel := CylinderMesh.new()
	funnel.top_radius = 1.0
	funnel.bottom_radius = 0.06
	funnel.height = 1.0
	funnel.radial_segments = 18
	funnel.rings = 6
	funnel.cap_top = false
	funnel.cap_bottom = false
	_cone.mesh = funnel
	_cone.material_override = _light(Color("#8fe0ff"), 0.75, -1.6)
	_cone.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_cone.hide()
	add_child(_cone)
	_ball = MeshInstance3D.new()
	_ball.mesh = snowball()
	_ball.hide()
	add_child(_ball)
	_rising = AudioStreamPlayer.new()
	_rising.stream = load("res://assets/sounds/hero_charge.ogg")
	_rising.volume_db = -5.0
	add_child(_rising)
	_hum = Sounds.loop(self, "hero_charged_loop", -60.0)
	_breath = Sounds.loop(self, "hero_breath_loop", -60.0)
	_hose = Sounds.loop(self, "hero_hose_loop", -60.0)
	for loop: AudioStreamPlayer in [_hum, _breath, _hose]:
		loop.play()
	var might := view.game.might
	might.began.connect(func() -> void:
		_beat = 0.0
		_rising.play())
	might.filled.connect(_on_filled)
	might.let_go.connect(_on_let_go)
	might.struck.connect(blast)
	might.bolted.connect(_on_bolted)
	might.net_thrown.connect(func(_net: HeroMight.Net) -> void: Sounds.play(self, "hero_net", -2.0))
	might.net_down.connect(func(net: HeroMight.Net) -> void:
		view.puff(net.at + Vector3(0, 1.0, 0), 30, 12.0, Color("#b8f04a"), 0.2, 0.8, 85.0))
	might.grew.connect(_grow)
	might.salvo.connect(func() -> void:
		Sounds.play(self, "robot_rocket", -2.0, 1.2)
		view.puff(view.actor.middle(), 24, 9.0, Color("#fff3c0"), 0.14, 0.6, 180.0))


static func _sphere() -> Mesh:
	var mesh := SphereMesh.new()
	mesh.radius = 1.0
	mesh.height = 2.0
	mesh.radial_segments = 20
	mesh.rings = 10
	return mesh


## A great ball of snow, one metre round, with dents in it.
static func snowball() -> Mesh:
	if _snow_mesh:
		return _snow_mesh
	var ball := SphereMesh.new()
	ball.radius = 1.0
	ball.height = 2.0
	ball.radial_segments = 32
	ball.rings = 18
	var arrays := ball.get_mesh_arrays()
	var at: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var tint := PackedColorArray()
	for k in at.size():
		var p := at[k]
		var dent := sin(p.x * 5.1 + 1.3) * sin(p.y * 4.7 + 0.4) * sin(p.z * 5.3 + 2.1) + 0.5 * sin(p.x * 11.0) * sin(p.y * 12.0 + 1.0) * sin(p.z * 10.0)
		at[k] = p * (1.0 + 0.07 * dent)
		tint.append(Color.WHITE.lerp(Color("#b9dcf4"), clampf(0.25 - 0.9 * dent, 0.0, 1.0)))
	arrays[Mesh.ARRAY_VERTEX] = at
	arrays[Mesh.ARRAY_COLOR] = tint
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	var look := StandardMaterial3D.new()
	look.vertex_color_use_as_albedo = true
	look.emission_enabled = true  # snow shines in the shade of the houses as well
	look.emission = Color("#6f8598")
	mesh.surface_set_material(0, look)
	_snow_mesh = mesh
	return mesh


static func _light(color: Color, strong: float, run := 1.0) -> ShaderMaterial:
	var look := ShaderMaterial.new()
	look.shader = load("res://assets/shaders/hero_aura.gdshader")
	look.set_shader_parameter("color", color)
	look.set_shader_parameter("strong", strong)
	look.set_shader_parameter("run", run)
	return look


func _color() -> Color:
	return HeroBook.HEROES[view.game.body.hero].trail


func _on_filled() -> void:
	var middle := view.actor.middle()
	Sounds.play(self, "hero_ring", -3.0, 1.5)
	view.wave(middle, view.eye - middle, GOLD, 6.0, 0.35)
	view.puff(middle, 16, 8.0, GOLD, 0.13, 0.5, 180.0)
	Buzz.go(40)


func _on_let_go(charge: float) -> void:
	_rising.stop()
	if charge <= 0.0:
		return
	var body := view.game.body
	var middle := view.actor.middle()
	Sounds.play(self, "hero_mega", lerpf(-7.0, -3.0, charge), lerpf(1.3, 1.1, charge))
	view.wave(middle, Vector3.UP, _color(), 10.0 + 6.0 * charge, 0.45)
	view.wave(middle, view.eye - middle, Color.WHITE, 8.0 + 6.0 * charge, 0.35)
	view.puff(middle, 24, 14.0, _color(), 0.2, 0.6, 180.0)
	if body.at.y < 2.0 and body.state in ["ground", "dash"]:
		view.puff(body.at, 24, 12.0, Color.WHITE, 0.32, 0.8, 85.0)
	Buzz.go(40 + int(50.0 * charge))


## The blow: a dome of light, rings, and the street in pieces.
func blast(at: Vector3, r: float) -> void:
	var near := at.distance_to(view.game.body.at) < 90.0
	Sounds.play(self, "hero_mega", -1.0 if near else -9.0, randf_range(0.78, 0.86))
	_dome(at, r, _color())
	view.wave(at + Vector3(0, 0.5, 0), Vector3.UP, Color.WHITE, r * 1.5, 0.6)
	view.wave(at + Vector3(0, 1.0, 0), Vector3.UP, _color(), r * 1.15, 0.5)
	view.puff(at + Vector3(0, 1.0, 0), 44, 20.0, Color.WHITE, 0.42, 1.0, 80.0)
	view.puff(at + Vector3(0, 1.0, 0), 22, 17.0, _color(), 0.24, 0.9, 85.0)
	if at.y < 3.0 and HeroCity.land(at.x, at.z) > HeroCity.SEA:
		view.puff(at + Vector3(0, 0.5, 0), 20, 16.0, Color("#8792ab"), 0.32, 1.0, 75.0)
		var arms := 6
		for k in arms:  # cracks run out to all sides
			var a := TAU * k / arms + randf() * 0.5
			for n in 3:
				view.heap(Vector3(at.x, maxf(at.y, 0.0), at.z) + Vector3(sin(a), 0, cos(a)) * r * (0.22 + 0.24 * n), 1.35 - 0.3 * n, 2.4)
	if near:
		Buzz.go(95)


func _dome(at: Vector3, r: float, color: Color, time := 0.38) -> void:
	var node := MeshInstance3D.new()
	node.mesh = _aura.mesh
	var look := _light(color.lightened(0.3), 0.9)
	node.material_override = look
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.position = at
	node.scale = Vector3.ONE * r * 0.15
	add_child(node)
	var tween := node.create_tween().set_parallel()
	tween.tween_property(node, "scale", Vector3.ONE * r, time).set_trans(Tween.TRANS_EXPO).set_ease(Tween.EASE_OUT)
	tween.tween_property(look, "shader_parameter/strong", 0.0, time).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	tween.chain().tween_callback(node.queue_free)


func _on_bolted(at: Vector3) -> void:
	var from := at + Vector3(randf_range(-9, 9), 62.0, randf_range(-9, 9))
	view.lightning(PackedVector3Array([from, from.lerp(at, 0.5) + Vector3(randf_range(-4, 4), 0, randf_range(-4, 4)), at]))
	view.lightning(PackedVector3Array([from, at]))
	Sounds.play(self, "hero_thunder", -4.0, randf_range(0.9, 1.25))
	_dome(at, 5.5, Color("#ffe24a"), 0.25)
	view.wave(at + Vector3(0, 0.3, 0), Vector3.UP, Color("#fff3a0"), 8.0, 0.35)
	view.puff(at, 16, 13.0, Color("#ffe24a"), 0.16, 0.6, 85.0)
	if at.y < 3.0 and HeroCity.land(at.x, at.z) > HeroCity.SEA:
		view.heap(at, 0.9, 1.6)
	Buzz.go(25)


## A crystal shoots out of the street.
func _grow(at: Vector3) -> void:
	var floor_ := maxf(view.game.city.ground(at.x, at.z, at.y + 1.0), HeroCity.SEA)
	if at.y - floor_ > 7.0:
		return
	var crystal := CityKit.make("x_shoulder")
	crystal.position = Vector3(at.x + randf_range(-5, 5), floor_ - 0.1, at.z + randf_range(-5, 5))
	crystal.rotation = Vector3(0, randf() * TAU, 0.9)
	crystal.scale = Vector3.ONE * 0.05
	add_child(crystal)
	var tween := crystal.create_tween()
	tween.tween_property(crystal, "scale", Vector3.ONE * randf_range(5.0, 11.0), 0.22).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tween.tween_interval(1.6)
	tween.tween_property(crystal, "scale", Vector3.ONE * 0.05, 0.4)
	tween.tween_callback(crystal.queue_free)


func show_at(delta: float) -> void:
	_time += delta
	var game := view.game
	var might := game.might
	var middle := view.actor.middle()
	_shown = move_toward(_shown, might.charge, delta * (4.0 if might.charge < _shown else 20.0))
	var comet := game.body.mega if game.body.state == "dash" else 0.0
	_aura.visible = _shown > 0.02 or comet > 0.0
	if _aura.visible:
		var color := _color().lerp(GOLD, 0.6) if might.full else _color()
		var beat := 0.5 + 0.5 * sin(_time * (26.0 if might.full else 9.0 + 14.0 * _shown))
		_look.set_shader_parameter("color", color)
		_look.set_shader_parameter("strong", (0.35 + 0.45 * _shown + 0.2 * beat) if comet <= 0.0 else 1.0)
		if comet > 0.0:
			var way := game.body.speed.normalized()
			var side := way.cross(Vector3.UP if absf(way.y) < 0.95 else Vector3.RIGHT).normalized()
			_aura.transform = Transform3D(Basis(side * 2.3, way * 5.5, side.cross(way) * 2.3), middle - way * 2.4)
			_beat += delta
			if _beat > 0.035:
				_beat = 0.0
				view.puff(middle - way * 3.0, 7, 7.0, Color("#ff9a2e"), 0.42, 0.5, 180.0)
				view.puff(middle - way * 2.0, 5, 6.0, Color("#ffe27a"), 0.3, 0.4, 180.0)
				view.wave(middle, way, _color(), 5.5, 0.3)
		else:
			_aura.transform = Transform3D(Basis.from_scale(Vector3.ONE * (1.25 + 0.75 * _shown + 0.12 * beat)), middle)
	_sparks.visible_instance_count = int(SPARKS * _shown) if might.charge > 0.0 else 0
	for k in _sparks.visible_instance_count:  # light runs together in the hero
		var t := fposmod(_time * (1.1 + 1.2 * _shown) + k * 0.381, 1.0)
		var a := k * 2.4 + t * 4.0
		var high := sin(k * 1.7) * 2.2
		_sparks.set_instance_transform(k, Transform3D(Basis.from_scale(Vector3.ONE * (0.5 + 1.3 * t)), middle + Vector3(sin(a) * 3.8, high, cos(a) * 3.8) * (1.0 - t)))
	_ball.visible = game.body.hero == "puff" and might.charge > 0.0
	if _ball.visible:
		var size := HeroGame.held(might.charge)
		_ball.transform = Transform3D(Basis(Vector3.UP, _time * 2.0).scaled(Vector3.ONE * size), game.body.at + Vector3(0, 2.0 + size + 0.05 * sin(_time * 30.0), 0))
	_hum.volume_db = lerpf(_hum.volume_db, -11.0 if might.full else -60.0, 1.0 - exp(-(14.0 if might.full else 30.0) * delta))
	_show_nets()
	_show_streams(delta)
	if might.charge > 0.0 and not might.full and Engine.get_process_frames() % 12 == 0:
		Buzz.go(8 + int(14.0 * might.charge))


func _show_streams(delta: float) -> void:
	var might := view.game.might
	var hero := view.game.body.hero
	var cold := might.streaming and hero == "ice"
	var wet := might.streaming and hero == "wave"
	_breath.volume_db = lerpf(_breath.volume_db, -5.0 if cold else -60.0, 1.0 - exp(-(12.0 if cold else 7.0) * delta))
	_hose.volume_db = lerpf(_hose.volume_db, -7.0 if wet else -60.0, 1.0 - exp(-(12.0 if wet else 7.0) * delta))
	var from := view.actor.middle()
	view.surf.hose(from + Vector3(0, 0.7, 0) + (might.stream_to - from).normalized() * 1.6, might.stream_to, wet, 1.9 + 0.15 * sin(_time * 31.0))
	_cone.visible = cold
	if cold:
		var line := might.stream_to - from
		if line.length() > 1.0:
			var up := line.normalized()
			var side := up.cross(Vector3.RIGHT if absf(up.x) < 0.9 else Vector3.UP).normalized()
			var wide := clampf(line.length() * 0.3, 2.0, 8.0) * (1.0 + 0.05 * sin(_time * 27.0))
			_cone.global_transform = Transform3D(Basis(side * wide, line, side.cross(up) * wide), (from + might.stream_to) / 2.0)
	if not cold and not wet:
		return
	_beat += delta
	if _beat < 0.045:
		return
	_beat = 0.0
	var way := might.stream_to - from
	var far := maxf(way.length(), 3.0)
	way = way.normalized()
	if cold:
		var fast := far / 0.42
		view.puff(from + way, 12, fast * 1.15, Color("#eafcff"), 0.4, 0.45, 15.0, way)
		view.puff(from + way, 7, fast, Color("#7fd4ff"), 0.5, 0.42, 13.0, way)
		view.puff(might.stream_to, 9, 14.0, Color.WHITE, 0.5, 0.6, 85.0)
	else:
		view.puff(might.stream_to, 14, 17.0, Color("#d8fbff"), 0.5, 0.8, 85.0, -way + Vector3.UP * 1.5)
		view.puff(might.stream_to, 5, 12.0, Color("#3fc9d6"), 0.42, 0.7, 85.0)
		view.puff(from + way * 1.5, 2, 5.0, Color.WHITE, 0.16, 0.3, 60.0, way)
	if Engine.get_process_frames() % 4 == 0:
		Buzz.go(10)


func _show_nets() -> void:
	for net in view.game.might.nets:
		if not _nets.has(net):
			var node := MeshInstance3D.new()
			node.mesh = _web()
			var rope := StandardMaterial3D.new()
			rope.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
			rope.vertex_color_use_as_albedo = true
			node.material_override = rope
			node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			add_child(node)
			_nets[net] = node
	for net: HeroMight.Net in _nets.keys():
		var node := _nets[net]
		if not net in view.game.might.nets:
			node.queue_free()
			_nets.erase(net)
			continue
		if not net.down:
			var t := minf(net.time / net.long, 1.0)
			var wide := net.r * lerpf(0.12, 1.0, t)
			var way := (net.to - net.from).normalized()
			node.transform = Transform3D(Basis(Vector3.UP, _time * 7.0).scaled(Vector3(wide, wide * 0.35, wide)), net.at + way * 0.5)
		else:  # down it falls and pulls itself together
			var t := net.time
			var wide := net.r * (1.0 - 0.45 * smoothstep(0.0, 0.5, t)) * (1.0 - smoothstep(1.9, 2.2, t))
			var high := lerpf(5.0, 2.8, smoothstep(0.0, 0.25, t)) + 0.15 * sin(t * 22.0) * (1.0 - smoothstep(0.3, 1.8, t))
			node.transform = Transform3D(Basis.from_scale(Vector3(maxf(wide, 0.05), high, maxf(wide, 0.05))), net.at)


## Knotted ropes over a dome one metre wide and high.
static func _web() -> ArrayMesh:
	if _net_mesh:
		return _net_mesh
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	var green := Color("#9be03a")
	var dark := Color("#5f9a1e")
	var put := func(from: Vector3, to: Vector3) -> void:
		var up := (to - from).normalized()
		var side := up.cross(Vector3.RIGHT if absf(up.x) < 0.9 else Vector3.UP).normalized() * 0.014
		var out := side.cross(up)
		var rim: Array[Vector3] = [side, out, -side, -out]
		for k in 4:
			var a := rim[k]
			var b := rim[(k + 1) % 4]
			tool.set_color(green if k < 2 else dark)
			for p: Vector3 in [from + a, to + a, to + b, from + a, to + b, from + b]:
				tool.add_vertex(p)
	var at := func(ring: int, k: int) -> Vector3:
		var r := ring / 5.0
		var a := TAU * k / 12.0
		return Vector3(sin(a) * r, pow(maxf(0.0, 1.0 - r * r), 0.6), cos(a) * r)
	for k in 12:
		for ring in 5:
			put.call(at.call(ring, k), at.call(ring + 1, k))
			put.call(at.call(ring + 1, k), at.call(ring + 1, k + 1))
	_net_mesh = tool.commit()
	return _net_mesh
