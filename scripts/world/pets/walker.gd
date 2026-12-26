class_name Walker
extends Buddy
## Four legs. Paws stay where they are on the snow while the body moves over them; the legs reach from the hips to the paws.
## A loose paw belongs to the body instead (rolling over, waving, diving).

const LEGS: Array[String] = ["FL", "FR", "BL", "BR"]

var rear: Limb
var tail: Limb
var ears: Array[Limb] = []
var paws: Array[Limb] = []
## 0 = on the snow, 1 = held by the body.
var loose: Array[float] = [0.0, 0.0, 0.0, 0.0]
## Metres of one round of all legs, how high the paws go, and the moment of every leg.
var stride := 0.5
var lift := 0.06
var beat: Array[float] = [0.0, 0.5, 0.75, 0.25]
var _loose: Array[float] = [0.0, 0.0, 0.0, 0.0]
var _legs: Array[Node3D] = []
var _hips: Array[Vector3] = []
var _long: Array[float] = []


func parts() -> void:
	super()
	rear = limb("Rear")
	tail = limb("Tail")
	for side: String in ["L", "R"]:
		ears.append(limb("Ear" + side))
	for leg in LEGS:
		paws.append(limb("Paw" + leg))
		_legs.append(model.find_child("Leg" + leg))
		_hips.append(_legs[-1].position)
		_long.append(_hips[-1].y - paws[-1].rest.origin.y)


## The goals of the walk: paws one after another, the body rocks over them.
func stroll(rock: float) -> void:
	var round_ := walked / stride
	for i in 4:
		var p := fposmod(round_ + beat[i], 1.0)
		var reach := 0.6 * stride
		if p < 0.6:
			paws[i].to_shift += Vector3(0, 0, (0.5 - p / 0.6) * reach) * pace
		else:
			var q := (p - 0.6) / 0.4
			paws[i].to_shift += Vector3(0, sin(q * PI) * lift, (smoothstep(0.0, 1.0, q) - 0.5) * reach) * pace
			paws[i].to_turn.x += sin(q * TAU) * 0.45 * pace
	body.to_shift.y += (absf(sin(round_ * TAU)) - 0.5) * 0.024 * pace
	body.to_turn.z += sin(round_ * TAU) * rock * pace
	body.to_turn.y += sin(round_ * TAU) * rock * 0.8 * pace
	rear.to_turn.y -= sin(round_ * TAU) * rock * 1.8 * pace
	head.to_turn.z -= sin(round_ * TAU) * rock * 0.8 * pace
	head.to_turn.x += cos(round_ * TAU * 2.0) * 0.05 * pace


func _show(k: float) -> void:
	# paws on the snow must not lag behind the walk
	for i in 4:
		if pace > 0.0 and loose[i] == 0.0:
			var fast := lerpf(k, 1.0, pace)
			paws[i].shift = paws[i].shift.lerp(paws[i].to_shift, fast)
	super(k)
	var front := body.node.transform * body.rest.affine_inverse()
	var back := body.node.transform * rear.node.transform * (body.rest * rear.rest).affine_inverse()
	for i in 4:
		_loose[i] = lerpf(_loose[i], loose[i], k)
		var held := front if i < 2 else back
		var hip := held * _hips[i]
		var paw := paws[i].node
		if _loose[i] > 0.001:
			paw.transform = paw.transform.interpolate_with(held * paw.transform, _loose[i])
		var way := paw.position - hip
		var far := maxf(way.length(), 0.01)
		var up := -way / far
		var forward := held.basis.z
		if absf(up.dot(forward)) > 0.9:
			forward = held.basis.y * signf(up.dot(forward))
		var side := up.cross(forward).normalized()
		_legs[i].transform = Transform3D(Basis(side, up * clampf(far / _long[i], 0.45, 1.5), side.cross(up)), hip)


func begin(what: String, seconds: float) -> void:
	super(what, seconds)
	loose.fill(0.0)


## Paws in the air during a leap.
func fly() -> void:
	loose.fill(1.0)
	for i in 4:
		paws[i].to_shift = Vector3(0, 0.05, 0.10 if i < 2 else -0.10)
		paws[i].to_turn.x = 0.5
	body.to_turn.x = -0.25 + 0.5 * minf(clock, 1.0)
	head.to_turn.x = 0.1
	eyes = "happy"
