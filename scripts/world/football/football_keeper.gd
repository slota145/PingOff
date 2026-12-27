class_name FootballKeeper
extends Node3D
## A goalkeeper, only the picture: walrus, bear or octopus (tools/blender/football_keepers.py). The rules move this node and say what happens; it looks to
## its own +Z. Every frame a pose (a row of numbers, see P) is worked out and the parts follow it softly, so any move can break into any other.
## catch_ball() may come in the middle of dive(): the ball stays between the gloves (hands()) until throw_ball().

## Parts of the pose, in radians and metres. OUT: an arm away from the body to the side (0 hangs, PI straight up), FORE: to the front. SINK: the body goes
## down and the legs get shorter. LEG_*: a leg to the front; STEP_*: to its side; CURL: the tentacles up; WAVE: how much they wave.
enum P {X, Y, Z, ROLL, SPIN, PITCH, SINK, LEAN, TILT, TWIST, NOD, LOOK, HEAD_TILT, OUT_L, FORE_L, OUT_R, FORE_R, LEG_L, LEG_R, STEP_L, STEP_R, CURL, WAVE, BROW, SQUASH}

const DIVE := 0.72
const MOUTH := FootballPitch.MOUTH
const TIMES: Dictionary[String, float] = {"dive": DIVE, "catch": 0.35, "throw": 0.45, "cheer": 1.6, "sad": 1.8, "bonk": 1.75}
## How far the gloves are from the feet when it lies stretched out, rest of the arms, how far down the middle of the glove is, height of the hips, of the top of the head, half of the belly from front to back.
const KINDS: Dictionary[String, Dictionary] = {
	"walrus": {"reach": 1.9, "out": 0.62, "glove": 0.70, "hip": 0.38, "top": 2.0, "belly": 0.52, "close": 0.02, "shadow": 0.85},
	"bear": {"reach": 1.65, "out": 0.66, "glove": 0.60, "hip": 0.36, "top": 1.9, "belly": 0.44, "close": 0.10, "shadow": 0.7},
	"octopus": {"reach": 1.5, "out": 1.02, "glove": 0.46, "hip": 0.36, "top": 1.7, "belly": 0.56, "close": 0.02, "shadow": 1.0}}
const STARS := 5
const SLEEPY := 3

## 0..1: how fast it shuffles to the side.
var walk := 0.0
## 0..1: the ball is near: low, arms wide.
var alert := 0.0
## Sits and sleeps.
var asleep := false

var kind := "walrus"
var _of: Dictionary
var _root: Node3D
var _body: Node3D
var _head: Node3D
var _arms: Array[Node3D] = []
var _legs: Array[Node3D] = []
var _tents: Array[Node3D] = []
var _brows: Array[Node3D] = []
var _brow_rest: Array[Vector3] = []
var _moustache: Node3D
var _eyes: Dictionary[String, Node3D] = {}
var _mouths: Dictionary[String, Node3D] = {}
var _body_rest := Vector3.ZERO
var _leg_rest: Array[Vector3] = []
var _stars: MultiMeshInstance3D
var _zs: MultiMeshInstance3D
var _bubble: MeshInstance3D
var _shadow: MeshInstance3D
var _pose := PackedFloat32Array()
var _time := 0.0
var _step := 0.0
var _move := ""
var _age := 0.0
var _side := 0.0
var _high := 0.0
var _holds := false
var _sleep := 0.0
var _blink := 2.0

static var _paint: StandardMaterial3D


static func make(kind: String) -> FootballKeeper:
	var keeper := FootballKeeper.new()
	keeper.kind = kind if KINDS.has(kind) else "walrus"
	keeper._build()
	return keeper


## Leaps to the side (-1..1 along its own +X), high 0..1; lands on the belly, gets up and is back in its place after DIVE seconds and a little.
func dive(side: float, high: float) -> void:
	_side = clampf(side, -1.0, 1.0)
	_high = clampf(high, 0.0, 1.0)
	_start("dive")


func catch_ball() -> void:
	_holds = true
	if _move != "dive":
		_start("catch")


