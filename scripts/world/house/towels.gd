extends FurnitureStory
## Two towels on a rail that sway in the draught. Tapped: they swing right round the bar.

const LONG := 3.2

var _towels: Array[Node3D] = []
var _rub := 0.0
var _swing := 0.0
## The second towel on somebody's head.
var _cap: Node3D


func setup() -> void:
	stay = Vector2(4.5, 6.0)
	_towels = [part("TowelA"), part("TowelB")]
	_cap = part("Hood")
	_cap.hide()


func live(delta: float) -> void:
	_rub = move_toward(_rub, 1.0 if used() else 0.0, delta * 2.0)
	if _cap.visible and here(stands[0]) == null:
		_give_back()
	_swing += delta * lerpf(1.6, 8.0, _rub)
	for i in 2:
		var round_ := smoothstep(0.0, 1.0, way(0.25 + 0.35 * i, 1.5 + 0.35 * i))
		var after := clock - 1.5 - 0.35 * i
		_towels[i].rotation.x = 0.05 * sin(_swing + i * 1.3) * (1.0 + 3.0 * _rub * i) \
			+ (0.5 * swell(0.0, 0.5 + 0.35 * i, 0.2) + (-TAU * round_ if round_ < 1.0 else 0.0) if telling(LONG) else 0.0) \
			- (0.7 * sin(after * 8.0) * exp(-2.2 * after) if after > 0.0 and after < 6.0 else 0.0)
		if past(0.5 + 0.35 * i):
			Sounds.play(self, "glide", -12.0, 1.4 + 0.3 * i)
		if past(1.5 + 0.35 * i):
			Sounds.play(self, "brush", -12.0, 1.0 + 0.2 * i)
			puff(Vector3(0, 1.25, 0), 8, Color("#fff6ea"), 0.04, 1.8, -1.5)


func at_work(who: Resident, _slot: Node3D, t: float, delta: float) -> void:
	if t >= 0.7 and t - delta < 0.7:  # one of them on the head
		_cap.show()
		_towels[1].hide()
		Sounds.play(self, "dress", -13.0, 1.2)
	if _cap.visible:
		var up := 1.0 - smoothstep(0.7, 1.0, t)
		var shape: Dictionary = Penguin.SHAPES[who.species]
		_cap.position = on(who, Vector3(0, float(shape.head_z) + 0.8 * up, 0))
		_cap.quaternion = quaternion.inverse() * who.quaternion * Quaternion(Vector3.UP, 0.30 * sin(t * 8.0)) * Quaternion(Vector3.BACK, 0.14 * sin(t * 8.0))
		_cap.scale = Vector3.ONE * float(shape.head) * 1.10  # over thick hair as well
	who.lean.y = 0.14 * sin(t * 8.0) * smoothstep(0.8, 1.2, t) if t < 4.1 else 0.0
	who.wings = 0.25
	if _cap.visible and beat(t, delta, 0.8, 1.1):
		Sounds.play(self, "brush", -18.0, 1.3)
	if beat(t, delta, 60.0, 4.1):  # dry and fluffy
		puff(to_local(who.global_position) + Vector3(0, who.tall() * 0.6, 0), 14, Color("#fffaf0"), 0.05, 2.0, -1.0)
		who.trick("flap")
		_give_back()


func _give_back() -> void:
	_cap.hide()
	_towels[1].show()
	Sounds.play(self, "brush", -14.0, 1.5)


func leave(who: Resident, slot: Node3D) -> void:
	super(who, slot)
	if _cap.visible:
		_give_back()


func play() -> void:
	if not telling(LONG):
		begin()
	super()
