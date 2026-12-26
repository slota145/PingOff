extends Furniture
## The toy chest: it bangs shut, rattles, and all the toys jump out.

const OPEN := -0.92
const TOYS: Array[String] = ["Bear", "Spinner", "Ball0", "Ball1", "Ball2", "Pyramid", "Dice"]

var _lid: Node3D
var _toys: Array[Node3D] = []
var _rest: Array[Vector3] = []
var _turn: Array[Vector3] = []
## Seconds since the show began.
var _show := INF
var _opened := false


func setup() -> void:
	stay = Vector2(6.0, 9.0)
	_lid = node("Lid")
	for toy in TOYS:
		_toys.append(node(toy))
		_rest.append(_toys[-1].position)
		_turn.append(_toys[-1].rotation)


func live(delta: float) -> void:
	var lid := 1.0  # 1 = open
	if _show < 6.0:
		_show += delta
		if _show < 0.18:
			lid = 1.0 - _show / 0.18
		elif _show < 1.0:
			lid = 0.07 * absf(sin(_show * 24.0))
			model.rotation.z = 0.025 * sin(_show * 37.0)
		else:
			if not _opened:
				_opened = true
				model.rotation.z = 0.0
				Sounds.play(self, "chest", -8.0, 1.2)
				puff(Vector3(0, 0.8, 0), 24, STAR, 0.06, 4.5)
				for i in 3:
					twinkle(Vector3(randf_range(-0.6, 0.6), randf_range(1.1, 1.8), 0.4), 0.2)
			var k := _show - 1.0
			lid = 1.0 + 0.45 * exp(-5.0 * k) * sin(k * 15.0) - exp(-20.0 * k)
	_lid.rotation.x = OPEN * lid + (0.015 * sin(time * 1.1) if _show >= 6.0 else 0.0)
	var low := clampf(1.0 - lid, 0.0, 1.0)
	for i in TOYS.size():
		var up := 0.0
		var spin := 0.0
		if _show < 6.0 and _show > 1.0:
			var f := (_show - 1.0 - 0.10 * i) / (0.9 + 0.05 * (i % 3))
			if f > 0.0 and f < 1.0:
				up = 4.0 * (0.95 + 0.18 * (i % 3)) * f * (1.0 - f)
				spin = TAU * f * (1.0 if i % 2 == 0 else -1.0)
			elif f >= 1.0 and f < 1.35:  # one more little hop
				up = 0.12 * sin((f - 1.0) / 0.35 * PI)
		_toys[i].position = _rest[i] + Vector3(0, up - 0.26 * low, 0.18 * minf(up, 1.0))
		_toys[i].scale = Vector3.ONE * (1.0 - 0.30 * low)
		_toys[i].rotation = _turn[i] + Vector3(spin if i > 1 else 0.0, spin if i <= 1 else 0.0, 0)
	if _show >= 6.0:  # the bear looks who is there
		var peek := maxf(0.0, sin(time * 0.7))
		_toys[0].position.y = _rest[0].y + 0.07 * peek
		_toys[0].rotation.y = _turn[0].y + 0.5 * peek * sin(time * 1.9)


func surprise() -> void:
	if _show < 2.4:
		return
	_show = 0.0
	_opened = false
	Sounds.play(self, "egg_crack", -10.0, 0.8)
	Sounds.play(self, "shake", -13.0, 1.2)


func at_work(who: Resident, _slot: Node3D, t: float, delta: float) -> void:
	if t < delta * 1.5:
		surprise()
	if t < 2.6 or _show < 2.6:
		return
	# the beach ball: from the chest to the head and back
	var f := fmod(t - 2.6, 1.5) / 1.5
	var head := to_local(who.global_position) + Vector3(0, who.tall() + 0.16, 0)
	var way := f * 2.0 if f < 0.5 else 2.0 - f * 2.0
	_toys[2].position = _rest[2].lerp(head, way) + Vector3(0, 0.75 * sin(way * PI), 0)
	_toys[2].rotation.x = _turn[2].x + t * 5.0
	who.lean.x = -0.14 * smoothstep(0.7, 1.0, way)
	if f >= 0.5 and f - delta / 1.5 < 0.5:
		Sounds.play(self, "boing", -15.0, 1.5)
		who.wings = 0.8
	who.wings = move_toward(who.wings, 0.0, delta * 1.5)


func leave(who: Resident, _slot: Node3D) -> void:
	who.wings = 0.0
	who.lean = Vector2.ZERO


func play() -> void:
	surprise()
	super()
