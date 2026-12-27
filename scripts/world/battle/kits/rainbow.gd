extends BattleKit
## The rainbow penguin: a rainbow beam that jumps on to the next enemy, as an arch each time. Its star: a rainbow bridge of coloured snowballs
## over the arena; friends near it get well and run, then the balls drop on whoever stands below.

const THROW := {"snow": 8.0, "speed": 4.2, "load": 1.6, "pause": 0.36, "range": 8.2, "aim": "line",
	"throw": [{"do": "shots", "shot": {"look": "rainbow", "fly": 14.5, "size": 0.29, "damage": 1.45, "chain": 3}}]}
const STAR := {"need": 9.0, "aim": "line", "reach": 7.5, "long": 0.9, "blocks": [{"do": "own"}]}
const LOOKS := {"rainbowdrop": ["", 0.3, "roll", ["#ff5d6a", "#ffa040", "#ffe14d", "#6fdc6f", "#4db8ff", "#a878f5"]]}
const CLIPS: Array[String] = ["rainbow_beam", "rainbow_bridge", "crystal"]
const THROW_SOUND: Array = ["rainbow_beam", -11.0, 1.1]
const STAR_SOUND: Array = ["rainbow_bridge", -3.0, 1.0]
const THROW_MOVE := "beam"
const STAR_MOVE := "paint"
const DROP := {"look": "rainbowdrop", "own": true, "fall": true, "fly": 1.0, "size": 0.34, "damage": 1.0, "splash": 1.0, "push": 3.0}
## The bridge: rows of balls, lanes, metres, how high; seconds until friends are healed, until the first row drops, from row to row.
const ROWS := 15
const LANES := 6
const FAR := 8.6
const HIGH := 2.3
const HEAL := 0.5
const FALL := 0.95
const EACH := 0.06
const TIME := 0.34
const LEGS := 8
const COLORS: Array[Color] = [Color("#ff5d6a"), Color("#ffa040"), Color("#ffe14d"), Color("#6fdc6f"), Color("#4db8ff"), Color("#a878f5")]

var _age := 9.0
var _rows := 0
var _from := Vector2.ZERO
var _to := Vector2.ZERO
## The pictures: an arch for every leg of a beam. number = whose (BattleShot.born), -1 = its end stands still.
var _legs: Array[MeshInstance3D] = []
var _leg_from := PackedVector2Array()
var _leg_to := PackedVector2Array()
var _leg_of := PackedInt32Array()
var _leg_age := PackedFloat32Array()
var _next := 0
var _bridge: MultiMesh
var _clouds: Array[MeshInstance3D] = []


# --- the rules ---

func touched(shot: BattleShot, who: BattleFighter) -> void:
	if effects and shot.look == "rainbow":  # the next arch begins here
		_end_leg(shot.born, who.at)
		if shot.chain > 0:
			_begin_leg(shot.born, who.at)


func act(_block: Dictionary, _turn: int) -> void:
	_from = me.at + me.show_way * 0.6
	_to = battle.arena.keep_in(me.at + me.show_way * FAR, 0.4)
	_age = 0.0
	_rows = 0


func fallen() -> void:
	_age = 9.0


static func arch(t: float) -> float:
	return 0.25 + HIGH * sin(t * PI)


func step(delta: float) -> void:
	if _age > FALL + ROWS * EACH + 0.5:
		return
	var before := _age
	_age += delta
	if before < HEAL and _age >= HEAL:
		for who in friends():
			if Geometry2D.get_closest_point_to_segment(who.at, _from, _to).distance_to(who.at) < 2.0:
				who.health = minf(who.most, who.health + 2.0)
				who.fast = maxf(who.fast, 2.5)
				battle.healed.emit(who)
	while _rows < ROWS and _age >= FALL + _rows * EACH:
		var t := (_rows + 0.5) / ROWS
		var side := (_to - _from).normalized().orthogonal()
		for k: float in [-0.75, 0.75]:
			var shot := battle._shoot(me, DROP, _from.lerp(_to, t) + side * (k + battle.random.randf_range(-0.2, 0.2)), Vector2.ZERO, TIME)
			shot.from_star = true
			shot.fall = true
			shot.angle = arch(t)
			shot.to = shot.at
		_rows += 1


func fly(shot: BattleShot, _delta: float) -> void:
	var t := shot.age / shot.life
	shot.height = maxf(0.1, shot.angle * (1.0 - t * t))
	if t >= 1.0:
		battle._burst(shot)


# --- the pictures ---

func ready() -> void:
	var shader: Shader = load("res://assets/shaders/battle_beam.gdshader")
	var mesh_ := BattleShows._arch_mesh()
	for i in LEGS:
		var look := ShaderMaterial.new()
		look.shader = shader
		_legs.append(piece(mesh_, look))
		_leg_from.append(Vector2.ZERO)
		_leg_to.append(Vector2.ZERO)
		_leg_of.append(-1)
		_leg_age.append(9.0)
	_bridge = MultiMesh.new()
	_bridge.transform_format = MultiMesh.TRANSFORM_3D
	_bridge.use_colors = true
	_bridge.mesh = BattleMeshes.put_together([[BattleMeshes._ball(0.23), Vector3.ZERO, Vector3.ONE, Color.WHITE]] as Array[Array])
	_bridge.instance_count = ROWS * LANES
	_bridge.visible_instance_count = 0
	var node := MultiMeshInstance3D.new()
	node.multimesh = _bridge
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.custom_aabb = AABB(Vector3(-20, -1, -16), Vector3(40, 12, 32))
	field.add_child(node)
	var parts: Array[Array] = []
	for i in 9:
		var way := Vector2.from_angle(i * 2.4)
		parts.append([BattleMeshes._ball(0.34 + 0.05 * (i % 3)), Vector3(way.x * (0.25 + 0.09 * i), 0.18 + 0.12 * (i % 3), way.y * (0.2 + 0.06 * i)), Vector3.ONE, Color("#ffffff") if i % 2 else Color("#e3efff")])
	for i in 2:
		_clouds.append(piece(BattleMeshes.put_together(parts)))