## Call it when the ball leaves the gloves.
func throw_ball() -> void:
	_holds = false
	_start("throw")


func cheer() -> void:
	_start("cheer")


func sad() -> void:
	_start("sad")


## A super shot knocks it over: it spins, sits down with stars over the head and stands up.
func bonk() -> void:
	_holds = false
	_start("bonk")


## The place between the gloves for the ball it holds, in the world.
func hands() -> Vector3:
	var reach := Vector3(0, -float(_of.glove), 0)
	return (_arms[0].global_transform * reach + _arms[1].global_transform * reach) * 0.5


## The name of the move that is going on, "" when it only waits.
func busy() -> String:
	return _move


func _start(what: String) -> void:
	_move = what
	_age = 0.0


func _build() -> void:
	_of = KINDS[kind]
	if not _paint:
		_paint = StandardMaterial3D.new()
		_paint.vertex_color_use_as_albedo = true
		_paint.roughness = 0.42
		_paint.metallic_specular = 0.45
	_root = (load("res://assets/models/football/keeper_%s.glb" % kind) as PackedScene).instantiate()
	add_child(_root)
	for part: MeshInstance3D in _root.find_children("*", "MeshInstance3D", true, false):
		part.material_override = _paint
		var small := String(part.name).begins_with("Eyes") or String(part.name).begins_with("Brow") or String(part.name).begins_with("Mouth")
		if small:
			part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_body = _root.find_child("Body", true, false)
	_head = _root.find_child("Head", true, false)
	_body_rest = _body.position
	for tag: String in ["L", "R"]:
		_arms.append(_root.find_child("Arm" + tag, true, false))
		var brow: Node3D = _root.find_child("Brow" + tag, true, false)
		_brows.append(brow)
		_brow_rest.append(brow.position)
		var leg: Node3D = _root.find_child("Leg" + tag, true, false)
		if leg:
			_legs.append(leg)
			_leg_rest.append(leg.position)
	for i in 8:
		var tent: Node3D = _root.find_child("Tent%d" % i, true, false)
		if tent:
			_tents.append(tent)
			_leg_rest.append(tent.position)
	_moustache = _root.find_child("Moustache", true, false)
	for one: String in ["EyesOpen", "EyesHappy", "EyesShut"]:
		_eyes[one] = _root.find_child(one, true, false)
	for one: String in ["MouthHappy", "MouthSad"]:
		if _root.find_child(one, true, false):
			_mouths[one] = _root.find_child(one, true, false)
	_shadow = MeshInstance3D.new()
	_shadow.mesh = FootballBall.blob()
	_shadow.material_override = FootballBall.film()
	_shadow.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_shadow)
	_stars = _many(_star(), STARS)
	_zs = _many(_z(), SLEEPY)
	_bubble = MeshInstance3D.new()
	var ball := SphereMesh.new()
	ball.radius = 1.0
	ball.height = 2.0
	ball.radial_segments = 12
	ball.rings = 6
	_bubble.mesh = ball
	var film := StandardMaterial3D.new()
	film.albedo_color = Color(0.72, 0.92, 1.0, 0.6)
	film.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	film.roughness = 0.1
	_bubble.material_override = film
	_bubble.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_bubble.hide()
	_head.add_child(_bubble)
	_pose.resize(P.size())
	_pose = _wanted()
	_time = randf() * 7.0
	_put()
	_faces()


func _many(mesh: Mesh, count: int) -> MultiMeshInstance3D:
	var node := MultiMeshInstance3D.new()
	node.multimesh = MultiMesh.new()
	node.multimesh.transform_format = MultiMesh.TRANSFORM_3D
	node.multimesh.use_colors = true
	node.multimesh.mesh = mesh
	node.multimesh.instance_count = count
	for i in count:
		node.multimesh.set_instance_color(i, Color.WHITE)
	node.material_override = FootballBall.film()
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.custom_aabb = AABB(Vector3(-2, -1, -2), Vector3(4, 5, 4))
	node.hide()
	add_child(node)
	return node


