extends SeaBig
## The shy little sea monster: only its long neck and its humps are seen, rolling like waves. Peeps over the edge of the ice at the penguins
## and ducks when one comes near. Tapped: stretches its neck very high and sprays water.

const SPRAY := 3.4
const PEEP := 7.0

## How much the neck is hidden: 0..1.
var _shy := 0.0
var _peep := 0.0
var _edge := Vector3.ZERO
var _duck := 0.0
var _spray := 0.0
var _tall := 0.0
var _next_drops := 0.0
var _look := Vector2.ZERO
var _look_goal := Vector2.ZERO
var _next_look_ := 0.0
## The head in the space of the last bone of the neck.
var _on_neck := Transform3D.IDENTITY


func setup() -> void:
	need = 0.62
	nose = 0.38
	tail = 0.95
	super()
	radius = 0.55
	tall = 0.85
	hub = Vector3(0, 0.25, 0.0)
	_on_neck = _bones.get_bone_global_rest(_bone["N3"]).affine_inverse() * _built["Head"]
	pose(0.0)


func cruise() -> float:
	return 0.55


func idle_show() -> void:
	if randf() < 0.65 and not outer and under < 0.1:
		var gate := sea.shore(enclosure.map, -1, position)
		if not gate.is_empty() and gate[1].distance_to(position) < 4.0:
			_edge = gate[2]
			_peep = 0.0
			_doing = Doing.SHOW
			_left = 16.0
			swim_to(gate[1], minf(need, 0.5))


## Peeping: goes to the edge of the ice, comes up slowly, ducks when a penguin is close.
func show_(delta: float) -> void:
	if _spray > 0.0:
		turn_to(to_player(), delta, 1.4)
		if _left < 0.0:
			_rest(4.0)
		return
	if _left < 0.0 or quiet() or outer:
		_rest(2.0)
		return
	if not _route.is_empty():
		if swim(delta, 0.5, 1.2, nose, tail):
			_left = PEEP
		return
	_peep += delta
	turn_to(atan2(_edge.x - position.x, _edge.z - position.z), delta, 1.2)
	var who := friend(1.9)
	if who and who.on_ground() and _peep > 1.5 and _duck <= 0.0:
		_duck = 1.7
		wet(position + global_basis.z * 0.25, 10, 2.2, -18.0)


func play() -> void:
	joy = 4.0
	if _doing == Doing.JUMP or leaping() or (_doing == Doing.DIVE and under > 0.4):
		return
	_route.clear()
	_doing = Doing.SHOW
	_left = SPRAY + 0.8
	_spray = SPRAY
	_next_drops = 0.5
	_duck = 0.0
	sound("shower", -11.0, 0.95)
	admire()


func pose(delta: float) -> void:
	blink(delta)
	var soft := 1.0 - exp(-5.0 * delta) if delta > 0.0 else 1.0
	_duck -= delta
	_spray = maxf(0.0, _spray - delta)
	var peeping := _doing == Doing.SHOW and _spray <= 0.0 and _route.is_empty()
	var hidden := 1.0 if _duck > 0.0 else (1.0 - 0.85 * smoothstep(0.6, 2.6, _peep)) if peeping else 0.0
	_shy = lerpf(_shy, hidden, soft * (1.6 if hidden > _shy else 0.7))
	_tall = lerpf(_tall, smoothstep(0.0, 0.5, _spray) if _spray > 0.0 else 0.0, soft * 0.9)
	_look_about(delta, soft, peeping)
	var pitch := sin(time * 1.2) * 0.04
	var lift := 0.02 + sin(time * 1.3) * 0.04 - under * 1.5 - _shy * 0.62
	if leaping():
		pitch = 0.15
		lift = 0.25
	elif _doing == Doing.DIVE and not _moved_over:
		pitch += 0.35 * sin(under * PI)
	hold(Basis(Vector3.RIGHT, pitch) * Basis(Vector3.BACK, sin(time * 0.9) * 0.05), Vector3(0, lift, 0))
	# the humps: a wave runs through the tail
	var beat := time * lerpf(1.7, 2.8, _pace)
	for i in 4:
		flex("T%d" % (i + 1), sin(beat - i * 1.35) * 0.34 + (0.16 if i == 0 else -0.05), sin(time * 0.9 - i * 0.6) * 0.10)
	# the neck: sways like a swan's, straight and long when it stretches
	var s := sin(time * 1.5)
	var long := 1.0 + 0.85 * _tall
	var forward := 0.10 * _pace + 0.22 * _shy
	var turn := _look.x * 0.22
	var sway := sin(time * 6.0) * 0.10 * _tall
	flex("N1", s * 0.05 + forward + 0.05 * _tall - _look.y * 0.10, turn, sin(time * 0.8) * 0.06 + sway, long)
	flex("N2", -s * 0.07 + forward * 0.6 - 0.16 * _tall - _look.y * 0.12, turn, sin(time * 0.8 - 0.8) * 0.07 + sway, long)
	flex("N3", s * 0.06 - forward * 0.8 - 0.10 * _tall - _look.y * 0.12, turn, sin(time * 0.8 - 1.6) * 0.06 - sway, long)
	var tilt := Basis.from_euler(Vector3(-_look.y * 0.5 - forward * 0.6 - 0.40 * _tall - pitch + sin(time * 1.5 + 1.0) * 0.04, _look.x * 0.45, sin(time * 0.7) * 0.07 + 0.22 * _shy * sin(time * 1.1)))
	var there := _bones.get_bone_global_pose(_bone["N3"]) * Transform3D(_on_neck.basis, _on_neck.origin * lerpf(1.0, long, 0.35))
	_parts["Head"].transform = Transform3D(tilt * there.basis, there.origin)
	for s_: float in [1.0, -1.0]:
		var side := "L" if s_ > 0.0 else "R"
		bend("Front" + side, Vector3(sin(time * 1.6) * 0.2, 0, s_ * (sin(time * 1.6 + 0.8) * 0.22 + 0.3 * _tall)))
		bend("Back" + side, Vector3(sin(time * 1.6 - 1.2) * 0.2, 0, s_ * sin(time * 1.6 - 0.4) * 0.2))
	if _spray > 0.0:
		_shower(delta)


func _look_about(delta: float, soft: float, peeping: bool) -> void:
	_next_look_ -= delta
	if _next_look_ < 0.0:
		_next_look_ = randf_range(1.0, 2.8)
		var who := friend(4.0)
		_look_goal = Vector2(randf_range(-0.7, 0.7), randf_range(-0.1, 0.3))
		if who and randf() < (0.95 if peeping else 0.5):
			_look_goal = glance(who.position + Vector3(0, 1.0, 0), 0.9, 1.0)
	_look = _look.lerp(_look_goal if _spray <= 0.0 else Vector2(sin(time * 2.2) * 0.6, 0.0), soft * 0.5)


## A fountain from its mouth, in a turning rain.
func _shower(delta: float) -> void:
	_next_drops -= delta
	if _next_drops > 0.0 or _spray > SPRAY - 0.5 or _spray < 0.4 or unseen:
		return
	_next_drops = 0.11
	var head := _parts["Head"].global_transform
	var way := (head.basis.z.slide(Vector3.UP).normalized() * 0.70 + Vector3.UP).normalized()
	Puff.burst(enclosure, head * Vector3(0, 0.06, 0.34), 9, 13.0, 4.8, Color("#c9f1ff") if randf() < 0.7 else Color.WHITE, 0.05, 1.1, way, -8.0)
