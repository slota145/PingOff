class_name Resident
extends Penguin
## A penguin living in the enclosure: does what is on its list of steps, one after another.
## A step is a dictionary with one of:
##   way: points to follow, speed, stance
##   wait: seconds, stance, eyes
##   jump: a place to land, high, time
##   trick: name
##   face: angle to turn to on the spot
##   call: Callable
##   act: Callable(time, delta) -> true when finished: moves the penguin itself (toys)
## An empty list makes the penguin ask for a new plan (signal bored).

signal bored(who: Resident)

## For so many seconds after a care the penguin stays clean, tidy and full, and does not ask for the same again.
const CONTENT := 240.0

## Bubbles disappear while the player looks after one penguin.
static var wishes_shown := true

var steps: Array[Dictionary] = []
## Taken by the player's care: does not follow its list.
var held := false
## Wish shown in the bubble: hand, sponge, brush, fish or nothing.
var wish := ""
var bubble: Sprite3D
## When it was looked after with each tool (seconds of the running game).
var cared: Dictionary[String, float] = {}
## In the water, on the slide or climbing: not a moment for wishes and pranks.
var away := false
## Something it holds in the beak: gone when it has to do something else.
var carried: Node3D
## The toy it plays with or goes to.
var toy := ""
## A tiny copy that follows it (three snow stars).
var mini: Mini
var _was := Vector3.INF
var _moved := false
var _acting := 0.0
var _started := false
var _left := 0.0
var _index := 0
var _jump_from := Vector3.ZERO


func _ready() -> void:
	super()
	playful = false
	bubble = Sprite3D.new()
	bubble.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	bubble.pixel_size = 0.0040
	bubble.no_depth_test = true
	bubble.render_priority = 5
	bubble.hide()
	add_child(bubble)


func _process(delta: float) -> void:
	super(delta)
	_moved = not position.is_equal_approx(_was)
	_was = position
	bubble.visible = wish != "" and not held and wishes_shown and (not away or swimming())
	bubble.position = Vector3(0, tall() + 0.62 + sin(_time * 3.0) * 0.05, 0)
	if held:
		return
	if steps.is_empty():
		bored.emit(self)
	if not steps.is_empty() and _do(steps[0], delta):
		_next()


func _next() -> void:
	steps.pop_front()
	_started = false


## Forgets the plans and stands up.
func stop() -> void:
	if is_instance_valid(carried):
		carried.queue_free()
	steps.clear()
	calm()
	_started = false
	away = false
	toy = ""
	rotation = Vector3(0, rotation.y, 0)
	scale = Vector3.ONE
	show()
	wings = 0.0
	beak = 0.0
	watch = Vector2.INF
	waddle = 0.0
	lean = Vector2.ZERO
	stance = "stand"
	eyes = "open"


## Whether it is dirty, ruffled or hungry (the name of the tool that helps).
func needs(care: String) -> bool:
	return wish == care or Time.get_ticks_msec() / 1000.0 - cared.get(care, -INF) > CONTENT


## On its feet or on its belly, going its own way over the snow (not in a leap, not in a toy).
func on_ground() -> bool:
	return visible and not away and not held and toy == "" and stance in ["stand", "belly", "nap"] \
		and (steps.is_empty() or not (steps[0].has("jump") or steps[0].has("act")))


func walking() -> bool:
	return on_ground() and not steps.is_empty() and steps[0].has("way")


## Has not moved since the last frame.
func still() -> bool:
	return not _moved


func swimming() -> bool:
	return stance in ["swim", "float"]


func make_wish(what: String) -> void:
	wish = what
	if what != "":
		bubble.texture = load("res://assets/ui/wish_%s.png" % what)


## Works on a step; true when it is finished.
func _do(step: Dictionary, delta: float) -> bool:
	var first := not _started
	_started = true
	if step.has("way"):
		return _follow(step, delta, first)
	if step.has("wait"):
		if first:
			_left = step.wait
			waddle = 0.0
			lean = Vector2.ZERO
			stance = step.get("stance", "stand")
			eyes = step.get("eyes", "open")
		_left -= delta
		if _left <= 0.0:
			eyes = "open"
			return true
		return false
	if step.has("jump"):
		return _leap(step, delta, first)
	if step.has("trick"):
		if first:
			waddle = 0.0
			lean = Vector2.ZERO
			stance = "stand"
			trick(step.trick)
		return not busy
	if step.has("face"):
		if first:
			calm()
			lean = Vector2.ZERO
			stance = "stand"
		var left := angle_difference(rotation.y, float(step.face))
		var turn := signf(left) * minf(absf(left), 3.6 * delta)
		rotation.y += turn
		waddle = 1.0 if absf(left - turn) > 0.02 else 0.0
		return waddle == 0.0
	if step.has("act"):
		if first:
			calm()
			_acting = 0.0
			waddle = 0.0
			lean = Vector2.ZERO
			stance = "stand"
		_acting += delta
		return (step.act as Callable).call(_acting, delta)
	if step.has("call"):
		(step.call as Callable).call()
	return true


func _follow(step: Dictionary, delta: float, first: bool) -> bool:
	var way: PackedVector3Array = step.way
	if first:
		calm()
		_index = 0
		stance = step.get("stance", "stand")
		eyes = step.get("eyes", "open")
	if _index >= way.size():
		return true
	var walking := stance == "stand"
	waddle = move_toward(waddle, 1.0 if walking else 0.0, delta * 5.0)
	var go: float = float(step.get("speed", 1.0)) * delta
	while go > 0.0 and _index < way.size():
		var to := way[_index] - position
		if to.length() <= go:
			go -= to.length()
			position = way[_index]
			_index += 1
			continue
		var flat := Vector2(to.x, to.z)
		if flat.length() > 0.01:
			rotation.y = lerp_angle(rotation.y, atan2(to.x, to.z), 1.0 - exp(-9.0 * delta))
			if stance == "belly":
				lean.x = lerpf(lean.x, atan2(-to.y, flat.length()), 1.0 - exp(-9.0 * delta))
		position += to.normalized() * go
		walked += go
		go = 0.0
	if _index < way.size():
		return false
	if stance == "belly":
		lean = Vector2.ZERO
	return true


func _leap(step: Dictionary, delta: float, first: bool) -> bool:
	var to: Vector3 = step.jump
	var time: float = step.get("time", 0.55)
	if first:
		calm()
		_left = time
		_jump_from = position
		waddle = 0.0
		lean = Vector2.ZERO
		stance = "stand"
		eyes = "open"
	_left -= delta
	var t := clampf(1.0 - _left / time, 0.0, 1.0)
	position = _jump_from.lerp(to, t) + Vector3.UP * sin(t * PI) * float(step.get("high", 0.7))
	wings = sin(t * PI) * 0.9
	if Vector2(to.x - _jump_from.x, to.z - _jump_from.z).length() > 0.05:
		rotation.y = lerp_angle(rotation.y, atan2(to.x - _jump_from.x, to.z - _jump_from.z), 1.0 - exp(-14.0 * delta))
	if t < 1.0:
		return false
	wings = 0.0
	return true
