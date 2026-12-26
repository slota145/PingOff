extends Furniture
## The boat bed goes to sea in its dreams: it always rocks a little, and a tap calls up waves and a flying fish.

const FISH := preload("res://assets/ui/tool_fish.png")

var _boat: Node3D
var _flag: Node3D
var _pillow: Node3D
var _flat: Node3D
var _full: Node3D
var _sea := 0.0
var _next := 0.0


func setup() -> void:
	stay = Vector2(9.0, 15.0)
	_boat = node("Body")
	_flag = node("Flag")
	_pillow = node("Pillow")
	_flat = node("Quilt")
	_full = node("QuiltUp")
	_full.hide()


func live(delta: float) -> void:
	var who := user_of(lies[0])
	var asleep := who != null and who.stance == "lie"
	_flat.visible = not asleep
	_full.visible = asleep
	if asleep:
		_full.scale = Vector3(1.0, clampf(float(Penguin.SHAPES[who.species]["body"].x) / 0.43, 0.93, 1.18) + 0.03 * sin(time * 1.5), 1.0)
	_sea = move_toward(_sea, 0.0, delta * 0.22)
	var waves := (0.10 if asleep else 0.0) + smoothstep(0.0, 0.5, _sea)
	_boat.rotation = Vector3(0.10 * waves * sin(time * 2.1), 0, 0.15 * waves * sin(time * 1.6 + 0.8))
	_boat.position.y = 0.17 * waves * (1.0 + sin(time * 2.1 + 1.0)) * 0.5
	_flag.rotation.y = (0.16 + 0.3 * _sea) * sin(time * (2.4 + 5.0 * minf(_sea, 0.5)))
	_flag.scale.x = 1.0 + 0.06 * sin(time * 5.3)
	if _sea > 0.25:  # spray on both sides
		_next -= delta
		if _next <= 0.0:
			_next = 0.42
			var side := 1.0 if sin(time * 1.6 + 0.8) < 0.0 else -1.0
			puff(Vector3(0.95 * side, 0.12, randf_range(-0.8, 0.9)), 12, Color("#8fd6f2"), 0.065, 2.7)


func arrive(who: Resident, _slot: Node3D) -> void:
	_sea = maxf(_sea, 0.35)
	Sounds.play(self, "coo", -12.0, who.pitch * 0.9)


func at_work(who: Resident, _slot: Node3D, t: float, delta: float) -> void:
	who.eyes = "happy" if _sea > 0.3 else "sleep"
	if fmod(t, 2.8) < delta and t > 1.0 and _sea <= 0.3:  # it dreams of bubbles
		puff(Vector3(0.1, 1.3, -0.8), 3, Color("#bfe9ff"), 0.06, 0.8, 0.9)


func play() -> void:
	_sea = 1.0
	hop(_pillow, 0.28)
	Sounds.play(self, "ship_horn", -15.0, 1.5)
	Sounds.play(self, "splash", -11.0, 0.9)
	_fly_over()
	super()


## A fish jumps out of the sea on one side and dives in on the other.
func _fly_over() -> void:
	var side := 1.0 if randf() < 0.5 else -1.0
	var fish := Sprite3D.new()
	fish.texture = FISH
	fish.pixel_size = 0.0030
	fish.flip_h = side < 0.0
	fish.position = Vector3(1.35 * side, 0.05, 0.55)
	add_child(fish)
	fish.scale = Vector3.ONE * 0.2
	var fly := fish.create_tween()
	fly.tween_interval(0.35)
	fly.tween_callback(func() -> void: puff(fish.position, 14, Color("#8fd6f2"), 0.06, 3.0))
	fly.tween_method(func(k: float) -> void:
		fish.position = Vector3(1.35 * side * (1.0 - 2.0 * k), 0.05 + 6.4 * k * (1.0 - k), 0.55)
		fish.rotation.z = side * (0.9 - 1.8 * k) * -1.0
		fish.scale = Vector3.ONE * minf(1.0, 0.2 + 4.0 * minf(k, 1.0 - k)), 0.0, 1.0, 1.05)
	fly.tween_callback(func() -> void:
		puff(fish.position, 16, Color("#8fd6f2"), 0.06, 3.0)
		Sounds.play(self, "splash", -13.0, 1.3))
	fly.tween_callback(fish.queue_free)
