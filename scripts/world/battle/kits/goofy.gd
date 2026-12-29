extends BattleKit
## Goofy: two dizzy snowballs with silly eyes fly in a plait and cross their ways; whoever is hit is dizzy, too. His star is a party popper as big
## as he is: bang, bang, confetti and streamers, and everybody in front of it staggers about.

const THROW := {"snow": 8.0, "speed": 4.2, "load": 1.2, "pause": 0.34, "range": 7.8, "aim": "line", "throw": [{"do": "own", "what": "two", "fly": 10.5}]}
const STAR := {"need": 9.0, "aim": "fan", "reach": 5.2, "long": 1.35, "blocks": [{"do": "own", "what": "bang", "at": 0.42, "times": 2, "every": 0.55}]}
const LOOKS := {"goofy_ball": ["sillyball", 0.25, "face", ["#ffffff"]]}
const CLIPS: Array[String] = ["goofy_throw", "party_popper"]
const THROW_SOUND: Array = ["goofy_throw", -10.0, 1.1]
const STAR_SOUND: Array = ["shake", -8.0, 1.3]
const THROW_MOVE := "both"
const STAR_MOVE := "pull"
const SILLY := {"look": "goofy_ball", "own": true, "fly": 10.5, "size": 0.30, "damage": 1.4, "dizzy": 0.7, "push": 1.5}
## The bang: how far, and half of its angle.
const FAR := 6.2
const WIDE := 0.62
const COLORS: Array[Color] = [Color("#ff4f6d"), Color("#ffd23c"), Color("#3fa9f5"), Color("#7ed957"), Color("#b57bff"), Color("#ff8a3d")]
const RIBBONS := 10

var _popper: Node3D
var _confetti: Array[CPUParticles3D] = []
var _ribbons: MultiMesh
var _node: MultiMeshInstance3D
var _age := 9.0
var _kick := 9.0
var _flown := 9.0
var _from := Vector2.ZERO
var _way := Vector2.RIGHT


# --- the rules ---

func act(block: Dictionary, _turn: int) -> void:
	var way := me.show_way
	if block.what == "two":
		for side: float in [-1.0, 1.0]:
			var shot := battle._shoot(me, SILLY, me.at + way * 0.4, way * float(SILLY.fly), me.reach / float(SILLY.fly))
			shot.angle = side
		return
	for who in enemies():
		var to := who.at - me.at
		if to.length() < FAR * me.star_more and absf(way.angle_to(to)) < WIDE or to.length() < 1.2:
			battle._touch_with(who, {"dizzy": 2.2})
			battle._strike(who, 1.9 * me.star_more, to, 8.0, me, false)


func fly(shot: BattleShot, delta: float) -> void:
	var way := shot.velocity.normalized()
	shot.at = shot.from + shot.velocity * shot.age + way.orthogonal() * shot.angle * 0.62 * sin(shot.age * 9.0)
	shot.height = 0.62 + 0.16 * sin(shot.age * 9.0) * shot.angle
	if shot.age >= shot.life or battle.arena.touched(shot.at, 0.22) != -1:
		battle._burst(shot)
		return
	battle._touch(shot)


# --- the pictures ---

func ready() -> void:
	_popper = prop("partypopper")
	for i in 2:
		_confetti.append(_paper())
	_ribbons = MultiMesh.new()
	_ribbons.transform_format = MultiMesh.TRANSFORM_3D
	_ribbons.use_colors = true
	_ribbons.mesh = BattleMeshes._merge(BattleModel.make("streamer"))
	_ribbons.instance_count = RIBBONS
	for i in RIBBONS:
		_ribbons.set_instance_color(i, COLORS[i % COLORS.size()])
	_node = MultiMeshInstance3D.new()
	_node.multimesh = _ribbons
	_node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_node.custom_aabb = AABB(Vector3(-26, -1, -20), Vector3(52, 12, 40))
	_node.hide()
	field.add_child(_node)


## Eighty little papers in all colours.
func _paper() -> CPUParticles3D:
	var paper := CPUParticles3D.new()
	var sheet := QuadMesh.new()
	sheet.size = Vector2(0.17, 0.12)
	var look := BattleMeshes.film(Color.WHITE)
	look.transparency = BaseMaterial3D.TRANSPARENCY_DISABLED
	sheet.material = look
	paper.mesh = sheet
	paper.amount = 80
	paper.lifetime = 1.3
	paper.one_shot = true
	paper.explosiveness = 1.0
	paper.emitting = false
	paper.spread = 34.0
	paper.initial_velocity_min = 3.0
	paper.initial_velocity_max = 12.0
	paper.damping_min = 4.0
	paper.damping_max = 6.0
	paper.gravity = Vector3(0, -5.0, 0)
	paper.particle_flag_rotate_y = true
	paper.angle_max = 360.0
	paper.angular_velocity_min = -500.0
	paper.angular_velocity_max = 500.0
	paper.scale_amount_min = 0.8
	paper.scale_amount_max = 1.5
	var colors := Gradient.new()
	colors.interpolation_mode = Gradient.GRADIENT_INTERPOLATE_CONSTANT
	colors.offsets = PackedFloat32Array([0.0, 0.17, 0.33, 0.5, 0.67, 0.83])
	colors.colors = PackedColorArray(COLORS)
	paper.color_initial_ramp = colors
	paper.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	field.add_child(paper)
	return paper


