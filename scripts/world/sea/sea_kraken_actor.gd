class_name SeaKrakenActor
extends Node3D
## What the Kraken looks like (docs/references/sea_new_kraken.jpg; rules: sea_kraken.gd): its head with faces, eight arms, the red marks on the water, its waves and the ink.

const PURPLE := Color("#8d4fd0")
const FOAM := Color("#eaffff")

var beast: SeaKraken
var world: SeaWorld
var head: Node3D
var arms: Array[SeaArm] = []
## Its head comes out of the water, 0..1.
var up := 0.0
var _parts: Dictionary[String, Node3D] = {}
var _marks: Array[MeshInstance3D] = []
var _walls: Array[MeshInstance3D] = []
var _blobs: Array[MeshInstance3D] = []
var _sheet: PlaneMesh
var _time := 0.0
var _squash := 0.0
var _squashed := 0.0
var _boil := 0.0
var _face := ""
var _laugh := 0.0
var _slaps := 0.0
var _hat := Vector3.ZERO
var _snow := 0.0
var _from: Dictionary[int, Vector2] = {}


func set_up(one: SeaKraken, sea: SeaWorld) -> void:
	beast = one
	world = sea
	head = SeaKit.model("kraken")
	add_child(head)
	for name_: String in ["EyesOpen", "EyesMad", "EyesDizzy", "MouthSmile", "MouthLaugh", "MouthTongue", "Hat", "Snow", "Stars"]:
		_parts[name_] = head.find_child(name_, true, false)
	_hat = _parts.Hat.position
	var white := StandardMaterial3D.new()  # snow stays white under dark clouds
	white.albedo_color = Color("#f4faff")
	white.emission_enabled = true
	white.emission = Color("#b9d2ea")
	white.emission_energy_multiplier = 0.45
	for part: MeshInstance3D in _parts.Snow.find_children("*", "MeshInstance3D", true, false) + ([_parts.Snow] if _parts.Snow is MeshInstance3D else []):
		part.material_override = white
	for i in 8:
		var arm := SeaArm.new(0.72)
		add_child(arm)
		arm.set_pose("gone")
		arms.append(arm)
	_sheet = PlaneMesh.new()
	_sheet.size = Vector2(2, 2)
	_sheet.subdivide_width = 14
	_sheet.subdivide_depth = 14
	_wear("EyesOpen", "MouthSmile")
	hide()


func _wear(eyes: String, mouth: String) -> void:
	if eyes + mouth == _face:
		return
	_face = eyes + mouth
	for name_: String in _parts:
		if name_.begins_with("Eyes") or name_.begins_with("Mouth"):
			_parts[name_].visible = name_ == eyes or name_ == mouth


## It has been hit: it gives way and springs back.
func hit(strong := 1.0) -> void:
	_squashed += 2.6 * strong


func laugh(long := 1.2) -> void:
	_laugh = long


func top() -> Vector3:
	return head.position + Vector3.UP * 15.5


func mouth() -> Vector3:
	return head.position + Vector3(sin(beast.yaw) * 4.6, 5.8, cos(beast.yaw) * 4.6)


