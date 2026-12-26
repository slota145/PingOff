extends Furniture
## The slide: up the ladder, down on the belly. A ball rolls down ahead.

const HOPS := 0.30
const RUNGS: Array[Vector3] = [Vector3(0, 0, -1.75), Vector3(0, 0.30, -1.32), Vector3(0, 0.58, -1.24), Vector3(0, 0.86, -1.16), Vector3(0, 1.09, -0.72)]

## The way down with the metres to every point.
var _way := PackedVector3Array()
var _far := PackedFloat32Array()
var _ball: MeshInstance3D
var _rolled := INF
var _hop := -1


func setup() -> void:
	stay = Vector2(5.4, 5.4)
	_way.append(RUNGS[4])
	for i in 8:
		_way.append(to_local(node("Slide%d" % i).global_position))
	_way.append(Vector3(0, 0.0, 1.62))
	_way.append(Vector3(0, 0.0, 2.10))
	_far.append(0.0)
	for i in range(1, _way.size()):
		_far.append(_far[i - 1] + _way[i].distance_to(_way[i - 1]))
	_ball = MeshInstance3D.new()
	_ball.mesh = Puff.ball(Color("#e2665f"), 0.14)
	_ball.mesh.radial_segments = 14
	_ball.mesh.rings = 7
	(_ball.mesh.material as StandardMaterial3D).shading_mode = BaseMaterial3D.SHADING_MODE_PER_PIXEL
	_ball.hide()
	add_child(_ball)


## A point so many metres down the way.
func _down(s: float) -> Vector3:
	var i := 1
	while i < _way.size() - 1 and _far[i] < s:
		i += 1
	return _way[i - 1].lerp(_way[i], clampf((s - _far[i - 1]) / (_far[i] - _far[i - 1]), 0.0, 1.0))


func live(delta: float) -> void:
	if _rolled == INF:
		return
	_rolled += delta
	var s := 1.5 * _rolled + 1.6 * _rolled * _rolled
	var end := _far[-1]
	_ball.position = _down(minf(s, end)) + Vector3(0, 0.14 + 0.10 * absf(sin(s * 4.0)), maxf(0.0, s - end) * 0.4)
	_ball.scale = Vector3.ONE * clampf(1.0 - (s - end) / 1.6, 0.05, 1.0)
	if s > end + 1.6:
		_ball.hide()
		_rolled = INF


func arrive(_who: Resident, _slot: Node3D) -> void:
	_hop = -1


func at_work(who: Resident, _slot: Node3D, t: float, delta: float) -> void:
	var at := RUNGS[0]
	who.basis = transform.basis if t > 0.35 else who.basis
	var climb := (t - 0.45) / HOPS
	if climb < 0.0:
		return
	if climb < 4.0:
		var i := int(climb)
		var f := climb - i
		at = RUNGS[i].lerp(RUNGS[i + 1], smoothstep(0.0, 1.0, f)) + Vector3(0, 0.20 * sin(f * PI), 0)
		who.wings = 0.5 * sin(f * PI)
		if i != _hop:
			_hop = i
			Sounds.play(self, "click", -15.0, 1.0 + 0.12 * i)
	elif t < 2.35:  # look, how high!
		at = RUNGS[4]
		who.wings = 0.75 + 0.25 * sin(t * 16.0)
	else:
		var gone := t - 2.35
		var end := _far[-1]
		var s := minf(0.8 * gone + 2.0 * gone * gone, end)
		if gone > 1.05:  # on the floor it gets slower
			s = minf(3.045 + (end - 3.045) * (1.0 - exp(-3.0 * (gone - 1.05))), end)
		who.wings = 0.0
		at = _down(s)
		if gone - delta <= 0.0:
			who.stance = "belly"
			Sounds.play(self, "slide", -9.0, who.pitch)
			who.quack()
		if gone < 2.1:
			var to := _down(minf(s + 0.75, end)) - _down(minf(s, end - 0.1))
			who.lean.x = lerpf(who.lean.x, atan2(-to.y, maxf(to.z, 0.01)), 1.0 - exp(-14.0 * delta))
			# the head is far ahead: it must not dive into the floor
			who.lean.x = minf(who.lean.x, asin(clampf(at.y / (who.tall() * 0.62), 0.0, 1.0)))
		elif who.stance == "belly":
			who.stance = "stand"
			who.lean = Vector2.ZERO
			who.trick("hop")
			MenuBay.hearts(house, who, 2)
		if gone > 0.95 and gone - delta <= 0.95:
			puff(Vector3(0, 0.1, 1.5), 20, Color("#f4fbff"), 0.07, 3.0)
			Sounds.play(self, "egg_land", -16.0, 1.4)
	who.position = transform * at


func leave(who: Resident, _slot: Node3D) -> void:
	who.wings = 0.0
	who.lean = Vector2.ZERO


func play() -> void:
	_rolled = 0.0
	_ball.show()
	Sounds.play(self, "boing", -10.0, 1.3)
	for i in 4:
		twinkle(_down(0.7 * i) + Vector3(randf_range(-0.4, 0.4), 0.35, 0.1))
	super()