func show(delta: float) -> void:
	if me.show >= 0.0 and me.show_star and _age > 2.0:
		_age = 0.0
		_way = me.show_way
	_age += delta
	_kick += delta
	_flown += delta
	_popper.visible = _age < 1.55 and on()
	if _popper.visible:
		var size := minf(1.0, _age * 6.0) * minf(1.0, (1.55 - _age) * 6.0) + 0.02
		var back := maxf(0.0, 1.0 - _kick * 4.0)
		var wait := 0.05 * sin(_age * 70.0) * float(_age < 0.42)
		_popper.position = Vector3(me.at.x + _way.x * (0.35 - 0.35 * back), 0.50 + 0.15 * back, me.at.y + _way.y * (0.35 - 0.35 * back))
		_popper.rotation = Vector3(-0.30 * back, atan2(_way.x, _way.y) + wait, wait)
		_popper.scale = Vector3(1.0 + 0.25 * back, 1.0 + 0.25 * back, 1.0 - 0.15 * back) * 1.05 * size
	_node.visible = _flown < 1.0 and battle != null and not battle.over
	if _node.visible:
		for i in RIBBONS:
			var out := _way.rotated((float(i) / (RIBBONS - 1) - 0.5) * 1.5)
			var far := 1.6 + (3.4 + 1.3 * fmod(i * 0.618, 1.0)) * (1.0 - exp(-4.0 * _flown))
			var at := _from + out * far
			var high := 0.9 + (2.6 + fmod(i * 0.37, 1.0)) * _flown - 3.6 * _flown * _flown
			_ribbons.set_instance_transform(i, Transform3D((Basis(Vector3.UP, atan2(out.x, out.y) + 0.3 * sin(_flown * 9.0 + i)) * Basis(Vector3.RIGHT, -0.5 + 1.1 * _flown) * Basis(Vector3.BACK, _flown * 11.0)).scaled(Vector3(1.25, 1.25, 1.4) * minf(1.0, (1.0 - _flown) * 4.0 + 0.02)),
				Vector3(at.x, maxf(0.1, high), at.y)))


func block(what: Dictionary, _at: Vector2) -> void:
	if what.do != "own" or what.what != "bang":
		return
	_kick = 0.0
	_flown = 0.0
	_from = me.at
	_way = me.show_way
	var mouth := Vector3(me.at.x + _way.x * 1.8, 1.25, me.at.y + _way.y * 1.8)
	var paper := _confetti[(me.show_done[0] - 1) % 2]
	paper.position = mouth
	paper.direction = Vector3(_way.x, 0.55, _way.y)
	paper.restart()
	effects.puff(mouth, Color("#fff3a0"), 0.16, 5.0, 0.35, true, 60.0, Vector3(_way.x, 0.3, _way.y))
	effects.ring(me.at + _way * 1.8, 2.4, Color("#ffd23c"), 0.35)
	sound("party_popper", -2.0, 0.95 + 0.15 * (me.show_done[0] - 1))


static func move(what: String) -> PenguinMove:
	var m := PenguinMove.new()
	match what:
		"both":  # both wings at once, and he does not know himself where they go
			m.to(0.05, {"fwd_l": 1.8, "fwd_r": 1.8, "lift_l": 1.3, "lift_r": 1.3, "bend": 0.24, "cock": 0.3, "jaw": 1.0}, PenguinMove.OUT)
			m.to(0.10, {"fwd_l": 2.2, "fwd_r": 2.2, "lift_l": 0.4, "lift_r": 0.4, "cock": -0.3, "tilt": 0.14}, PenguinMove.OUT)
			m.to(0.10, {"cock": 0.2, "tilt": -0.14}, PenguinMove.OUT)
			m.rest(0.24, PenguinMove.BACK)
		"pull":  # pulls and pulls at the string: bang!
			m.to(0.10, {"fwd": 1.4, "lift": 0.5, "bend": 0.10}, PenguinMove.OUT)
			m.to(0.30, {"bend": -0.35, "fwd": 1.1, "squash": -0.08, "shut": 1.0}, PenguinMove.SMOOTH)
			for i in 2:
				m.to(0.06, {"y": 0.45, "lift": 1.9, "fwd": 0.0, "bend": -0.15, "squash": 0.14, "shut": 0.0, "joy": 1.0, "jaw": 1.0}, PenguinMove.OUT)
				m.to(0.16, {"y": 0.0, "squash": -0.10}, PenguinMove.IN)
				m.to(0.33, {"bend": -0.25, "fwd": 1.0, "lift": 0.6, "squash": 0.0}, PenguinMove.SMOOTH)
			m.rest(0.25)
		_:
			return null
	return m