func _process(delta: float) -> void:
	_time += delta
	_step += delta * (5.0 + 7.0 * walk) * minf(1.0, walk * 4.0)
	if _move != "":
		_age += delta
		if _age > TIMES[_move]:
			_move = ""
	_sleep = move_toward(_sleep, 1.0 if asleep and _move == "" else 0.0, delta * 2.5)
	_blink -= delta
	if _blink < -0.12:
		_blink = randf_range(1.6, 4.5)
	var want := _wanted()
	var quick := 1.0 - exp(-delta * (26.0 if _move in ["dive", "throw", "bonk"] else 13.0))
	for i in P.size():
		_pose[i] = lerpf(_pose[i], want[i], quick)
	_put()
	_faces()
	_extras()


## The pose it should have now.
func _wanted() -> PackedFloat32Array:
	var p := PackedFloat32Array()
	p.resize(P.size())
	var near := alert * (1.0 - _sleep)
	var breath := sin(_time * 2.2)
	# waiting: everyone in its own way
	p[P.OUT_L] = float(_of.out) + 0.05 * breath
	p[P.OUT_R] = p[P.OUT_L]
	p[P.FORE_L] = 0.12
	p[P.FORE_R] = 0.12
	p[P.SQUASH] = 0.012 * breath
	p[P.WAVE] = 0.35
	match kind:
		"walrus":
			p[P.TILT] = 0.045 * sin(_time * 1.1)
			p[P.HEAD_TILT] = 0.07 * sin(_time * 1.1 + 0.6)
			p[P.LOOK] = 0.22 * sin(_time * 0.53)
		"bear":  # bounces from foot to foot
			var hop := absf(sin(_time * 4.2))
			p[P.Y] = 0.075 * hop * (1.0 - _sleep)
			p[P.SINK] = 0.045 * (1.0 - hop)
			p[P.TILT] = 0.05 * sin(_time * 4.2)
			p[P.OUT_L] += 0.22 * hop
			p[P.OUT_R] += 0.22 * hop
			p[P.LOOK] = 0.18 * sin(_time * 0.7)
		"octopus":
			p[P.Y] = 0.02 + 0.02 * sin(_time * 3.0)
			p[P.WAVE] = 1.0
			p[P.HEAD_TILT] = 0.08 * sin(_time * 1.5)
			p[P.OUT_L] += 0.30 * sin(_time * 3.0)
			p[P.OUT_R] += 0.30 * sin(_time * 3.0 + PI)
	if near > 0.0:
		var ready := sin(_time * 9.0)
		_mix(p, P.OUT_L, 1.42 + 0.07 * ready, near)
		_mix(p, P.OUT_R, 1.42 + 0.07 * ready, near)
		_mix(p, P.FORE_L, 0.35, near)
		_mix(p, P.FORE_R, 0.35, near)
		_mix(p, P.SINK, 0.13 + 0.02 * ready, near)
		_mix(p, P.LEAN, 0.26, near)
		_mix(p, P.NOD, -0.18, near)
		_mix(p, P.Y, 0.0, near)
		_mix(p, P.LOOK, 0.0, near)
		_mix(p, P.STEP_L, 0.22, near)
		_mix(p, P.STEP_R, 0.22, near)
		_mix(p, P.BROW, -0.5, near)
		_mix(p, P.CURL, 0.10, near)
	if walk > 0.01:
		var w := minf(1.0, walk * 1.5)
		var swing := sin(_step)
		p[P.TILT] += 0.13 * swing * w
		p[P.Y] += 0.09 * absf(cos(_step)) * w
		p[P.STEP_L] += 0.42 * maxf(0.0, swing) * w
		p[P.STEP_R] += 0.42 * maxf(0.0, -swing) * w
		p[P.HEAD_TILT] -= 0.07 * swing * w
		p[P.WAVE] = 1.0
	if _holds:
		_set_arms(p, float(_of.close), 1.28)
		p[P.LEAN] *= 0.3
		p[P.SINK] *= 0.3
		p[P.NOD] = 0.16
	if _sleep > 0.0:
		var s := _sleep
		var slow := sin(_time * 1.5)
		_mix(p, P.SINK, float(_of.hip) - (0.20 if _tents.is_empty() else 0.14), s)
		_mix(p, P.LEG_L, 1.25, s)
		_mix(p, P.LEG_R, 1.25, s)
		_mix(p, P.STEP_L, 0.25, s)
		_mix(p, P.STEP_R, 0.25, s)
		_mix(p, P.CURL, 0.30, s)
		_mix(p, P.LEAN, -0.10 + 0.03 * slow, s)
		_mix(p, P.NOD, 0.34 + 0.08 * slow, s)
		_mix(p, P.HEAD_TILT, 0.22, s)
		_mix(p, P.OUT_L, 0.30 if kind != "octopus" else 0.8, s)
		_mix(p, P.OUT_R, 0.30 if kind != "octopus" else 0.8, s)
		_mix(p, P.FORE_L, 0.45, s)
		_mix(p, P.FORE_R, 0.45, s)
		_mix(p, P.LOOK, 0.0, s)
		_mix(p, P.TILT, 0.0, s)
		_mix(p, P.SQUASH, 0.03 * slow, s)
		_mix(p, P.WAVE, 0.12, s)
	match _move:
		"dive": _pose_dive(p)
		"catch":
			var t := _age / TIMES["catch"]
			p[P.SINK] += 0.12 * sin(PI * minf(1.0, t))
			p[P.LEAN] += 0.20 * sin(PI * minf(1.0, t))
		"throw":
			var t := _age / TIMES["throw"]
			_set_arms(p, 0.12, 2.5 if t < 0.12 else 1.05 - 0.6 * t)
			p[P.LEAN] = 0.42 * sin(PI * minf(1.0, t * 1.1))
			p[P.Y] = 0.16 * sin(PI * minf(1.0, t * 1.4))
			p[P.LEG_L] = 0.45 * sin(PI * t)
			p[P.LEG_R] = -0.35 * sin(PI * t)
		"cheer":
			var hop := absf(sin(_age * 7.0))
			p[P.Y] = 0.42 * hop
			p[P.SINK] = 0.10 * (1.0 - hop)
			p[P.OUT_L] = 2.65 + 0.35 * sin(_age * 14.0)
			p[P.OUT_R] = 2.65 - 0.35 * sin(_age * 14.0)
			p[P.FORE_L] = 0.0
			p[P.FORE_R] = 0.0
			p[P.TILT] = 0.14 * sin(_age * 7.0)
			p[P.NOD] = -0.15
			p[P.STEP_L] = 0.30 * hop
			p[P.STEP_R] = 0.30 * hop
			p[P.CURL] = 0.45 * hop
			p[P.BROW] = 0.5
		"sad":
			var k := smoothstep(0.0, 0.25, _age) * (1.0 - smoothstep(1.5, 1.8, _age))
			_mix(p, P.LEAN, 0.20, k)
			_mix(p, P.NOD, 0.28 if kind != "bear" else 0.12, k)
			_mix(p, P.LOOK, 0.30 * sin(_age * 5.0), k)
			_mix(p, P.HEAD_TILT, 0.0, k)
			_mix(p, P.OUT_L, 0.22 if kind != "octopus" else 0.7, k)
			_mix(p, P.OUT_R, 0.22 if kind != "octopus" else 0.7, k)
			_mix(p, P.FORE_L, 0.42, k)
			_mix(p, P.FORE_R, 0.42, k)
			_mix(p, P.SINK, 0.09, k)
			_mix(p, P.Y, 0.0, k)
			_mix(p, P.WAVE, 0.1, k)
			p[P.BROW] = 1.0
		"bonk": _pose_bonk(p)
	return p


