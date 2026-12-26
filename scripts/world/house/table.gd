extends FurnitureStory
## The table: four stools and a fish dinner for everybody who sits down.

var _stools: Array[Node3D] = []
var _dishes: Array[Node3D] = []
## 0..1: how much of the dinner is there, and how much there should be.
var _full := PackedFloat32Array([0, 0, 0, 0])
var _goal := PackedFloat32Array([0, 0, 0, 0])
## 1..0: how high in the air it still is.
var _new := PackedFloat32Array([1, 1, 1, 1])
var _cleared := 0.0


func setup() -> void:
	stay = Vector2(7.0, 9.0)
	for i in 4:
		_stools.append(part("Stool%d" % i))
		_dishes.append(part("Dish%d" % i))
		_dishes[i].hide()


func live(delta: float) -> void:
	for i in 4:
		_dinner(i, delta)
		if past(0.12 * i):  # the plates come flying
			_serve(i)
	if time > _cleared and not telling(3.0):
		for i in 4:
			if user_of(sits[i]) == null:
				_goal[i] = 0.0


func _dinner(i: int, delta: float) -> void:
	if _goal[i] == 0.0 and _full[i] < 0.02:
		_new[i] = 1.0
	elif _goal[i] == 1.0:  # falls from above
		_new[i] = move_toward(_new[i], 0.0, delta * 4.0)
	_full[i] = lerpf(_full[i], _goal[i], 1.0 - exp(-(9.0 if _goal[i] > 0.0 else 14.0) * delta))
	size_of(_dishes[i], _full[i])
	var wave := 0.35 * maxf(0.0, sin((clock - 0.9 - 0.13 * i) * PI / 0.5)) if clock > 0.9 + 0.13 * i and clock < 1.4 + 0.13 * i else 0.0
	_dishes[i].position = rest[_dishes[i]] + Vector3(0, wave + 0.8 * _new[i] * _new[i], 0)
	_dishes[i].rotation.y = TAU * wave / 0.35 if wave > 0.0 else 0.0


func _serve(i: int) -> void:
	_goal[i] = 1.0
	_cleared = time + 6.0
	Sounds.play(self, "crystal", -14.0, 1.1 + 0.15 * i)


func arrive(who: Resident, slot: Node3D) -> void:
	var i := sits.find(slot)
	Sounds.play(self, "boing", -17.0, 1.2 * who.pitch)
	if _goal[i] == 0.0:
		_serve(i)


func at_work(who: Resident, slot: Node3D, t: float, delta: float) -> void:
	var i := sits.find(slot)
	_stools[i].rotation = Vector3(0.05 * sin(t * 7.0), 0, 0.05 * cos(t * 7.0)) * maxf(0.0, 1.0 - t)
	munching(who, slot)
	who.lean.x = 0.22 * maxf(0.0, sin((t - 1.4) * PI / 1.2)) if t > 1.4 and t < 5.0 else 0.0
	if t < 5.2 and beat(t, delta, 1.2, 2.0):  # bite after bite
		_chew[slot] = time + 0.6
		_goal[i] = maxf(0.0, _goal[i] - 0.24)
		Sounds.play(self, "munch", -14.0, who.pitch)
		puff(_dishes[i].position + Vector3(0, 0.08, 0), 5, Color("#ffd79a"), 0.028, 1.6)
	if t >= 5.2 and t - delta < 5.2:
		_goal[i] = 0.0
		MenuBay.hearts(house, who, 2)
		who.quack()


func leave(who: Resident, slot: Node3D) -> void:
	super(who, slot)
	_goal[sits.find(slot)] = 0.0


func play() -> void:
	if not telling(2.2):
		begin()
	super()
	for i in 3:  # dinner is ready, everybody comes
		invite(true)