func _begin_leg(number: int, at: Vector2) -> void:
	_leg_from[_next] = at
	_leg_to[_next] = at
	_leg_of[_next] = number
	_leg_age[_next] = 0.0
	_next = (_next + 1) % LEGS


func _end_leg(number: int, at: Vector2) -> void:
	for i in LEGS:
		if _leg_of[i] == number:
			_leg_to[i] = at
			_leg_of[i] = -1
			_leg_age[i] = 0.0


func show(delta: float) -> void:
	var on := not battle.over
	for shot in battle.shots:
		if shot.alive and shot.owner == me and shot.look == "rainbow":
			var leg := _leg_of.find(shot.born)
			if leg < 0:
				_begin_leg(shot.born, shot.from)
				leg = _leg_of.find(shot.born)
			_leg_to[leg] = shot.at
			_leg_age[leg] = -1.0
	for i in LEGS:
		if _leg_age[i] >= 0.0:
			_leg_of[i] = -1  # the ball is gone: its arch goes, too
		_leg_age[i] = maxf(0.0, _leg_age[i]) + delta
		var way := _leg_to[i] - _leg_from[i]
		var gone := smoothstep(0.30, 0.62, _leg_age[i])
		_legs[i].visible = on and _leg_age[i] < 0.62 and way.length() > 0.2
		if not _legs[i].visible:
			continue
		var long := way.length()
		_legs[i].position = Vector3(_leg_from[i].x, 0.42, _leg_from[i].y)
		_legs[i].basis = Basis(Vector3.UP, atan2(way.x, way.y)) * Basis.from_scale(Vector3(0.95, clampf(long * 0.12, 0.05, 0.5), long))
		var look := _legs[i].material_override as ShaderMaterial
		look.set_shader_parameter("gone", gone)
		look.set_shader_parameter("long", long)
	_show_bridge(_age if on else 9.0)


func _show_bridge(age: float) -> void:
	var on := age < FALL + ROWS * EACH + 0.3
	_bridge.visible_instance_count = ROWS * LANES if on else 0
	for i in 2:
		var begin := 0.0 if i == 0 else 0.55
		_clouds[i].visible = on and age > begin
		if _clouds[i].visible:
			var at := _from if i == 0 else _to
			_clouds[i].position = Vector3(at.x, 0, at.y)
			_clouds[i].scale = Vector3.ONE * maxf(0.01, smoothstep(begin, begin + 0.2, age) * (1.0 - smoothstep(FALL + ROWS * EACH, FALL + ROWS * EACH + 0.3, age)))
	if not on:
		return
	var way := (_to - _from).normalized()
	var side := way.orthogonal()
	for row in ROWS:
		var t := (row + 0.5) / ROWS
		var born := 0.04 + row * 0.04
		var size := smoothstep(born, born + 0.16, age) * (1.0 + 0.5 * sin(clampf((age - born) / 0.22, 0.0, 1.0) * PI))
		if age > FALL + row * EACH:
			size = 0.0
		for lane in LANES:
			var at := _from.lerp(_to, t) + side * (lane - 2.5) * 0.40 + way * (0.14 if lane % 2 else -0.14)
			_bridge.set_instance_transform(row * LANES + lane, Transform3D(Basis.from_scale(Vector3.ONE * maxf(0.001, size)), Vector3(at.x, arch(t) + 0.06 * sin(age * 9.0 + row), at.y)))
			_bridge.set_instance_color(row * LANES + lane, COLORS[lane])


static func mesh(_look: String) -> Mesh:
	return BattleMeshes.put_together([[BattleMeshes._ball(0.3), Vector3.ZERO, Vector3.ONE, Color.WHITE]] as Array[Array])


static func move(what: String) -> PenguinMove:
	var m := PenguinMove.new()
	match what:
		"beam":  # both wings push the light out
			m.to(0.05, {"fwd": 1.6, "lift": 0.45, "bend": 0.20, "squash": -0.05, "jaw": 0.7, "joy": 1.0}, PenguinMove.OUT)
			m.wait(0.18)
			m.rest(0.24, PenguinMove.BACK)
		"paint":  # paints an arch on the sky
			m.to(0.10, {"lift_r": 0.7, "fwd_r": 0.9, "tilt": -0.18, "nod": -0.1}, PenguinMove.OUT)
			m.to(0.50, {"lift_r": 2.1, "fwd_r": 0.4, "tilt": 0.0, "nod": -0.35, "squash": 0.10, "joy": 1.0, "jaw": 0.8}, PenguinMove.SMOOTH)
			m.to(0.25, {"lift_l": 1.2, "lift_r": 0.8, "tilt": 0.18, "nod": -0.1}, PenguinMove.SMOOTH)
			for i in 3:
				m.to(0.11, {"y": 0.18, "lift": 1.8}, PenguinMove.OUT)
				m.to(0.11, {"y": 0.0, "lift": 1.2}, PenguinMove.IN)
			m.rest(0.25)
		_:
			return null
	return m