## near: somebody can see it.
func pose(delta: float, me: SeaShip, near: bool) -> void:
	_time += delta
	visible = near and beast.state != "away"
	if beast.state == "away":
		up = 0.0
		for arm in arms:
			arm.set_pose("gone")
		_show_marks(me)
		return
	if not visible:
		return
	_laugh -= delta
	var clock := world.clock
	var goal := 1.0
	match beast.state:
		"den", "sink":
			goal = 0.0
		"friends":
			goal = 1.0 if beast.time < 2.6 else 0.0
	up = move_toward(up, goal, delta * (0.62 if goal > up else 0.95))
	_squashed += (-_squash * 140.0 - _squashed * 7.0) * delta
	_squash = clampf(_squash + _squashed * delta, -0.3, 0.3)
	var high := 1.0 - pow(1.0 - up, 3.0) if goal > 0.5 else smoothstep(0.0, 1.0, up)
	var spring := sin(up * PI) * 1.6 if goal > 0.5 else 0.0
	var hop := absf(sin(_time * 7.0)) * 0.9 if _laugh > 0.0 or beast.state == "friends" else 0.0
	var at := beast.at
	head.position = Vector3(at.x, SeaWaves.height(at, clock) * 0.8 - 18.5 * (1.0 - high) + spring + hop + 0.35 * sin(_time * 1.7), at.y)
	var tilt := 0.05 * sin(_time * 1.3)
	var nod := 0.04 * sin(_time * 1.9)
	if beast.state in ["dizzy", "beaten"]:
		tilt = 0.20 * sin(_time * 2.6)
		nod = 0.13 * cos(_time * 2.6)
	head.basis = Basis(Vector3.UP, beast.yaw) * Basis(Vector3.BACK, tilt) * Basis(Vector3.RIGHT, nod)
	head.basis = head.basis.scaled_local(Vector3(1.0 + _squash * 0.6, 1.0 - _squash, 1.0 + _squash * 0.6))
	head.visible = up > 0.01
	_faces()
	# snow on its head, and the hat on top of it
	var wanted := 1.0 if beast.state in ["dizzy", "beaten"] else 0.0
	_snow = lerpf(_snow, wanted, 1.0 - exp(-6.0 * delta))
	_parts.Snow.visible = _snow > 0.05
	_parts.Snow.scale = Vector3.ONE * maxf(0.05, _snow)
	_parts.Hat.position = _hat + Vector3(0, 0.5 * _snow + 0.6 * hop + 2.5 * absf(_squash), 0)
	_parts.Stars.visible = beast.state in ["dizzy", "beaten"]
	_parts.Stars.rotation.y = _time * 2.4
	_move_arms(delta, me, clock)
	_show_marks(me)
	_boil -= delta
	if _boil <= 0.0 and (beast.state in ["den", "rise", "sink"] or beast.drift.length() > 5.0):
		_boil = 0.22 if beast.state != "den" else 0.5
		var there := at + Vector2.from_angle(randf() * TAU) * randf_range(1.0, 8.0)
		Puff.burst(self, Vector3(there.x, SeaWaves.height(there, clock), there.y), 7, 30.0, 5.0 if beast.state != "den" else 2.5, FOAM, 0.34, 0.9)


func _faces() -> void:
	match beast.state:
		"dizzy", "beaten":
			_wear("EyesDizzy", "MouthTongue")
		"five", "friends", "lift":
			_wear("EyesOpen", "MouthLaugh")
		_:
			if _laugh > 0.0:
				_wear("EyesOpen", "MouthLaugh")
			elif not beast.pranks.is_empty() or beast.round_ == 2:
				_wear("EyesMad", "MouthLaugh" if not beast.pranks.is_empty() else "MouthSmile")
			else:
				_wear("EyesOpen", "MouthSmile")