func _pose_dive(p: PackedFloat32Array) -> void:
	var t := _age / DIVE
	var way := signf(_side) if absf(_side) > 0.02 else 1.0
	var over := smoothstep(0.08, 0.45, absf(_side))  # a small side: only a jump or a crouch
	var out := smoothstep(0.0, 0.30, t) * (1.0 - smoothstep(0.80, 1.0, t))
	var air := sin(PI * clampf(t / 0.52, 0.0, 1.0))
	var lies := smoothstep(0.36, 0.52, t) * (1.0 - smoothstep(0.74, 1.0, t))
	p[P.X] = way * out * over * maxf(-1.0, MOUTH * absf(_side) - float(_of.reach))  # the gloves come as far as the post, not behind it
	p[P.ROLL] = -way * out * lerpf(0.0, 1.50, over)
	p[P.SPIN] = way * (0.35 * out + 1.22 * lies) * over
	p[P.Y] = air * (0.22 + 0.80 * _high) + (float(_of.belly) + 0.07) * out * over * (0.35 + 0.65 * maxf(lies, air))
	p[P.SINK] = 0.16 * (1.0 - smoothstep(0.0, 0.12, t)) + 0.2 * (1.0 - over) * (1.0 - _high) * out
	var up := lerpf(1.3 + 1.5 * _high, 2.75, over)
	p[P.OUT_L] = lerpf(p[P.OUT_L], up, out)
	p[P.OUT_R] = lerpf(p[P.OUT_R], up, out)
	p[P.FORE_L] = 0.25 * out
	p[P.FORE_R] = 0.25 * out
	p[P.NOD] = -0.35 * out * over
	p[P.LOOK] = 0.0
	p[P.LEAN] = 0.0
	p[P.LEG_L] = -0.30 * out + 0.5 * air * float(way < 0.0)
	p[P.LEG_R] = -0.30 * out + 0.5 * air * float(way > 0.0)
	p[P.CURL] = -0.35 * out * over
	p[P.WAVE] = 0.8
	p[P.SQUASH] = 0.10 * air - 0.10 * lies
	p[P.BROW] = -0.4


