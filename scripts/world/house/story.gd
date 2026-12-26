class_name FurnitureStory
extends Furniture
## A piece that tells a little story when it is tapped. The whole story is a function of one clock: begin() winds it up, live() moves the parts
## by it, past(2.4) is true once at that second. So nothing is left half done when the player taps again or takes the piece away.

## The clock stops here: nothing is going on.
const NEVER := 1000.0

## Seconds since the story began.
var clock := NEVER
var _was := NEVER
## Where the parts are when nothing happens.
var rest: Dictionary[Node3D, Vector3] = {}
var _chew: Dictionary[Node3D, float] = {}
var _flights: Dictionary[Node3D, Tween] = {}


func _process(delta: float) -> void:
	_was = clock
	clock = minf(clock + delta, NEVER)
	super(delta)


func begin() -> void:
	clock = 0.0
	_was = 0.0
	for food: Node3D in _flights:
		_flights[food].kill()
		food.hide()


## The story still runs: seconds = how long it is.
func telling(seconds: float) -> bool:
	return clock < seconds


## Once, in the frame when the clock goes over this second.
func past(second: float) -> bool:
	return _was <= second and clock > second


## 0 -> 1 -> 0 between two seconds of the story, with soft edges.
func swell(from: float, to: float, edge := 0.25) -> float:
	return smoothstep(from, from + edge, clock) * (1.0 - smoothstep(to - edge, to, clock))


## 0..1: how far the clock is between two seconds.
func way(from: float, to: float) -> float:
	return clampf((clock - from) / (to - from), 0.0, 1.0)


## A moving part; remembers where it rests.
func part(what: String) -> Node3D:
	var out := node(what)
	rest[out] = out.position
	return out


## A part of any size from nothing on.
static func size_of(what: Node3D, big: float) -> void:
	what.visible = big > 0.01
	what.scale = Vector3.ONE * maxf(big, 0.01)


## True in one frame of every beat of a visit.
static func beat(t: float, delta: float, every: float, first := 0.8) -> bool:
	return t >= first and fmod(t - first, every) < delta


## The penguin that has arrived at this place; null = nobody (or still on the way).
func here(slot: Node3D) -> Resident:
	var who := user_of(slot)
	return who if who and not who.steps.is_empty() and who.steps[0].has("act") else null


## Somebody has arrived anywhere.
func used() -> bool:
	for list: Array[Node3D] in [sits, stands]:
		for slot in list:
			if here(slot):
				return true
	return false


## Its beak in the space of the piece.
func beak_of(who: Resident) -> Vector3:
	return to_local(who.beak_position())


## A copy of a part for somebody to wear; hidden until it is needed.
func copy_of(what: Node3D) -> Node3D:
	var out := what.duplicate() as Node3D
	add_child(out)
	out.hide()
	return out


## The place on top of the head, in the space of the piece.
func top_of(who: Resident) -> Vector3:
	return on(who, Vector3(0, who.tall() - 0.05, 0.02))


## A point of a penguin (measured on one that stands upright), in the space of the piece.
func on(who: Resident, at: Vector3) -> Vector3:
	return to_local(who.global_transform * (Basis.from_euler(Vector3(who.lean.x, 0, -who.lean.y)) * at))


# --- food ---

## The part flies in a high bow into the beak of the penguin at this place, turning over once. False = nobody is hungry here.
func feed(food: Node3D, slot: Node3D, from: Vector3, high := 0.6, long := 0.6) -> bool:
	var who := here(slot)
	if who == null:
		return false
	if _flights.has(food):
		_flights[food].kill()
	size_of(food, 1.0)
	var fly := food.create_tween()
	_flights[food] = fly
	fly.tween_method(_fly.bind(food, to_global(from), who.beak_position(), high), 0.0, 1.0, long)
	fly.tween_callback(_eaten.bind(food, slot))
	return true


func _fly(k: float, food: Node3D, from: Vector3, to: Vector3, high: float) -> void:
	food.global_position = from.lerp(to, k) + Vector3(0, high * 4.0 * k * (1.0 - k), 0)
	food.rotation.x = -TAU * k
	food.scale = Vector3.ONE * (1.0 - 0.35 * k)


func _eaten(food: Node3D, slot: Node3D) -> void:
	puff(to_local(food.global_position), 7, Color("#f0c987"), 0.028, 1.6)
	food.hide()
	food.rotation.x = 0.0
	_chew[slot] = time + 0.9
	var who := user_of(slot)
	if who:
		Sounds.play(self, "munch", -10.0, who.pitch)
		MenuBay.hearts(house, who, 1)


## The beak goes while there is something in it.
func munching(who: Resident, slot: Node3D) -> void:
	var left: float = _chew.get(slot, 0.0) - time
	if left > 0.0:
		who.beak = maxf(0.0, sin(time * 15.0)) * 0.8
	elif left > -0.1:
		who.beak = 0.0


func at_work(who: Resident, slot: Node3D, _t: float, _delta: float) -> void:
	munching(who, slot)


func leave(who: Resident, _slot: Node3D) -> void:
	who.beak = 0.0
	who.wings = 0.0
	who.lean = Vector2.ZERO


# --- water and steam ---

## Drops or steam that run for a while: flow() turns them on and off.
func spray(at: Vector3, amount: int, color: Color, size: float, life: float, speed: float, fall: float, wide := Vector3(0.05, 0, 0.05), to: Node3D = null) -> CPUParticles3D:
	var out := CPUParticles3D.new()
	out.mesh = Puff.ball(color, size)
	out.emitting = false
	out.amount = amount
	out.lifetime = life
	out.direction = Vector3.UP if fall >= 0.0 else Vector3.DOWN
	out.spread = 12.0
	out.initial_velocity_min = speed * 0.7
	out.initial_velocity_max = speed
	out.gravity = Vector3(0, fall, 0)
	out.scale_amount_min = 0.5
	out.scale_amount_max = 1.2
	out.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	out.emission_box_extents = wide
	out.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	out.position = at
	(to if to else self).add_child(out)
	return out


static func flow(what: CPUParticles3D, on: bool) -> void:
	if what.emitting != on:
		what.emitting = on
