extends Furniture
## The fridge: cold mist, and a fish that jumps out for the hungry one.

const FISH := preload("res://assets/ui/tool_fish.png")

var _door: Node3D
var _small: Node3D
var _open := 0.0
var _until := 0.0


func setup() -> void:
	stay = Vector2(3.4, 4.2)
	_door = node("Door")
	_small = node("DoorUp")


func live(delta: float) -> void:
	_open = lerpf(_open, 1.0 if time < _until else 0.0, 1.0 - exp(-8.0 * delta))
	_door.rotation.y = 1.75 * _open  # the hinges are on the right
	_small.rotation.y = 0.5 * _open * _open


func open(long: float) -> void:
	if time >= _until:
		Sounds.play(self, "creak", -14.0, 1.4)
		puff(Vector3(0, 0.5, 0.6), 16, Color("#eaf8ff"), 0.10, 1.4, 0.4)
	_until = time + long


func arrive(who: Resident, _slot: Node3D) -> void:
	open(1.7)
	var fish := Sprite3D.new()
	fish.texture = FISH
	fish.pixel_size = 0.0026
	fish.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	add_child(fish)
	fish.position = Vector3(0, 0.9, 0.5)
	var beak := to_local(who.global_position) + Vector3(0, who.tall() * 0.72, -0.25)
	var fly := fish.create_tween()
	fly.tween_interval(0.5)
	fly.tween_property(fish, "position", fish.position.lerp(beak, 0.5) + Vector3(0, 1.1, 0), 0.32).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	fly.tween_property(fish, "position", beak, 0.28).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	fly.tween_callback(func() -> void: Sounds.play(self, "munch", -7.0))
	fly.tween_property(fish, "scale", Vector3.ONE * 0.05, 0.5)
	fly.tween_callback(fish.queue_free)


func at_work(who: Resident, _slot: Node3D, t: float, _delta: float) -> void:
	who.beak = maxf(0.0, sin(t * 14.0)) if t > 1.0 and t < 2.4 else 0.0


func leave(who: Resident, _slot: Node3D) -> void:
	who.beak = 0.0
	MenuBay.hearts(house, who, 1)


func play() -> void:
	open(1.6)
	super()