func _pose_bonk(p: PackedFloat32Array) -> void:
	var down := smoothstep(0.0, 0.45, _age) * (1.0 - smoothstep(1.45, 1.70, _age))
	var fly := sin(PI * clampf(_age / 0.45, 0.0, 1.0))
	var dizzy := sin(_age * 9.0) * down
	p[P.SPIN] = TAU * 2.0 * (1.0 - pow(1.0 - clampf(_age / 0.62, 0.0, 1.0), 2.0))
	p[P.Y] = 0.45 * fly
	p[P.Z] = -0.35 * down
	p[P.SINK] = (float(_of.hip) - (0.20 if _tents.is_empty() else 0.10)) * down
	p[P.LEAN] = -0.28 * down
	p[P.NOD] = 0.10 * down + 0.10 * cos(_age * 9.0) * down
	p[P.HEAD_TILT] = 0.26 * dizzy
	p[P.TILT] = 0.10 * dizzy
	p[P.LEG_L] = 1.35 * down
	p[P.LEG_R] = 1.35 * down
	p[P.STEP_L] = 0.40 * down
	p[P.STEP_R] = 0.40 * down
	p[P.CURL] = 0.50 * down + 0.5 * fly
	p[P.OUT_L] = lerpf(0.75, 2.2, fly)
	p[P.OUT_R] = lerpf(0.75, 2.2, fly)
	p[P.FORE_L] = 0.1
	p[P.FORE_R] = 0.1
	p[P.BROW] = 1.0


static func _mix(p: PackedFloat32Array, i: int, to: float, much: float) -> void:
	p[i] = lerpf(p[i], to, much)


static func _set_arms(p: PackedFloat32Array, out: float, fore: float) -> void:
	p[P.OUT_L] = out
	p[P.OUT_R] = out
	p[P.FORE_L] = fore
	p[P.FORE_R] = fore


