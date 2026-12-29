class_name KartActor
extends Node3D
## The picture of one racer: the kart with its penguin and what its powers look like.

const TALL := 1.5
const HOT := Color("#ff7a2a")

var who: KartRacer
var track: KartTrack
var car: KartCar
var penguin: Penguin
var _bubble: MeshInstance3D
var _magnet: Node3D
var _cloud: Node3D
var _chili: Node3D
var _ribbon: Node3D
var _shadow: MeshInstance3D
var _slide := 0.0
var _flip := 0.0
var _flipping := 0
var _spin := 0.0
var _pitch := 0.0
var _size := 1.0
var _fat := 1.0
var _tall := 1.0
var _time := 0.0


func set_up(racer: KartRacer, way: KartTrack, dust: Color) -> void:
	who = racer
	track = way
	car = KartCar.make(racer.car, racer.look)
	add_child(car)
	car.snow = dust
	penguin = Slide._penguin(racer.species)
	penguin.adaptive = true
	var shape: Dictionary = Penguin.SHAPES[racer.species]
	_tall = clampf(TALL / (float(shape.head_z) + float(shape.head)), 0.72, 1.45)
	penguin.scale = Vector3.ONE * _tall
	car.seat().add_child(penguin)
	_bubble = MeshInstance3D.new()
	var ball := SphereMesh.new()
	ball.radius = 1.75
	ball.height = 3.5
	ball.radial_segments = 24
	ball.rings = 12
	var soap := StandardMaterial3D.new()
	soap.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	soap.albedo_color = Color(0.55, 0.88, 1.0, 0.24)
	soap.roughness = 0.05
	soap.rim_enabled = true
	soap.rim = 1.0
	soap.rim_tint = 0.2
	ball.material = soap
	_bubble.mesh = ball
	_bubble.position.y = 0.95
	_bubble.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_bubble)
	_magnet = _part("magnet", Vector3(0, 2.05, 0.55), 0.85)
	_magnet.rotation.x = 0.35
	_cloud = _part("cloud", Vector3(0, 2.75, 0), 1.0)
	_chili = _part("chili", Vector3(0, 0.95, -1.35), 0.9)
	_ribbon = _part("rainbow", Vector3(0, 0.1, -1.3), 1.0)
	for part: Node3D in [_bubble, _magnet, _cloud, _chili, _ribbon]:
		part.hide()
	_shadow = MeshInstance3D.new()
	_shadow.mesh = KartKit.shadow(1.45)
	_shadow.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_shadow.top_level = true
	add_child(_shadow)
	pose(0.0)


func _part(what: String, at: Vector3, size: float) -> Node3D:
	var node := KartKit.light(what)
	node.position = at
	node.scale = Vector3.ONE * size
	add_child(node)
	return node


## The way it looks from above, as a direction.
static func direction(way: KartTrack, s: float, turn: float, cut := false) -> Vector3:
	var along := way.way_at(s, cut)
	return Vector3(along.x, 0, along.y) * cos(turn) + Vector3(-along.y, 0, along.x) * sin(turn)


func pose(delta: float) -> void:
	_time += delta
	var quick := 1.0 - exp(-9.0 * delta)
	_slide = lerpf(_slide, who.drift * 0.36, quick)
	_spin = _spin + delta * 13.0 if who.spun > 0.0 else lerpf(_spin, roundf(_spin / TAU) * TAU, 1.0 - exp(-12.0 * delta))
	_place(delta)
	_dress(delta, quick)


