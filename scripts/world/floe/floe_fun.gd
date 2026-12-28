class_name FloeFun
extends Node3D
## What moves by itself on the big island: the big wheel, the carousel, geysers and steam, the rocket, and the sledges with a propeller.

const STEAM := 5
## Colours of the gondolas.
const COLORS: Array[Color] = [Color("#ff5a50"), Color("#ffc52e"), Color("#4fb0ff"), Color("#5fcf6c"), Color("#ff8fc4"), Color("#ff9a3d"), Color("#38c7bd"), Color("#b07bff")]
const AXLE := Vector3(0, 8.4, 0)
const RIM := 5.6

var _stage: Floe
var _time := 0.0
## {node, thing, kind}: goes down with the ice under it.
var _parts: Array[Dictionary] = []
var _gondolas: MultiMesh
var _wheel: Dictionary = {}
## {thing, node, up: seconds of a big eruption that are left}.
var _jets: Array[Dictionary] = []
var _steam: MultiMesh
var _smokes: Array[Dictionary] = []
var _rocket: Node3D
var _pad: Dictionary = {}
## {node, prop, ring, shown: where it is drawn}.
var _sledges: Array[Dictionary] = []
var _motor: AudioStreamPlayer
var _spin := 0.0


func set_up(stage: Floe, things: Array[Dictionary]) -> void:
	_stage = stage
	for thing in things:
		match thing.kind as String:
			"wheel_base":
				_wheel = thing
				_part(thing, "wheel")
				_gondolas = _many("gondola", 8, _around(thing, 12.0))
				for i in 8:
					_gondolas.set_instance_custom_data(i, COLORS[i].srgb_to_linear())
			"carousel":
				_part(thing, "carousel_ring")
			"geyser":
				var node := _mesh("geyser_jet")
				add_child(node)
				_jets.append({"thing": thing, "node": node, "up": 0.0})
				_smokes.append(thing)
			"spring", "crater":
				_smokes.append(thing)
			"launch_pad":
				_pad = thing
				_rocket = _mesh("rocket")
				add_child(_rocket)
	_make_steam()
	for one in FloeLayout.SLEDGES:
		var node := Node3D.new()
		add_child(node)
		node.add_child(_mesh("sledge"))
		var prop := _mesh("sledge_prop")
		prop.position = Vector3(0, 1.25, -1.72)
		node.add_child(prop)
		var ring := MeshInstance3D.new()  # look here!
		ring.mesh = FloeTeam.ring(Color("#ffd23c"))
		ring.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		node.add_child(ring)
		_sledges.append({"node": node, "prop": prop, "ring": ring, "turn": 0.0})
	_motor = Sounds.loop(self, "sledge_motor", -60.0)
	_motor.play()
	pose(0.0)


func _mesh(kind: String) -> MeshInstance3D:
	var node := MeshInstance3D.new()
	node.mesh = FloeKit.mesh(kind)
	return node


func _part(thing: Dictionary, kind: String) -> void:
	var node := _mesh(kind)
	add_child(node)
	_parts.append({"node": node, "thing": thing, "kind": kind})


static func _around(thing: Dictionary, r: float) -> AABB:
	return AABB(Vector3(thing.at.x - r, float(thing.base) - 14.0, thing.at.y - r), Vector3(r * 2, 34, r * 2))


func _many(kind: String, count: int, box: AABB, mesh: Mesh = null) -> MultiMesh:
	var many := MultiMesh.new()
	many.transform_format = MultiMesh.TRANSFORM_3D
	many.use_colors = true
	many.use_custom_data = mesh == null
	many.mesh = mesh if mesh else FloeKit.mesh(kind)
	many.instance_count = count
	for i in count:
		many.set_instance_color(i, Color.WHITE)
	var node := MultiMeshInstance3D.new()
	node.multimesh = many
	node.custom_aabb = box
	node.name = kind.capitalize()
	add_child(node)
	return many


