extends Furniture
## Blocks: the tower falls down and builds itself again. Sometimes one sneeze is enough.

enum { BUILT, FALLING, LYING, BUILDING }
const COUNT := 16
const TOWER := 12

var _blocks: Array[Node3D] = []
var _home: Array[Transform3D] = []
## Half the size of each block.
var _half: Array[Vector3] = []
var _from: Array[Transform3D] = []
var _to: Array[Transform3D] = []
var _state := BUILT
var _t := 0.0
var _placed := 0


func setup() -> void:
	stay = Vector2(6.5, 8.5)
	for i in COUNT:
		var block := node("Block%d" % i) as MeshInstance3D
		_blocks.append(block)
		_home.append(block.transform)
		_from.append(block.transform)
		_to.append(block.transform)
		_half.append(block.get_aabb().size / 2.0)


func live(delta: float) -> void:
	_t += delta
	match _state:
		BUILT:  # the roof is a little loose
			_blocks[7].transform = _home[7].rotated_local(Vector3.BACK, 0.05 * maxf(0.0, sin(time * 0.8)) * sin(time * 9.0))
		FALLING:
			var done := true
			for i in COUNT:
				var f := clampf((_t - (0.02 * i if i < TOWER else 0.0)) / (0.55 + 0.25 * _from[i].origin.y), 0.0, 1.0)
				done = done and f >= 1.0
				_fly(i, f, _bounce(f), 0.0)
			if done:
				_state = LYING
				_t = 0.0
		LYING:
			if _t > 0.7:
				_state = BUILDING
				_t = 0.0
				_placed = 0
				for i in COUNT:
					_from[i] = _blocks[i].transform
					_to[i] = _home[i]
		BUILDING:
			for i in COUNT:
				var f := clampf((_t - 0.13 * i) / 0.42, 0.0, 1.0)
				_fly(i, f, smoothstep(0.0, 1.0, f), 0.45)
				if f >= 1.0 and i >= _placed:
					_placed = i + 1
					Sounds.play(self, "click", -14.0, 0.85 + 0.07 * i)
			if _placed == COUNT:
				_state = BUILT
				Sounds.play(self, "success", -13.0, 1.2)
				for i in 4:
					twinkle(Vector3(randf_range(-0.4, 0.4), randf_range(1.0, 1.8), 0.2))


## f = how far, down = the share of the height already gone, arc = metres above the straight way.
func _fly(i: int, f: float, down: float, arc: float) -> void:
	var at := _from[i].origin.lerp(_to[i].origin, f)
	at.y = lerpf(_from[i].origin.y, _to[i].origin.y, down) + arc * sin(f * PI)
	_blocks[i].transform = Transform3D(Basis(_from[i].basis.get_rotation_quaternion().slerp(_to[i].basis.get_rotation_quaternion(), smoothstep(0.0, 1.0, f))), at)


static func _bounce(f: float) -> float:
	if f < 0.55:
		return f * f / 0.3025
	if f < 0.84:
		return 1.0 - 0.16 * (1.0 - pow((f - 0.695) / 0.145, 2.0))
	return 1.0 - 0.03 * (1.0 - pow((f - 0.92) / 0.08, 2.0))


func topple() -> void:
	if _state != BUILT:
		return
	_state = FALLING
	_t = 0.0
	Sounds.play(self, "rumble", -13.0, 1.6)
	Sounds.play(self, "egg_crack", -14.0, 1.3)
	for i in COUNT:
		_from[i] = _blocks[i].transform
		var lying := [Vector3.UP, Vector3.RIGHT, Vector3.BACK].pick_random() as Vector3
		var turn := Basis(Vector3.UP, randf() * TAU) * (Basis(lying, PI / 2.0) if lying != Vector3.UP else Basis.IDENTITY)
		var high := _half[i].y if lying == Vector3.UP else _half[i].z if lying == Vector3.RIGHT else _half[i].x
		var at := Vector2.ZERO
		for k in 14:  # not on top of another one
			at = Vector2(randf_range(-0.85, 0.85), randf_range(-0.55, 0.62))
			var good := true
			for j in i:
				good = good and Vector2(_to[j].origin.x, _to[j].origin.z).distance_to(at) > 0.30
			if good:
				break
		_to[i] = Transform3D(turn, Vector3(at.x, high, at.y))


func at_work(who: Resident, _slot: Node3D, t: float, delta: float) -> void:
	if t > 0.7 and t - delta <= 0.7:
		who.trick("sneeze")
	if t > 1.75 and t - delta <= 1.75:
		topple()
	if t > 5.6 and t - delta <= 5.6:
		who.trick("flap")


func play() -> void:
	topple()
	super()