func _move_arms(delta: float, me: SeaShip, clock: float) -> void:
	var waving := false
	for one in beast.pranks:
		waving = waving or one.kind == "wave"
	_slaps = maxf(0.0, _slaps - delta)
	for k in 8:
		var arm := arms[k]
		var data := beast.arms[k]
		var out := beast.yaw + float(data.angle)
		var size := 0.72
		var target := at_rest(k)
		var turn := out
		var pose_ := "rest"
		var quick := 4.0
		match beast.state:
			"den":
				pose_ = "wave" if k == 0 else "gone"
				turn = beast.yaw + 0.4
			"sink":
				pose_ = "gone"
			"lift":
				if k < 4:  # four of them carry the ship
					var a := TAU * (k + 0.5) / 4.0
					var side := me.ahead() * cos(a) * (float(me.numbers.long) * 0.30 + 1.0) + me.left() * sin(a) * (float(me.numbers.wide) * 0.5 + 2.6)
					target = me.at + side
					turn = atan2(-side.x, -side.y)
					pose_ = "hold"
					size = 1.0
				else:
					pose_ = "up"
			"beaten":
				pose_ = "limp"
				arm.snow = 1.0
			"five", "friends":
				target = data.at
				var to := me.at + me.ahead() * clampf((target - me.at).dot(me.ahead()), -float(me.numbers.long) * 0.3, float(me.numbers.long) * 0.3) - target
				turn = atan2(to.x, to.y)
				pose_ = "up" if data.time > 0.34 or k >= beast.fives else "bow"
				quick = 15.0 if pose_ == "bow" else 6.0
				size = 0.78
				data.time += delta
				if beast.state == "friends" and beast.time > 2.4:
					pose_ = "gone"
					quick = 3.0
			_:
				match data.state:
					"down":
						pose_ = "gone"
					"up":
						if data.time < 0.0:
							pose_ = "gone"
						elif waving and k in [0, 7, 1, 6]:
							pose_ = "ready" if _wave_left() > 0.2 else "flat"
							quick = 6.0 if pose_ == "ready" else 18.0
						elif _slaps > 0.0 and k in [0, 7, 1, 6]:
							pose_ = "flat"
							quick = 18.0
						else:
							pose_ = "rest"
					"slap", "flat":
						target = data.at
						turn = _aims(k, turn)
						size = 1.15
						if data.state == "flat":
							pose_ = "flat"
							quick = 20.0
						elif data.time < 0.35:
							pose_ = "gone"
							quick = 9.0
						else:
							pose_ = "ready"
							quick = 6.0
					"out":
						target = data.at if arm.size > 1.0 else target
						turn = arm.rotation.y if arm.size > 1.0 else turn
						size = arm.size if data.time < 2.5 else 0.72
						var lies: bool = data.time < 1.8 or beast.state == "dizzy"
						pose_ = "limp" if lies else "gone"
						quick = 5.0 if lies else 2.0
						data.time += delta
		if beast.state != "beaten":
			arm.snow = move_toward(arm.snow, clampf(float(data.snow) / float(data.holds), 0.0, 1.0) if data.state != "out" else 1.0, delta * 3.0)
		var far := Vector2(arm.position.x, arm.position.z).distance_to(target)
		if far > 6.0 and arm.now[3] < 13.0 and far < 90.0 and not (beast.state in ["five", "friends"] and far < 9.0):  # first down, then up again elsewhere
			arm.go(delta, "gone", 7.0)
			arm.stand(Vector2(arm.position.x, arm.position.z), arm.rotation.y, clock)
			continue
		if far > 6.0:
			if arm.size != size or data.state in ["slap", "up"]:
				Puff.burst(self, Vector3(target.x, 0.5, target.y), 16, 30.0, 7.0, FOAM, 0.3, 0.9)
			arm.size = size
			arm.rotation.y = turn
		else:
			arm.size = lerpf(arm.size, size, 1.0 - exp(-5.0 * delta))
			turn = lerp_angle(arm.rotation.y, turn, 1.0 - exp(-10.0 * delta))
		arm.go(delta, pose_, quick)
		arm.stand(target, turn, clock)


func at_rest(k: int) -> Vector2:
	var turn := beast.yaw + float(beast.arms[k].angle)
	return beast.at + Vector2(sin(turn), cos(turn)) * 5.4


## Where the slapping arm looks; it still knows it while it lies there.
func _aims(k: int, turn: float) -> float:
	for one in beast.pranks:
		if one.arm == k:
			_from[k] = Vector2(one.yaw, 0)
	return _from[k].x if _from.has(k) else turn


func _wave_left() -> float:
	for one in beast.pranks:
		if one.kind == "wave":
			return float(one.long) - float(one.time)
	return 0.0


func slapped() -> void:
	_slaps = 0.7


# --- on the water ---