## Lays the pose on the parts.
func _put() -> void:
	var p := _pose
	if _move != "bonk" and absf(p[P.SPIN]) > PI:  # the spins of bonk() are not turned back
		p[P.SPIN] = wrapf(p[P.SPIN], -PI, PI)
	var fat := p[P.SQUASH]
	_root.transform = Transform3D(Basis(Vector3.BACK, p[P.ROLL]) * Basis(Vector3.UP, p[P.SPIN]) * Basis(Vector3.RIGHT, p[P.PITCH])
			* Basis.from_scale(Vector3(1.0 - fat * 0.5, 1.0 + fat, 1.0 - fat * 0.5)), Vector3(p[P.X], p[P.Y], p[P.Z]))
	var sink := p[P.SINK]
	_body.position = _body_rest - Vector3(0, sink, 0)
	_body.basis = Basis.from_euler(Vector3(p[P.LEAN], p[P.TWIST], p[P.TILT]))
	_head.basis = Basis.from_euler(Vector3(p[P.NOD], p[P.LOOK], p[P.HEAD_TILT]))
	_arms[0].basis = Basis(Vector3.RIGHT, -p[P.FORE_L]) * Basis(Vector3.BACK, -p[P.OUT_L])
	_arms[1].basis = Basis(Vector3.RIGHT, -p[P.FORE_R]) * Basis(Vector3.BACK, p[P.OUT_R])
	for i in _legs.size():
		var side := -1.0 if i == 0 else 1.0
		var fore := p[P.LEG_L + i]
		var short := 1.0 - clampf(sink / float(_of.hip), 0.0, 0.7) * (1.0 - clampf(absf(fore), 0.0, 1.0))
		_legs[i].position = _leg_rest[i] - Vector3(0, sink, 0)
		_legs[i].basis = Basis(Vector3.RIGHT, -fore) * Basis(Vector3.BACK, side * p[P.STEP_L + i]) * Basis.from_scale(Vector3(1.0, short, 1.0))
	for i in _tents.size():
		var angle := PI / 8.0 + PI / 4.0 * i
		var way := Vector3(sin(angle), 0, cos(angle))
		var turn := i * 2.36
		var lift := maxf(0.0, sin(_time * 3.0 + turn)) * 0.42 * p[P.WAVE]
		var stride := p[P.STEP_L] if way.x < 0.0 else p[P.STEP_R]
		var up := lift + p[P.CURL] + stride * 0.6 + sink * 0.9
		_tents[i].position = _leg_rest[i] - Vector3(0, sink, 0)
		_tents[i].basis = Basis(Vector3.UP, 0.22 * sin(_time * 2.3 + turn) * p[P.WAVE]) * Basis(way.cross(Vector3.UP).normalized(), up)
	for i in 2:
		var side := -1.0 if i == 0 else 1.0
		var brow := p[P.BROW]
		_brows[i].position = _brow_rest[i] + Vector3(0, 0.012 * absf(brow) if brow > 0.0 else -0.018 * absf(brow), 0)
		_brows[i].rotation.z = -side * brow * 0.42
	if _moustache:
		var busy := 0.35 + 0.65 * smoothstep(0.2, 0.9, sin(_time * 1.3))
		_moustache.rotation = Vector3(0, 0.05 * sin(_time * 7.0) * busy, 0.16 * sin(_time * 13.0) * busy)
		_moustache.scale = Vector3(1.0 + 0.06 * sin(_time * 13.0 + 1.0) * busy, 1, 1)
	_shadow.position = Vector3(p[P.X], 0.0, p[P.Z]) + Vector3(-sin(p[P.ROLL]) * 0.9, 0.022, 0)
	_shadow.scale = Vector3(1.0 + 0.6 * absf(sin(p[P.ROLL])), 1, 1) * float(_of.shadow) * (1.0 - 0.25 * clampf(p[P.Y], 0.0, 1.2))


func _faces() -> void:
	var eyes := "EyesOpen"
	var glad := true
	match _move:
		"cheer": eyes = "EyesHappy"
		"sad":
			glad = false
			eyes = "EyesShut" if fmod(_age, 0.9) > 0.6 else "EyesOpen"
		"bonk":
			glad = false
			eyes = "EyesShut" if _age < 1.35 else "EyesOpen"
		"catch", "throw": eyes = "EyesHappy"
		_:
			if _sleep > 0.4 or _blink < 0.0:
				eyes = "EyesShut"
			elif _holds:
				eyes = "EyesHappy"
	for one in _eyes:
		_eyes[one].visible = one == eyes
	for one in _mouths:
		_mouths[one].visible = (one == "MouthHappy") == glad


