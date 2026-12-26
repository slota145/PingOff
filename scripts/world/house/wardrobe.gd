extends Furniture
## The wardrobe: from time to time its doors open a crack and somebody small looks out. Peekaboo!

var _doors: Array[Node3D] = []
var _drawer: Node3D
var _clothes: Node3D
var _scarf: Node3D
var _toy: Node3D
var _toy_at: Vector3
var _drawer_at: Vector3
var _open := 0.0
var _until := 0.0
var _peek := 0.0
var _next_peek := 3.0
var _party := 0.0
var _shows := 0


func setup() -> void:
	stay = Vector2(4.5, 6.0)
	_doors = [node("DoorL"), node("DoorR")]
	_drawer = node("Drawer")
	_drawer_at = _drawer.position
	_clothes = node("Clothes")
	_scarf = node("Scarf")
	_toy = node("Toy")
	_toy_at = _toy.position


func live(delta: float) -> void:
	var wide := time < _until
	_next_peek -= delta
	if _next_peek <= 0.0 and not wide:
		_next_peek = randf_range(7.0, 13.0)
		_peek = 1.0
		Sounds.play(self, "creak", -20.0, 1.7)
	_peek = move_toward(_peek, 0.0, delta / 2.4)
	var crack := 0.36 * smoothstep(0.0, 0.25, _peek) if not wide else 0.0
	_open = lerpf(_open, 1.0 if wide else crack / 1.9, 1.0 - exp(-7.0 * delta))
	_party = move_toward(_party, 0.0, delta * 0.4)
	var trembling := 0.02 * _party * sin(time * 38.0)
	_doors[0].rotation.y = -1.9 * _open + trembling
	_doors[1].rotation.y = 1.9 * _open - trembling
	_clothes.rotation.x = 0.03 * sin(time * 1.2) + 0.32 * _party * sin(time * 6.0)
	_clothes.rotation.y = 0.10 * _party * sin(time * 9.0)
	_scarf.rotation.z = 0.04 * sin(time * 1.4) + 0.35 * _party * sin(time * 7.0)
	if not wide:  # it comes to the crack to have a look
		_toy.position = _toy_at + Vector3(0, 0, 0.10 * smoothstep(0.0, 0.3, _peek))
		_toy.rotation.y = 0.35 * sin(time * 2.6) * minf(1.0, _peek * 3.0)
		_toy.scale = Vector3.ONE


func open(long: float) -> void:
	if time >= _until:
		Sounds.play(self, "creak", -12.0, 1.2)
	_until = time + long
	_party = 1.0


func arrive(_who: Resident, _slot: Node3D) -> void:
	open(3.6)


func at_work(who: Resident, _slot: Node3D, t: float, delta: float) -> void:
	who.watch = Vector2(0, -0.10)
	if t > 1.4 and t - delta <= 1.4:  # how elegant!
		who.trick("admire")
		Sounds.play(self, "dress", -10.0, who.pitch)
		for i in 5:
			twinkle(to_local(who.global_position) + Vector3(randf_range(-0.6, 0.6), randf_range(0.5, 1.8), 0.2), randf_range(0.12, 0.22))
	if t > 1.4:
		who.rotate_object_local(Vector3.UP, TAU * smoothstep(1.4, 2.6, t))


func leave(who: Resident, _slot: Node3D) -> void:
	who.watch = Vector2.INF


func play() -> void:
	_shows += 1
	open(2.6)
	if _shows % 3 == 0:  # the drawer wants to run away
		Sounds.play(self, "rumble", -16.0, 1.5)
		var run := _drawer.create_tween()
		for i in 3:
			run.tween_property(_drawer, "position", _drawer_at + Vector3(0, 0, 0.42), 0.16).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
			run.tween_property(_drawer, "position", _drawer_at, 0.14)
		for i in 5:
			twinkle(Vector3(randf_range(-0.6, 0.6), 0.6 + randf_range(0.0, 0.3), 0.8), 0.18)
	else:
		_boo()
	super()


## The little one jumps out, laughs and hides again.
func _boo() -> void:
	Sounds.play(self, "pet_snowbunny", -8.0, 1.25)
	puff(Vector3(0, 0.9, 0.5), 18, Color("#ffd23c"), 0.045, 3.0)
	puff(Vector3(0, 0.9, 0.5), 18, Color("#5fd0ff"), 0.045, 3.0)
	if _toy.has_meta("boo"):
		(_toy.get_meta("boo") as Tween).kill()
	var jump := _toy.create_tween()
	_toy.set_meta("boo", jump)
	_toy.position = _toy_at
	jump.tween_interval(0.18)
	jump.tween_property(_toy, "position", _toy_at + Vector3(0, 0.42, 0.45), 0.2).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	jump.parallel().tween_property(_toy, "scale", Vector3.ONE * 1.3, 0.2)
	jump.tween_property(_toy, "position", _toy_at + Vector3(0, 0.0, 0.45), 0.2).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	for side: float in [0.4, -0.4, 0.4, 0.0]:
		jump.tween_property(_toy, "rotation:y", side, 0.16)
	jump.tween_property(_toy, "position", _toy_at + Vector3(0, 0.2, 0.2), 0.16)
	jump.tween_property(_toy, "position", _toy_at, 0.16)
	jump.parallel().tween_property(_toy, "scale", Vector3.ONE, 0.16)