func _mark(i: int) -> MeshInstance3D:
	while _marks.size() <= i:
		var node := MeshInstance3D.new()
		node.mesh = _sheet
		node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		node.custom_aabb = AABB(Vector3(-20, -10, -20), Vector3(40, 20, 40))
		var look := ShaderMaterial.new()
		look.shader = load("res://assets/shaders/sea_mark.gdshader")
		look.set_shader_parameter("shore", world.sea.get_shader_parameter("shore"))
		look.set_shader_parameter("edge", world.sea.get_shader_parameter("edge"))
		node.material_override = look
		add_child(node)
		_marks.append(node)
	return _marks[i]


func _show_marks(_me: SeaShip) -> void:
	var n := 0
	var blobs := 0
	for one in beast.pranks:
		if one.time < 0.0 or one.kind == "wave":
			continue
		var node := _mark(n)
		n += 1
		node.show()
		node.position = Vector3(one.at.x, 0, one.at.y)
		node.rotation.y = one.yaw
		var look := node.material_override as ShaderMaterial
		look.set_shader_parameter("shape", 2.0 if one.kind == "slap" else 0.0)
		look.set_shader_parameter("size", SeaKraken.LANE.x if one.kind == "slap" else SeaKraken.BLOB)
		look.set_shader_parameter("far", SeaKraken.LANE.y)
		look.set_shader_parameter("fill", clampf(float(one.time) / float(one.long), 0.0, 1.0))
		look.set_shader_parameter("clock", world.clock)
		look.set_shader_parameter("storm", SeaWaves.storm)
		look.set_shader_parameter("storm_way", SeaWaves.way)
		if one.kind == "ink" and float(one.long) - float(one.time) < 1.25:
			var t := 1.0 - (float(one.long) - float(one.time)) / 1.25
			var blob := _blob(blobs)
			blobs += 1
			blob.show()
			var to := Vector3(one.at.x, 1.0, one.at.y)
			blob.position = mouth().lerp(to, t) + Vector3.UP * sin(t * PI) * 9.0
			blob.scale = Vector3.ONE * (0.8 + 0.5 * minf(1.0, t * 3.0)) * Vector3(1.0 + 0.15 * sin(_time * 20.0), 1.0 - 0.15 * sin(_time * 20.0), 1.0)
			if not one.has("out"):
				one.out = true
				Sounds.play(self, "kraken_ink", -6.0, randf_range(0.9, 1.15))
				Puff.burst(self, mouth(), 14, 40.0, 7.0, PURPLE, 0.3, 0.7)
	for i in range(n, _marks.size()):
		_marks[i].hide()
	for i in range(blobs, _blobs.size()):
		_blobs[i].hide()
	for i in beast.waves.size():
		var wave := beast.waves[i]
		if i >= _walls.size():
			var node := SeaKit.light("kraken_wave")
			var wall := node as MeshInstance3D if node is MeshInstance3D else node.find_children("*", "MeshInstance3D", true, false)[0] as MeshInstance3D
			if wall.get_parent():
				wall.get_parent().remove_child(wall)
				node.free()
			add_child(wall)
			_walls.append(wall)
		var far: float = wave.far
		_walls[i].show()
		_walls[i].position = Vector3(wave.at.x, -0.4, wave.at.y)
		_walls[i].scale = Vector3(far, 3.6 * smoothstep(75.0, 40.0, far) * smoothstep(4.0, 12.0, far) + 0.05, far)
	for i in range(beast.waves.size(), _walls.size()):
		_walls[i].hide()


func _blob(i: int) -> MeshInstance3D:
	while _blobs.size() <= i:
		var node := MeshInstance3D.new()
		var ball := SphereMesh.new()
		ball.radius = 1.0
		ball.height = 2.0
		ball.radial_segments = 14
		ball.rings = 8
		var look := StandardMaterial3D.new()
		look.albedo_color = Color("#5b2a9c")
		look.roughness = 0.15
		ball.material = look
		node.mesh = ball
		node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(node)
		_blobs.append(node)
	return _blobs[i]
