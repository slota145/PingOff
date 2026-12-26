extends Furniture
## The big bed: whoever lies down disappears under the quilt and dreams.

var _flat: Node3D
var _full: Node3D
var _pillow: Node3D


func setup() -> void:
	stay = Vector2(9.0, 15.0)
	_flat = node("Quilt")
	_full = node("QuiltUp")
	_pillow = node("Pillow")
	_full.hide()


func live(_delta: float) -> void:
	var asleep := not lies.is_empty() and lies[0] != null and user_of(lies[0]) != null and user_of(lies[0]).stance == "lie"
	_flat.visible = not asleep
	_full.visible = asleep
	if asleep:  # slow breath under the quilt
		var fat: float = Penguin.SHAPES[user_of(lies[0]).species]["body"].x
		_full.scale = Vector3(1.0, clampf(fat / 0.43, 0.93, 1.38) + 0.03 * sin(time * 1.5), 1.0)


func arrive(who: Resident, _slot: Node3D) -> void:
	Sounds.play(self, "coo", -12.0, who.pitch * 0.9)
	puff(Vector3(0, 0.9, -0.7), 10, Color("#fff8e6"), 0.05, 1.6, -2.5)


func at_work(_who: Resident, _slot: Node3D, t: float, delta: float) -> void:
	if fmod(t, 2.6) < delta and t > 1.0:  # a dream rises
		puff(Vector3(0.1, 1.1, -0.8), 2, Color("#dff1ff"), 0.07, 0.8, 0.8)


func play() -> void:
	hop(_pillow, 0.3)
	puff(Vector3(0, 0.9, -0.7), 16, Color("#fff8e6"), 0.05, 2.4, -3.0)
	Sounds.play(self, "boing", -14.0, 0.8)
	super()