## Where it stands and where it looks.
func _place(delta: float) -> void:
	position = track.at(who.s, who.u, who.cut) + Vector3.UP * who.high
	var to := direction(track, who.s, who.turn + _slide, who.cut)
	var slope := atan(track.slope_at(who.s, who.cut))
	if who.flying:
		slope += clampf(who.climb * 0.045, -0.22, 0.3)
	else:
		slope += atan((track.ramp_at(who.s + 0.8, who.cut) - track.ramp_at(who.s - 1.2, who.cut)) / 2.0) if track.ramp_at(who.s, who.cut) > 0.0 and track.ramp_at(who.s + 0.8, who.cut) > 0.0 else 0.0
	_pitch = lerpf(_pitch, slope, 1.0 - exp(-14.0 * delta)) if delta > 0.0 else slope
	basis = Basis(Vector3.UP, atan2(to.x, to.z) - _spin) * Basis(Vector3.RIGHT, -_pitch)
	_shadow.global_position = track.at(who.s, who.u, who.cut) + Vector3.UP * (track.ramp_at(who.s, who.cut) + 0.05)
	_shadow.global_basis = Basis(Vector3.UP, atan2(to.x, to.z)) * Basis(Vector3.RIGHT, -atan(track.slope_at(who.s, who.cut)))
	_shadow.visible = visible and (who.cut or not track.no_road(who.s))


## The kart, the penguin and what the powers look like.
func _dress(delta: float, quick: float) -> void:
	_size = lerpf(_size, 1.22 if who.giant > 0.0 else 0.78 if who.spun > 0.0 and who.giant <= 0.0 and who.safe > 1.4 and not who.human and who.speed < 5.0 else 1.0, 1.0 - exp(-7.0 * delta))
	car.transform = Transform3D(Basis.from_scale(Vector3.ONE * _size), Vector3.ZERO)
	if who.trick > 0 and _flipping != who.trick:
		_flipping = who.trick
		_flip = 0.0
	if _flipping > 0:
		_flip += delta / 0.62
		if _flip >= 1.0:
			_flipping = 0 if who.trick == 0 else _flipping
		else:  # head over heels, like a top, or like a barrel
			var axis: Vector3 = [Vector3.LEFT, Vector3.UP, Vector3.BACK][_flipping % 3]
			var middle := Vector3(0, 0.8, 0)
			car.transform = Transform3D(Basis(axis, TAU * ease(_flip, -1.6)), middle) * Transform3D(Basis.IDENTITY, -middle) * car.transform
	_fat = lerpf(_fat, 1.5 if who.giant > 0.0 else 1.0, 1.0 - exp(-6.0 * delta))
	penguin.scale = Vector3.ONE * _tall * _fat * (1.0 + 0.03 * sin(_time * 9.0) * float(who.giant > 0.0))
	car.speed = who.speed
	car.steer = who.wheel
	car.lean = clampf(who.wheel * who.speed / KartRound.TOP + who.drift * 0.5, -1.6, 1.6)
	car.drift = who.glow() if who.drift != 0 and not who.flying else 0
	var hot := who.boost > 0.0 or who.chili > 0.0 or who.rainbow > 0.0
	car.boost = lerpf(car.boost, 1.0 if hot else 0.0, 1.0 - exp(-10.0 * delta))
	_show(_bubble, who.bubble > 0.0 and (who.bubble > 1.6 or fmod(_time, 0.3) < 0.18))
	_show(_magnet, who.magnet > 0.0)
	_show(_cloud, who.snowed > 0.0)
	_show(_chili, who.chili > 0.0)
	_show(_ribbon, who.rainbow > 0.0)
	_cloud.position.x = 0.14 * sin(_time * 5.0)
	penguin.wings = lerpf(penguin.wings, 1.0 if who.flying or hot else 0.32, quick)
	penguin.eyes = "happy" if who.flying or hot or who.strong() else "open"


func _show(what: Node3D, on: bool) -> void:
	if what.visible == on:
		return
	what.visible = on
	if on and what != _bubble:
		var size := what.scale
		what.scale = size * 0.2
		what.create_tween().tween_property(what, "scale", size, 0.25).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)


## Out of the kart: for the podium.
func step_out(foot: Node3D, at: Transform3D) -> void:
	penguin.reparent(foot)
	penguin.global_transform = at * Transform3D(Basis.from_scale(Vector3.ONE * _tall), Vector3.ZERO)
	hide()
	_shadow.hide()