func _extras() -> void:
	var camera := get_viewport().get_camera_3d() if is_inside_tree() else null
	_stars.visible = _move == "bonk" and _age > 0.4 and _age < 1.6
	_zs.visible = _sleep > 0.6 and camera != null
	_bubble.visible = _sleep > 0.6
	if not (_stars.visible or _zs.visible):
		return
	var top := global_transform.affine_inverse() * (_head.global_transform * Vector3(0, float(_of.top) - float(_body_rest.y) - _head.position.y, 0))
	var face := (global_basis.orthonormalized().inverse() * camera.global_basis.orthonormalized()) if camera else Basis.IDENTITY
	if _stars.visible:
		var size := 0.17 * smoothstep(0.4, 0.55, _age) * (1.0 - smoothstep(1.45, 1.6, _age)) + 0.001
		for i in STARS:
			var a := _age * 6.0 + TAU * i / STARS
			var at := top + Vector3(cos(a) * 0.52, 0.14 + 0.05 * sin(a * 2.0), sin(a) * 0.52)
			_stars.multimesh.set_instance_transform(i, Transform3D(face.rotated(face.z, a * 0.5).scaled_local(Vector3.ONE * size), at))
	if _zs.visible:
		for i in SLEEPY:
			var t := fposmod(_time * 0.38 + float(i) / SLEEPY, 1.0)
			var size := (0.10 + 0.20 * t) * minf(1.0, minf(t * 8.0, (1.0 - t) * 5.0)) + 0.001
			var at := top + face.x * (0.22 + 0.45 * t + 0.09 * sin(t * 9.0)) + Vector3(0, -0.05 + 1.0 * t, 0) + face.z * 0.3
			_zs.multimesh.set_instance_transform(i, Transform3D(face.rotated(face.z, 0.25 * sin(t * 7.0 + i)).scaled_local(Vector3.ONE * size), at))
		var puff := 0.5 + 0.5 * sin(_time * 1.5)
		_bubble.scale = Vector3.ONE * (0.03 + 0.11 * puff)
		var nose := Vector3(0.10, 0.18, 0.62)
		if _moustache:
			nose = _moustache.position + Vector3(0.10, 0.12, 0.06)
		_bubble.position = nose + Vector3(0.05, 0, 0.08) * puff


## A yellow star with a dark edge.
static func _star() -> ArrayMesh:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	for layer: Array in [[1.35, -0.02, Color("#c85a00")], [1.0, 0.0, Color("#ffd21f")], [0.5, 0.02, Color("#fff3a0")]]:
		for i in 10:
			for k: int in [-1, i, i + 1]:
				var far := 0.0 if k < 0 else 1.0 if k % 2 == 0 else 0.52
				tool.set_color(layer[2])
				tool.add_vertex(Vector3(sin(k * TAU / 10) * far * layer[0], cos(k * TAU / 10) * far * layer[0], layer[1]))
	return tool.commit()


## The letter of sleep, blue with a white edge.
static func _z() -> ArrayMesh:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	for layer: Array in [[0.16, -0.02, Color.WHITE], [0.0, 0.0, Color("#2b6fe0")]]:
		var e: float = layer[0]
		for bar: Array in [[Vector2(-0.7 - e, 0.5 - e), Vector2(0.7 + e, 0.5 - e), Vector2(0.7 + e, 0.9 + e), Vector2(-0.7 - e, 0.9 + e)],
				[Vector2(-0.7 - e, -0.9 - e), Vector2(0.7 + e, -0.9 - e), Vector2(0.7 + e, -0.5 + e), Vector2(-0.7 - e, -0.5 + e)],
				[Vector2(-0.72 - e, -0.55), Vector2(-0.15 + e, -0.55), Vector2(0.72 + e, 0.55), Vector2(0.15 - e, 0.55)]]:
			for k: int in [0, 1, 2, 0, 2, 3]:
				tool.set_color(layer[2])
				tool.add_vertex(Vector3((bar[k] as Vector2).x, (bar[k] as Vector2).y, layer[1]))
	return tool.commit()
