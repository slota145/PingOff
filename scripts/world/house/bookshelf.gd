extends Furniture
## The bookshelf: a reader takes a book, turns to us and reads until pictures come flying out of it.

const COVERS: Array[Color] = [Color("#dd6a62"), Color("#5b8fc4")]

var _loose: Array[Node3D] = []
var _books: Array[Node3D] = []
var _leaves: Node3D
var _plant: Node3D
var _clock: Node3D
var _hour: Node3D
var _minute: Node3D
var _now := 0.0
var _check := 0.0
var _whirl := 0.0
var _wind := 0.0


func setup() -> void:
	stay = Vector2(8.0, 12.0)
	for i in 4:
		_loose.append(node("Book%d" % i))
	for i in 2:
		_books.append(HouseBits.book(COVERS[i], self))
	_leaves = node("Leaves")
	_plant = node("Plant")
	_clock = node("Clock")
	_hour = node("Hour")
	_minute = node("Minute")


func live(delta: float) -> void:
	_wind = move_toward(_wind, 0.0, delta * 0.6)
	_leaves.rotation = Vector3(0.04 * sin(time * 1.2) + 0.2 * _wind * sin(time * 17.0), 0.06 * sin(time * 0.7), 0.04 * cos(time) + 0.2 * _wind * cos(time * 15.0))
	_check -= delta
	if _check <= 0.0:
		_check = 5.0
		var now := Time.get_time_dict_from_system()
		_now = float(now.hour % 12) + float(now.minute) / 60.0
	_whirl = move_toward(_whirl, 0.0, delta / 1.6)
	var shown := _now + 12.0 * smoothstep(0.0, 1.0, _whirl)
	_hour.rotation.z = -TAU * shown / 12.0
	_minute.rotation.z = -TAU * fposmod(shown, 1.0)
	for i in 2:  # a book is in the wings of its reader or in the shelf
		if _books[i].visible and HouseBits.here(self, stands[i]) == null:
			_books[i].hide()
			_loose[i * 2].show()


func arrive(who: Resident, _slot: Node3D) -> void:
	who.eyes = "open"
	Sounds.play(self, "brush", -16.0, 1.6)


func at_work(who: Resident, slot: Node3D, t: float, delta: float) -> void:
	who.rotate_object_local(Vector3.UP, (PI - 0.25 * signf(slot.position.x)) * smoothstep(0.7, 1.5, t))
	if t < 0.7:
		return
	var i := stands.find(slot)
	var book := _books[i]
	if not book.visible:
		book.show()
		_loose[i * 2].hide()
	var form: Dictionary = Penguin.SHAPES[who.species]
	var open := smoothstep(0.7, 1.4, t)
	book.global_transform = who.global_transform * Transform3D(Basis(Vector3.RIGHT, -0.5) * Basis.from_scale(Vector3.ONE * open),
		Vector3(0, float(form["head_z"]) * 0.56, maxf(float(form["body"].x), float(form["head"])) + 0.20))
	who.wings = 0.30
	who.watch = Vector2(0.22 * sin(t * 1.8), -0.30)
	who.eyes = "happy" if fmod(t, 5.0) > 3.2 else "open"
	if fmod(t, 2.5) < delta and t > 2.0:  # the next page, and something flies out of the story
		Sounds.play(self, "brush", -20.0, 2.0)
		var at := to_local(book.global_position) + Vector3(0, 0.25, 0)
		twinkle(at + Vector3(randf_range(-0.2, 0.2), 0.1, 0.1), 0.16)
		_picture(at)


## A little golden fish or a star flies up from the page.
func _picture(at: Vector3) -> void:
	var fish := HouseBits.show(HouseBits.flat("fishy", HouseBits.FISH, Toys.NOTES.pick_random(), true), 0.05, self)
	fish.position = at
	var fly := fish.create_tween()
	fly.set_parallel()
	fly.tween_property(fish, "position", at + Vector3(randf_range(-0.4, 0.4), 0.85, 0.2), 1.3).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)
	fly.tween_property(fish, "scale", Vector3.ONE * 0.24, 0.5)
	fly.tween_property(fish, "scale", Vector3.ONE * 0.01, 0.4).set_delay(0.9)
	fly.chain().tween_callback(fish.queue_free)


func leave(who: Resident, _slot: Node3D) -> void:
	who.wings = 0.0
	who.watch = Vector2.INF


func play() -> void:
	for i in 4:
		var there := _loose[i]
		var dance := there.create_tween()
		dance.tween_interval(0.09 * i)
		dance.tween_callback(func() -> void: hop(there, 0.12, 0.35))
	_whirl = 1.0
	_wind = 1.0
	hop(_clock, 0.16)
	hop(_plant, 0.10)
	Sounds.play(self, "bell", -15.0, 1.6)
	Sounds.play(self, "shake", -16.0, 1.4)
	puff(Vector3(0, 1.0, 0.35), 14, Color("#e8dcc4"), 0.05, 1.5, -1.0)  # dust
	_picture(Vector3(-0.3, 0.9, 0.4))
	_picture(Vector3(0.3, 0.9, 0.4))
	super()