func _make_steam() -> void:
	var puff := SphereMesh.new()
	puff.radius = 0.5
	puff.height = 1.0
	puff.radial_segments = 10
	puff.rings = 5
	var look := StandardMaterial3D.new()
	look.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	look.vertex_color_use_as_albedo = true
	look.vertex_color_is_srgb = true
	look.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	look.cull_mode = BaseMaterial3D.CULL_DISABLED
	puff.material = look
	_steam = _many("steam", STEAM * _smokes.size(), AABB(Vector3(55, -10, 20), Vector3(55, 50, 45)), puff)
	(get_node("Steam") as MultiMeshInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF


func _sunk(at: Vector2) -> float:
	return _stage.game.land.sunk[FloeLand.cell_index(at)]


func _place(thing: Dictionary) -> Transform3D:
	return FloeScenery._place(thing, _sunk(thing.at))


## The water of this geyser shoots up high.
func spout(at: Vector3) -> void:
	for jet in _jets:
		if (jet.thing.at as Vector2).distance_to(Vector2(at.x, at.z)) < 3.5:
			jet.up = 1.6


func pose(delta: float) -> void:
	_time += delta
	var eye := _stage.camera.global_position
	for part in _parts:
		var node: MeshInstance3D = part.node
		var place := _place(part.thing)
		if part.kind == "wheel":
			place = place * Transform3D(Basis(Vector3.BACK, _time * 0.22), AXLE)
		else:
			place = place * Transform3D(Basis(Vector3.UP, -_time * FloeRound.CAROUSEL), Vector3.ZERO)
		node.transform = place
	if _gondolas:
		var place := _place(_wheel)
		for i in 8:
			var turn := _time * 0.22 + i * TAU / 8.0
			_gondolas.set_instance_transform(i, place * Transform3D(Basis(Vector3.BACK, 0.10 * sin(_time * 1.6 + i)), AXLE + Vector3(cos(turn), sin(turn), 0) * RIM))
	for i in _jets.size():
		var jet := _jets[i]
		jet.up = maxf(0.0, float(jet.up) - delta)
		var beat := 0.30 + 0.16 * sin(_time * 1.7 + i * 2.0) + 0.05 * sin(_time * 9.0 + i)
		var high := lerpf(beat, 1.35, smoothstep(0.0, 0.5, jet.up))
		var node: MeshInstance3D = jet.node
		node.transform = _place(jet.thing) * Transform3D(Basis.from_scale(Vector3(0.75 + 0.35 * high, high, 0.75 + 0.35 * high)), Vector3(0, 0.3, 0))
		node.visible = _sunk(jet.thing.at) < 0.4
	if eye.x > 10.0:
		_puff()
	_fly_rocket(delta)
	_ride(delta, eye)


func _puff() -> void:
	for n in _smokes.size():
		var thing := _smokes[n]
		var hot: bool = thing.kind == "crater"
		var there := _sunk(thing.at) < 0.4
		for i in STEAM:
			var k := fposmod(_time * (0.14 if hot else 0.26) + float(i) / STEAM + n * 0.13, 1.0)
			var big := (3.6 if hot else 1.5) * sqrt(k) + 0.01 if there else 0.001
			var side := 1.7 if hot else 1.3
			var at := Vector3(thing.at.x + sin(i * 2.4 + k * 3.0) * side, float(thing.base) + 0.5 + k * (11.0 if hot else 3.2), thing.at.y + cos(i * 1.9 + k * 2.0) * side)
			var clear := smoothstep(2.0, 9.0, at.distance_to(_stage.camera.global_position))  # not into the eyes
			_steam.set_instance_color(n * STEAM + i, Color(Color("#8d7f7c") if hot and i % 2 == 0 else Color("#ffffff"), (0.55 if hot else 0.30) * sin(k * PI) * clear))
			_steam.set_instance_transform(n * STEAM + i, Transform3D(Basis.from_scale(Vector3(big, big * 0.8, big)), at))


## Two seconds of smoke, then up and away.
func _fly_rocket(_delta: float) -> void:
	if not is_instance_valid(_rocket):
		return
	var t := _stage.game.rocket
	var place := _place(_pad)
	place.origin.y += 0.5
	if t < 0.0:
		_rocket.transform = place
		return
	var up := maxf(0.0, t - 2.0)
	var shake := 0.06 * minf(1.0, t)
	place.origin = Vector3(place.origin.x + randf_range(-shake, shake), float(_pad.base) + 0.5 + 3.2 * up * up, place.origin.z + randf_range(-shake, shake))
	_rocket.transform = place
	if fmod(t, 0.10) < 0.04 and _stage.camera.global_position.distance_to(place.origin) < 150.0:
		Puff.burst(self, place.origin, 10, 30.0, 9.0, Color("#ffb02e") if randf() < 0.5 else Color("#ff6a2a"), 0.45, 0.5, Vector3.DOWN)
		Puff.burst(self, place.origin + Vector3(0, -0.6, 0), 8, 80.0, 6.0, Color("#f4f7fb"), 0.75, 1.4)
	if up > 6.0:
		_rocket.queue_free()


func _ride(delta: float, eye: Vector3) -> void:
	var game := _stage.game
	var me := _stage.me
	_spin += delta
	for i in mini(_sledges.size(), game.sledges.size()):
		var one := game.sledges[i]
		var look := _sledges[i]
		var node: Node3D = look.node
		var at: Vector3 = one.at
		var riders: Array = one.riders
		node.visible = at.distance_to(eye) < 110.0
		if not node.visible:
			continue
		var slope := Vector2.ZERO
		if at.y > 0.2 and at.y - game.land.snow(Vector2(at.x, at.z)) < 0.3:
			slope = game.land.slope(Vector2(at.x, at.z)).limit_length(0.9)
		var up := Vector3(-slope.x, 1.0, -slope.y).normalized()
		var ahead := Vector3(sin(float(one.yaw)), 0, cos(float(one.yaw)))
		var basis_ := Basis(up.cross(ahead).normalized(), up, Vector3.ZERO)
		basis_.z = basis_.x.cross(up)
		var goal := basis_.get_rotation_quaternion()
		node.quaternion = goal if delta <= 0.0 else node.quaternion.slerp(goal, 1.0 - exp(-12.0 * delta))
		node.position = at + (Vector3(0, 0.05 * sin(_time * 2.2 + i), 0) if at.y < 0.1 else Vector3.ZERO)
		(look.prop as Node3D).rotation.z += delta * (32.0 if not riders.is_empty() else 1.2)
		var ring: MeshInstance3D = look.ring
		ring.visible = riders.is_empty() and me.sledge < 0
		if ring.visible:
			ring.position.y = 0.12
			ring.scale = Vector3.ONE * (2.5 + 0.25 * sin(_time * 4.0))
		if not riders.is_empty() and fmod(_time + i * 0.03, 0.08) < delta and at.distance_to(eye) < 40.0:
			var fast := Vector2(game.fighters[riders[0]].move.x, game.fighters[riders[0]].move.z).length()
			if fast > 3.0:
				Puff.burst(self, at - ahead * 1.6 + Vector3(0, 0.15, 0), 4, 55.0, 2.5 + fast * 0.2, Color("#f4fbff") if at.y > 0.2 else Color("#bfeaff"), 0.11, 0.5, (Vector3.UP - ahead).normalized())
	var on := me.sledge >= 0 and me.state == "play"
	var speed := Vector2(me.move.x, me.move.z).length() if on else 0.0
	_motor.volume_db = lerpf(_motor.volume_db, -15.0 if on else -60.0, 1.0 - exp(-6.0 * delta))
	_motor.pitch_scale = lerpf(_motor.pitch_scale, 0.8 + speed * 0.05, 1.0 - exp(-4.0 * delta))
