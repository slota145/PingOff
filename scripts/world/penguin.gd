class_name Penguin
extends Node3D
## A penguin that breathes, blinks, looks around and does tricks. Moves the parts of any model made by
## tools/blender/penguins.py; every species has the same part names. The pose of every frame is a sum of numbers
## (PenguinMove.Channel): the trick + the steps + the stance + small living things, so nothing ever drifts.

signal tapped
## It has begun its big number.
signal showing(who: Penguin)

## Tricks after a tap (next to the signature one) and what penguins do when nobody touches them.
const TRICKS: Array[String] = ["hop", "flap", "spin", "wobble", "dance", "wave", "sneeze", "slip", "flop"]
const QUIET: Array[String] = ["stretch", "scratch", "preen", "admire", "wave", "wobble", "flap"]
const WING_LIFT := 1.9
## Light and adaptive penguins: metres (at a usual lens) beyond which the light twin is shown, and how much nearer the full one comes back.
const LIGHT_FROM := 8.0
const LIGHT_BACK := 1.5
## Beyond these distances their pose is made in every 2nd and 3rd frame only.
const EVERY_2ND := 12.0
const EVERY_3RD := 20.0
## Height of the point around which the body bends.
const HIPS := 0.12

## Sizes and colours written by tools/blender/penguins.py: body (radius, half height, pear), full (how barrel-like), head radius, height of
## the head's middle, height of the top with a hat.
static var SHAPES: Dictionary = _load_shapes()

## Which model (see Catalog).
@export var species := "kaniek"
## Voice height: small penguins squeak.
@export var pitch := 1.0
## Height of the middle and radius of the touch area, in metres.
@export var touch_height := 0.7
@export var touch_radius := 0.6
## Does small tricks when nobody touches it.
@export var playful := true
## Set before it enters the scene. light: the light twin only (tools/blender/light.py: a fifth of the triangles, a quarter of the draw calls,
## looks the same from about 6 m). It wears no clothes from eggs.
@export var light := false
## Set before it enters the scene: the full model near the camera, the light twin far from it. part() is always the full one.
@export var adaptive := false
## From how far an adaptive penguin shows its light twin (games seen from high above want it nearer).
var light_from := LIGHT_FROM

## How the body is held: stand, belly, swim, float, nap, sit (the bottom where the feet were, legs in front) or lie (on the back, the head behind). Anything but standing ends a trick.
var stance := "stand":
	set(value):
		if value != stance and value != "stand":
			calm()
		stance = value
## open, happy (laughing arcs) or sleep.
var eyes := "open"
## 0..1: how much the feet and the whole body waddle; the steps follow the way walked, so the feet do not slide.
var waddle := 0.0
var walked := 0.0
## Extra lean of the whole body: x forward, y to the side (a slope, a caress).
var lean := Vector2.ZERO
## Where to look while busy with something, instead of looking around.
var watch := Vector2.INF
## Wing lift 0..1, beak opening 0..1 (on top of what the current trick does).
var wings := 0.0
var beak := 0.0
## 0..1: both wings hold something in front of the belly.
var carry := 0.0

## Nobody can see it: only time goes by, no part moves (the phone has enough to do).
var unseen := false
## In how many frames one pose is made (light and adaptive penguins far from the camera or outside the picture).
var every := 1
## Doing a trick.
var busy := false
## Clothes from eggs it has on (wear.gd).
var clothes: Dictionary[String, Node3D] = {}
## Snow stars (Catalog.SNOW). With two of them the signature trick becomes a big number.
var snow := 0
## The last trick and how many there have been (mini.gd copies them).
var doing := ""
var tricks := 0
## Grows for the big number.
var _stage: Node3D
var _grow: Tween
var _parts: Dictionary[String, Node3D] = {}
var _pose: Node3D
var _stance: Node3D
var _time := randf() * 10.0
var _next_blink := randf_range(0.5, 3.0)
var _blink := 0.0
var _next_trick := randf_range(4.0, 9.0)

# looking around: yaw, pitch, tilt of the head
var _next_look := 0.5
var _look := Vector3.ZERO
var _look_goal := Vector3.ZERO
# weight on one leg: -1 right .. 1 left
var _next_shift := randf_range(1.0, 4.0)
var _shift := 0.0
var _shift_goal := 0.0
var _next_twitch := 3.0
var _twitch := 0.0

# walking
var _size := 1.0
var _phase := 0.0
var _walked_before := 0.0
var _yaw_before := 0.0
var _speed := 0.0
var _reach := 0.0
var _waddle := 0.0

# how far each stance has been taken, 0..1
var _belly := 0.0
var _swim := 0.0
var _float := 0.0
var _nap := 0.0
var _sit := 0.0
var _lie := 0.0

# the trick: its pose, and the pose it was cut off in, fading away
var _move: PenguinMove
var _move_time := 0.0
var _trick := PackedFloat32Array()
var _from := PackedFloat32Array()
var _fade := 0.0
var _fade_time := 0.2
## What it has brought along for this trick.
var _gear: DanceGear
## Everything added up: the numbers of PenguinMove.Channel.
var _c := PackedFloat32Array()

# the models: the full one and the light twin (one of them may be missing), and which is moved now
var _full: PenguinRig
var _light: PenguinRig
var _rig: PenguinRig
var _look_at_camera := 0
var _keep_full := 0
var _hung := 0
var _carrying := false
var _bared := -1  # does it wear something instead of its own hat or scarf: not known yet, no, yes
var _saved := 0.0
## (not from randi(): that would change the luck of everything that comes later)
var _beat := get_instance_id() % 6

# the parts of that model and where they rest: left, right
var _body: Node3D
var _head: Node3D
var _jaw: Node3D
var _wing: Array[Node3D] = []
var _foot: Array[Node3D] = []
var _eye: Array[Node3D] = []
var _happy: Array[Node3D] = []
var _body_at: Vector3
var _head_at: Vector3
var _jaw_rest: Transform3D
var _wing_rest: Array[Transform3D] = []
var _foot_rest: Array[Transform3D] = []
var _eye_rest: Array[Transform3D] = []
var _happy_rest: Array[Transform3D] = []
var _face := ""
var _sways: Array[PenguinSway] = []
# propellers, flames, and things held in a wing: node, how it rests, and for the last ones the wing
var _spins: Array[Node3D] = []
var _flames: Array[Node3D] = []
var _holds: Array[Node3D] = []
# hinges (wings on a back, a visor) and how they rest
var _flaps: Array[Node3D] = []
var _flap_rest: Array[Basis] = []
var _hold_rest: Array[Basis] = []
## Things that come and go in tricks (Channel.PROP): node, in which states it is seen.
var _props: Array[Node3D] = []
var _prop_states := PackedStringArray()
var _prop := -1
var _spin_time := 0.0
# the head follows the body a moment later
var _late := Vector3.ZERO


static func _load_shapes() -> Dictionary:
	var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://assets/models/penguins.json"))
	for species: String in data:
		var shape: Dictionary = data[species]
		shape["body"] = Vector3(shape.body[0], shape.body[1], shape.body[2])
		shape["back"] = Color(str(shape.back))
		shape["belly"] = Color(str(shape.belly))
	return data


func _ready() -> void:
	_pose = Node3D.new()
	_stance = Node3D.new()
	_stage = Node3D.new()
	add_child(_stage)
	_stage.add_child(_stance)
	_stance.add_child(_pose)
	if light and not adaptive:
		_light = PenguinRig.new(species, true)
		_pose.add_child(_light.model)
	else:
		_full = PenguinRig.new(species, false)
		_pose.add_child(_full.model)
		if adaptive:
			_light = PenguinRig.new(species, true)
			_light.model.visible = false
			_pose.add_child(_light.model)
	var first := _full if _full else _light
	_parts = first.parts
	_body_at = _parts["Body"].position
	_head_at = _parts["Head"].position
	_jaw_rest = _parts["Jaw"].transform
	for i in 2:
		_wing_rest.append(first.wing[i].transform)
		_foot_rest.append(first.foot[i].transform)
	_use(first)
	for numbers: PackedFloat32Array in [_trick, _from, _c]:
		numbers.resize(PenguinMove.Channel.COUNT)
	_size = float(SHAPES[species]["head_z"]) / 1.2
	_walked_before = walked
	_yaw_before = rotation.y


## Moves the parts of this model from now on.
func _use(rig: PenguinRig) -> void:
	_rig = rig
	_body = rig.parts["Body"]
	_head = rig.parts["Head"]
	_jaw = rig.parts["Jaw"]
	_wing = rig.wing
	_foot = rig.foot
	_eye = rig.eye
	_happy = rig.happy
	_eye_rest = rig.eye_rest
	_happy_rest = rig.happy_rest
	_sways = rig.sways
	_spins = rig.spins
	_flames = rig.flames
	_flaps = rig.flaps
	_flap_rest = rig.flap_rest
	_holds = rig.holds
	_hold_rest = rig.hold_rest
	_props = rig.props
	_prop_states = rig.prop_states
	_prop = -1
	_face = ""


# --- many penguins at once: the light twin, and fewer poses far away ---

## Is the light twin seen now?
func is_light() -> bool:
	return _rig != null and _rig == _light


## Has a hat taken the place of its own hat or hair?
func is_bared() -> bool:
	return _full != null and _full.bared()


## An adaptive penguin shows this model now (it chooses by itself again after a few frames).
func show_light(on: bool) -> void:
	if not adaptive or _full == null or on == is_light():
		return
	if on:
		_light.take_over(_full)
	else:
		_full.take_over(_light)
	_light.model.visible = on
	_full.ghost(on)
	_carrying = on and _full.model.visible
	_hung = _full.count()
	_use(_light if on else _full)
	if on:
		_carry()


## Before clothes are put on or taken off: they are fitted to the full model. False: this penguin has only the light one.
func ready_to_dress() -> bool:
	if _full == null:
		return false
	if adaptive:
		show_light(false)
		_keep_full = 4
		_bared = -1
	return true


## Dangling and spinning parts of clothes stay alive while the light twin is seen.
func _carry() -> void:
	_sways = _light.sways.duplicate()
	for sway in _full.sways:
		if not _full.owns(sway.node):
			_sways.append(sway)
	_spins = _light.spins.duplicate()
	for node in _full.spins:
		if not _full.owns(node):
			_spins.append(node)
	_flames = _light.flames.duplicate()
	for node in _full.flames:
		if not _full.owns(node):
			_flames.append(node)


## Looks where the camera is: chooses the model and how often a pose is made.
func _settle() -> void:
	var camera := get_viewport().get_camera_3d()
	if camera == null:
		every = 1
		return
	var middle := global_position + Vector3(0, touch_height, 0)
	var away := camera.global_position.distance_to(middle)
	if camera.projection == Camera3D.PROJECTION_PERSPECTIVE:
		away *= tan(deg_to_rad(camera.fov) * 0.5) / 0.7  # a zoom brings it nearer
	every = 1 if away < EVERY_2ND else 2 if away < EVERY_3RD else 3
	if away > 3.0:
		for wall in camera.get_frustum():
			if wall.distance_to(middle) > 2.5:  # (its shadow may still be seen)
				every = 4
				break
	if not adaptive:
		return
	if is_light():
		if away < light_from - minf(LIGHT_BACK, light_from * 0.2):
			show_light(false)
		elif _full.count() != _hung:  # somebody has hung something on it or taken it away
			_hung = _full.count()
			_full.ghost(true)
			_carrying = _full.model.visible
			_carry()
	elif away > light_from:
		if _bared < 0:
			_bared = int(_full.bared())
		if _bared == 0:  # (the light twin has its own hat melted in)
			show_light(true)


## The time for this frame's pose, or below zero: no pose now.
func _thrift(delta: float) -> float:
	_look_at_camera -= 1
	if _keep_full > 0:
		_keep_full -= 1
	elif _look_at_camera <= 0:
		_look_at_camera = 6
		_settle()
	_beat += 1
	_saved += delta
	if _beat % every != 0:
		return -1.0
	delta = _saved
	_saved = 0.0
	return delta


func _process(delta: float) -> void:
	if _light:
		delta = _thrift(delta)
		if delta < 0.0:
			return
	_time += delta
	_look_around(delta)
	if playful and not busy:
		_next_trick -= delta
		if _next_trick <= 0.0:
			trick(QUIET.pick_random())
	_play(delta)
	if unseen:
		_walked_before = walked
		_yaw_before = rotation.y
		return
	_c = _trick.duplicate()
	_walk(delta)
	_hold(delta)
	_idle()
	_apply(delta)
	for sway in _sways:
		sway.move(delta, self)
	if _carrying:  # clothes hang on the full model
		for hook in PenguinRig.HOOKS:
			_parts[hook].transform = _light.parts[hook].transform


## Clothes from eggs (wear.gd): their dangling, spinning and burning parts move like the penguin's own. The node is already in its place.
func adopt(cloth: Node3D) -> void:
	ready_to_dress()
	for node: Node3D in cloth.find_children("Sway*", "Node3D", true, false):
		_sways.append(PenguinSway.new(node))
	for node: Node3D in cloth.find_children("Spin*", "Node3D", true, false):
		_spins.append(node)
	for node: Node3D in cloth.find_children("Flame*", "Node3D", true, false):
		_flames.append(node)


## Forgets the moving parts of clothes being taken off.
func release(cloth: Node3D) -> void:
	ready_to_dress()
	_sways.assign(_sways.filter(func(sway: PenguinSway) -> bool: return not cloth.is_ancestor_of(sway.node)))
	_spins.assign(_spins.filter(func(node: Node3D) -> bool: return not cloth.is_ancestor_of(node)))
	_flames.assign(_flames.filter(func(node: Node3D) -> bool: return not cloth.is_ancestor_of(node)))


# --- small living things: eyes, glances, weight ---

func _look_around(delta: float) -> void:
	_next_blink -= delta
	if _next_blink <= 0.0:
		_next_blink = 0.25 if randf() < 0.2 else randf_range(1.5, 4.5)  # sometimes twice
		_blink = 1.0
	_blink = maxf(0.0, _blink - delta * 7.0)
	_next_look -= delta
	if _next_look <= 0.0:
		if randf() < 0.3:  # something interesting: a quick look with the head tilted
			_next_look = randf_range(0.7, 1.4)
			_look_goal = Vector3(randf_range(0.45, 0.8) * (1.0 if randf() < 0.5 else -1.0), randf_range(-0.1, 0.2), randf_range(-0.28, 0.28))
		else:
			_next_look = randf_range(1.2, 3.5)
			_look_goal = Vector3(randf_range(-0.4, 0.4), randf_range(-0.14, 0.14), randf_range(-0.10, 0.10))
	var goal := _look_goal
	if watch != Vector2.INF:
		goal = Vector3(watch.x, watch.y, 0.0)
	elif busy or stance in ["nap", "lie"]:
		goal = Vector3.ZERO
	_look = _look.lerp(goal, 1.0 - exp(-8.0 * delta))
	_next_shift -= delta
	if _next_shift <= 0.0:
		_next_shift = randf_range(2.0, 5.0)
		_shift_goal = [-1.0, 0.0, 1.0].pick_random()
	_shift = lerpf(_shift, 0.0 if busy or waddle > 0.1 or stance != "stand" else _shift_goal, 1.0 - exp(-3.5 * delta))
	_twitch = maxf(0.0, _twitch - delta * 2.5)
	if stance == "nap":
		_next_twitch -= delta
		if _next_twitch <= 0.0:  # dreams about a fish
			_next_twitch = randf_range(2.5, 5.0)
			_twitch = 1.0


# --- tricks ---

## Does a trick by name (PenguinTricks.ALL); a new one cuts the previous off. "signature" is the own trick of the species.
func trick(what: String) -> void:
	calm()
	_next_trick = randf_range(5.0, 11.0)
	_move = PenguinTricks.find(what, species, SHAPES[species])
	busy = _move != null
	if busy and _move.gear != "" and _pose:
		_gear = DanceGear.new(_move.gear, SHAPES[species])
		_pose.add_child(_gear)
	doing = what
	tricks += 1
	if busy and snow >= 2 and what == "signature" and not unseen:
		_big_number()


## The signature trick of a penguin with two snow stars: it grows, its own pictures fly up, and everybody around looks.
func _big_number() -> void:
	var long := maxf(_move.length, 1.2)
	Sounds.play(self, "egg_upgrade", -9.0, pitch)
	Tracks.fountain(self, species, Vector3(0, tall() * 0.6, 0), 12, 3.4)
	if _grow:
		_grow.kill()
	_grow = create_tween()
	_grow.tween_property(_stage, "scale", Vector3.ONE * 1.4, 0.4).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	_grow.tween_interval(maxf(0.1, long * 0.55 - 0.4))
	_grow.tween_callback(func() -> void: Tracks.fountain(self, species, Vector3(0, tall() * 0.9, 0), 14, 4.2))
	_grow.tween_interval(maxf(0.1, long * 0.45 - 0.5))
	_grow.tween_callback(func() -> void:
		Sounds.play(self, "confetti", -8.0)
		Tracks.fountain(self, species, Vector3(0, tall(), 0), 26, 5.4))
	_grow.tween_property(_stage, "scale", Vector3.ONE, 0.5).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_IN_OUT)
	showing.emit(self)


## Ends the trick at once: the pose melts into whatever comes next.
func calm() -> void:
	if _c.is_empty():
		return  # not in the world yet
	if _grow and _grow.is_running():
		_grow.kill()
		_grow = create_tween()
		_grow.tween_property(_stage, "scale", Vector3.ONE, 0.25)
	for i in _from.size():
		_from[i] = _trick[i]
	# wings lifted from outside (a leap, a caress) come down in the same way
	_from[PenguinMove.Channel.LIFT_L] += wings * WING_LIFT
	_from[PenguinMove.Channel.LIFT_R] += wings * WING_LIFT
	_from[PenguinMove.Channel.JAW] += beak
	wings = 0.0
	beak = 0.0
	for turn: int in [PenguinMove.Channel.PITCH, PenguinMove.Channel.YAW, PenguinMove.Channel.ROLL, PenguinMove.Channel.SPIN, PenguinMove.Channel.WHIRL]:
		_from[turn] = wrapf(_from[turn], -PI, PI)
	_fade_time = clampf(0.16 + 0.12 * (absf(_from[PenguinMove.Channel.PITCH]) + absf(_from[PenguinMove.Channel.YAW])), 0.16, 0.45)
	_fade = 1.0
	_trick = _from.duplicate()
	_move = null
	_move_time = 0.0
	busy = false
	_put_away()


## The things of this trick are gone.
func _put_away() -> void:
	if is_instance_valid(_gear):
		_gear.hide()
		_gear.queue_free()
	_gear = null


func _play(delta: float) -> void:
	if _move == null and _fade <= 0.0:
		return
	if _move:
		var before := _move_time
		_move_time += delta
		if _move.squeak >= 0.0 and before < _move.squeak and _move_time >= _move.squeak:
			Sounds.play(self, "quack_2", -7.0, pitch * 1.45)
		for event in _move.events:
			if before <= event.when and _move_time > event.when:
				_happen(event)
		if _move_time >= _move.length:
			_move = null
			busy = false
			_put_away()
	if _move:
		_move.pose_at(_move_time, _trick)
	else:
		_trick.fill(0.0)
	if _fade > 0.0:
		_fade = maxf(0.0, _fade - delta / _fade_time)
		var left := smoothstep(0.0, 1.0, _fade)
		for i in _trick.size():
			_trick[i] = lerpf(_trick[i], _from[i], left)


func _happen(event: Dictionary) -> void:
	if event.has("sound"):
		Sounds.play(self, event.sound, event.volume, event.pitch)
		return
	var what: Dictionary = event.puff
	var at: Vector3 = what.get("at", Vector3.ZERO)
	if what.has("from"):
		at = global_transform.affine_inverse() * (part(what.from).global_transform * at)
	Puff.burst(self, at, what.get("amount", 12), what.get("spread", 40.0), what.get("speed", 3.0), what.get("color", Color.WHITE),
		what.get("size", 0.05), what.get("time", 0.8), what.get("way", Vector3.UP), what.get("fall", -9.0))


# --- walking, lying, swimming ---

## Steps as long as the way walked: a standing foot stays where it is on the ground, the other one swings forward.
func _walk(delta: float) -> void:
	var went := walked - _walked_before
	var turned := absf(angle_difference(_yaw_before, rotation.y)) * 0.22 if waddle > 0.0 else 0.0
	_walked_before = walked
	_yaw_before = rotation.y
	if delta <= 0.0:
		return
	_waddle = lerpf(_waddle, waddle, 1.0 - exp(-11.0 * delta))
	if _waddle < 0.002:
		_speed = 0.0
		return
	if waddle > 0.0:
		_speed = lerpf(_speed, clampf(went / delta, 0.0, 4.0), 1.0 - exp(-10.0 * delta))
	var stride := _size * (0.46 + 0.17 * _speed)
	_phase = fposmod(_phase + (went + turned) / stride, 1.0)
	_reach = lerpf(_reach, stride * 0.25 * went / maxf(went + turned, 0.0001), 1.0 - exp(-10.0 * delta))
	var run := smoothstep(1.4, 2.4, _speed)
	var side := sin(_phase * TAU)  # 1 = standing on the right foot
	var ahead := cos(_phase * TAU)  # 1 = right foot in front
	for i in 2:
		var step := fposmod(_phase + (0.5 if i == 0 else 0.0), 1.0)
		var to := PenguinMove.Channel.FOOT_LX if i == 0 else PenguinMove.Channel.FOOT_RX
		if step < 0.5:
			_c[to + 2] += _reach * (1.0 - 4.0 * step) * _waddle
		else:
			var swing := (step - 0.5) * 2.0
			_c[to + 1] += sin(swing * PI) * (0.075 + 0.05 * run) * _size * _waddle
			_c[to + 2] -= _reach * cos(swing * PI) * _waddle
			_c[to + 3] += sin(swing * TAU) * 0.42 * _waddle
	_c[PenguinMove.Channel.TILT] -= 0.135 * side * _waddle
	_c[PenguinMove.Channel.SHIFT_X] += 0.045 * _size * side * _waddle
	_c[PenguinMove.Channel.TWIST] -= 0.13 * ahead * _waddle
	_c[PenguinMove.Channel.SQUASH] += (absf(side) - 0.6) * 0.05 * _waddle
	_c[PenguinMove.Channel.BEND] += (0.03 + 0.15 * run) * _waddle
	_c[PenguinMove.Channel.COCK] += 0.10 * side * _waddle
	_c[PenguinMove.Channel.TURN] += 0.12 * ahead * _waddle
	_c[PenguinMove.Channel.NOD] -= 0.12 * run * _waddle
	var out := 0.22 + 0.55 * run
	_c[PenguinMove.Channel.LIFT_L] += (out + 0.20 * side) * _waddle
	_c[PenguinMove.Channel.LIFT_R] += (out - 0.20 * side) * _waddle
	_c[PenguinMove.Channel.FWD_L] += (0.22 * ahead - 0.5 * run) * _waddle
	_c[PenguinMove.Channel.FWD_R] += (-0.22 * ahead - 0.5 * run) * _waddle


## Moves the whole body smoothly into the current stance and lets the parts live in it.
func _hold(delta: float) -> void:
	var body: Vector3 = SHAPES[species]["body"]
	var turn := Vector3(lean.x, 0, -lean.y)
	var move := Vector3.ZERO
	match stance:
		"belly":
			turn.x += 1.36
			move = Vector3(0, PenguinTricks.lying(body, 1.36), -body.y)
		"swim":
			turn.x += 1.15
			turn.z += sin(_time * 3.4) * 0.10
			move = Vector3(0, body.x * 0.35 + sin(_time * 3.4) * 0.03, -body.y)
		"float":
			turn += Vector3(-1.30, 0, sin(_time * 0.9) * 0.10)
			move = Vector3(0, body.x * 0.28 + sin(_time * 1.8) * 0.04, body.y)
		"lie":  # the middle of the whole penguin comes over the point it lies on, the back on the ground
			turn.x -= 1.44
			move = Vector3(0, body.x * 0.80, tall() * 0.5)
	var quick := 1.0 - exp(-10.0 * delta)
	_stance.quaternion = _stance.quaternion.slerp(Quaternion.from_euler(turn), quick)
	_stance.position = _stance.position.lerp(move, quick)
	_belly = lerpf(_belly, 1.0 if stance == "belly" else 0.0, quick)
	_swim = lerpf(_swim, 1.0 if stance == "swim" else 0.0, quick)
	_float = lerpf(_float, 1.0 if stance == "float" else 0.0, quick)
	_nap = lerpf(_nap, 1.0 if stance == "nap" else 0.0, 1.0 - exp(-4.0 * delta))
	_sit = lerpf(_sit, 1.0 if stance == "sit" else 0.0, quick)
	_lie = lerpf(_lie, 1.0 if stance == "lie" else 0.0, quick)
	if carry > 0.002:
		_add_both(PenguinMove.Channel.LIFT_L, PenguinMove.Channel.LIFT_R, 0.30 * carry, 0.0)
		_add_both(PenguinMove.Channel.FWD_L, PenguinMove.Channel.FWD_R, 1.15 * carry, 0.0)
	if _sit > 0.002:  # legs in front, the soles to the viewer, toes that play a little
		_add_both(PenguinMove.Channel.FOOT_LZ, PenguinMove.Channel.FOOT_RZ, body.x * 0.62 * _sit, 0.0)
		_add_both(PenguinMove.Channel.FOOT_LY, PenguinMove.Channel.FOOT_RY, (0.06 + body.x * 0.12) * _sit, 0.0)
		_add_both(PenguinMove.Channel.FOOT_LX, PenguinMove.Channel.FOOT_RX, 0.05 * _sit, 0.0)
		_add_both(PenguinMove.Channel.FOOT_LP, PenguinMove.Channel.FOOT_RP, -0.95 * _sit, 0.10 * sin(_time * 2.6) * _sit)
		_c[PenguinMove.Channel.SQUASH] -= 0.05 * _sit
		_c[PenguinMove.Channel.BEND] -= 0.07 * _sit
		_add_both(PenguinMove.Channel.LIFT_L, PenguinMove.Channel.LIFT_R, 0.16 * _sit, 0.0)
	if _lie > 0.002:  # on a bed: wings beside the body, slow breath
		_add_both(PenguinMove.Channel.LIFT_L, PenguinMove.Channel.LIFT_R, 0.22 * _lie, 0.0)
		_c[PenguinMove.Channel.SQUASH] += 0.012 * sin(_time * 1.5) * _lie
		_c[PenguinMove.Channel.NOD] += 0.22 * _lie
	if _belly > 0.002:  # wings back, feet trailing, head up, small bumps of the ice
		var bump := sin(_time * 13.0) * 0.5 + sin(_time * 21.0) * 0.5
		_add_both(PenguinMove.Channel.LIFT_L, PenguinMove.Channel.LIFT_R, 0.30 * _belly, 0.10 * sin(_time * 5.0) * _belly)
		_add_both(PenguinMove.Channel.FWD_L, PenguinMove.Channel.FWD_R, -0.55 * _belly, 0.0)
		_add_both(PenguinMove.Channel.FOOT_LP, PenguinMove.Channel.FOOT_RP, 1.25 * _belly, 0.22 * sin(_time * 9.0) * _belly)
		_add_both(PenguinMove.Channel.FOOT_LZ, PenguinMove.Channel.FOOT_RZ, -0.12 * _belly, 0.0)
		_c[PenguinMove.Channel.NOD] -= (1.05 + 0.04 * bump) * _belly
		_c[PenguinMove.Channel.TILT] += 0.05 * sin(_time * 5.0) * _belly
		_c[PenguinMove.Channel.SQUASH] += (0.05 + 0.012 * bump) * _belly
	if _swim > 0.002:  # wings paddle in turn, feet kick
		var paddle := _time * 6.8
		_add_both(PenguinMove.Channel.LIFT_L, PenguinMove.Channel.LIFT_R, 0.85 * _swim, 0.55 * sin(paddle) * _swim)
		_add_both(PenguinMove.Channel.FWD_L, PenguinMove.Channel.FWD_R, -0.10 * _swim, 0.65 * cos(paddle) * _swim)
		_add_both(PenguinMove.Channel.FOOT_LP, PenguinMove.Channel.FOOT_RP, 1.15 * _swim, 0.55 * sin(paddle * 1.5) * _swim)
		_add_both(PenguinMove.Channel.FOOT_LZ, PenguinMove.Channel.FOOT_RZ, -0.10 * _swim, 0.09 * sin(paddle * 1.5) * _swim)
		_c[PenguinMove.Channel.TWIST] += 0.13 * sin(paddle) * _swim
		_c[PenguinMove.Channel.NOD] -= (0.98 + 0.05 * sin(paddle * 2.0)) * _swim
		_c[PenguinMove.Channel.TURN] -= 0.10 * sin(paddle) * _swim
	if _float > 0.002:  # a sunbather: wings wide, toes play in turn
		var toes := sin(_time * 2.2)
		_add_both(PenguinMove.Channel.LIFT_L, PenguinMove.Channel.LIFT_R, 0.85 * _float, 0.14 * sin(_time * 1.6) * _float)
		_add_both(PenguinMove.Channel.FOOT_LP, PenguinMove.Channel.FOOT_RP, (0.15 - 0.25 * absf(toes)) * _float, 0.35 * toes * _float)
		_c[PenguinMove.Channel.NOD] += 0.38 * _float
		_c[PenguinMove.Channel.COCK] += 0.10 * sin(_time * 0.7) * _float
	if _nap > 0.002:  # sits down, the head sinks and rises with the slow breath
		var breath := sin(_time * 1.5)
		var twitch := _twitch * sin(_twitch * 26.0)
		_c[PenguinMove.Channel.SQUASH] += (-0.09 + 0.022 * breath) * _nap
		_c[PenguinMove.Channel.TILT] += (0.09 + 0.02 * sin(_time * 0.75)) * _nap
		_c[PenguinMove.Channel.NOD] += (0.36 - 0.07 * breath) * _nap
		_c[PenguinMove.Channel.COCK] += (0.20 + 0.04 * twitch) * _nap
		_add_both(PenguinMove.Channel.FOOT_LX, PenguinMove.Channel.FOOT_RX, 0.04 * _nap, 0.0)
		_add_both(PenguinMove.Channel.FOOT_LP, PenguinMove.Channel.FOOT_RP, -0.10 * _nap, 0.16 * twitch * _nap)
		_add_both(PenguinMove.Channel.LIFT_L, PenguinMove.Channel.LIFT_R, -0.08 * _nap, 0.22 * twitch * _nap)


## The same number for both sides plus a difference between them.
func _add_both(left: int, right: int, same: float, other: float) -> void:
	_c[left] += same + other
	_c[right] += same - other


## Glances, breath, weight on one leg, and what others ask for (wings, beak).
func _idle() -> void:
	var still := 1.0 - maxf(maxf(_belly, _lie), maxf(_swim, _float))
	_c[PenguinMove.Channel.TURN] += _look.x
	_c[PenguinMove.Channel.NOD] -= _look.y
	_c[PenguinMove.Channel.COCK] += _look.z + sin(_time * 1.3) * 0.03
	_c[PenguinMove.Channel.TILT] += 0.05 * _shift
	_c[PenguinMove.Channel.SHIFT_X] -= 0.04 * _size * _shift
	_c[PenguinMove.Channel.COCK] -= 0.06 * _shift
	# the free foot rests on its toes
	_c[PenguinMove.Channel.FOOT_RP] += 0.22 * maxf(0.0, _shift)
	_c[PenguinMove.Channel.FOOT_LP] += 0.22 * maxf(0.0, -_shift)
	var lift := wings * WING_LIFT + 0.05 * sin(_time * 1.7) * still
	_add_both(PenguinMove.Channel.LIFT_L, PenguinMove.Channel.LIFT_R, lift, 0.0)
	_c[PenguinMove.Channel.JAW] = maxf(_c[PenguinMove.Channel.JAW], beak)


# --- the parts ---

func _apply(delta: float) -> void:
	_pose.transform = Transform3D(Basis.from_euler(Vector3(_c[PenguinMove.Channel.PITCH], _c[PenguinMove.Channel.YAW], _c[PenguinMove.Channel.ROLL])),
		Vector3(_c[PenguinMove.Channel.X], _c[PenguinMove.Channel.Y], _c[PenguinMove.Channel.Z]))
	if _c[PenguinMove.Channel.WHIRL] != 0.0:
		_pose.transform = Transform3D(Basis(Vector3.UP, _c[PenguinMove.Channel.WHIRL]), Vector3.ZERO) * _pose.transform

	# body, head and wings turn together around the hips; the feet stay on the ground
	var tall := 1.0 + _c[PenguinMove.Channel.SQUASH]
	var wide := 1.0 / sqrt(maxf(tall, 0.3))
	var hips := Vector3(_c[PenguinMove.Channel.SHIFT_X], HIPS, _c[PenguinMove.Channel.SHIFT_Z])
	var bent := Vector3(_c[PenguinMove.Channel.BEND], _c[PenguinMove.Channel.TWIST], _c[PenguinMove.Channel.TILT])
	var torso := Basis.from_euler(bent)
	var breath := sin(_time * (2.4 - 0.9 * _nap)) * (1.0 + _nap)
	_body.transform = Transform3D(torso * Basis.from_scale(Vector3(wide * (1.0 + breath * 0.012), tall * (1.0 - breath * 0.008), wide * (1.0 + breath * 0.012))),
		hips + torso * Vector3(0, (_body_at.y - HIPS) * tall, 0))

	_late = _late.lerp(bent, 1.0 - exp(-16.0 * delta))
	var drag := (_late - bent) * 0.55
	var nod := _c[PenguinMove.Channel.NOD] + drag.x
	var turn := Basis.from_euler(Vector3(nod, _c[PenguinMove.Channel.TURN] + drag.y, _c[PenguinMove.Channel.COCK] + drag.z))
	# a head bowed low also goes forward, or the beak would dig into the chest
	var neck := Vector3(_head_at.x, (_head_at.y - HIPS) * tall + breath * 0.006, _c[PenguinMove.Channel.REACH] + maxf(0.0, sin(nod)) * 0.10)
	_head.transform = Transform3D(torso * turn * Basis.from_scale(Vector3(lerpf(1.0, wide, 0.4), lerpf(1.0, tall, 0.4), lerpf(1.0, wide, 0.4))), hips + torso * neck)

	for i in 2:
		var side := -1.0 if i == 0 else 1.0
		var forward := _c[PenguinMove.Channel.FWD_L + i]
		var rest := _wing_rest[i]
		# the shoulder slides around the body, so that a wing does not cut through the belly or the back
		var around := forward * 0.52
		var from := absf(rest.origin.x) * (1.0 + 0.28 * absf(sin(around)))
		var shoulder := Vector3(side * cos(around) * from * wide, (rest.origin.y - HIPS) * tall, rest.origin.z + sin(around) * from * wide)
		_wing[i].transform = Transform3D(torso * Basis(Vector3.UP, -side * forward) * Basis(Vector3.BACK, side * _c[PenguinMove.Channel.LIFT_L + i]) * rest.basis,
			hips + torso * shoulder)
		var foot := PenguinMove.Channel.FOOT_LX if i == 0 else PenguinMove.Channel.FOOT_RX
		rest = _foot_rest[i]
		_foot[i].transform = Transform3D(rest.basis * Basis(Vector3.RIGHT, _c[foot + 3]),
			rest.origin + Vector3(side * _c[foot], _c[foot + 1] + maxf(0.0, sin(_c[foot + 3])) * 0.10, _c[foot + 2]))
	_spin_time += delta * (1.5 + 9.0 * _waddle + 14.0 * _belly)
	for node in _spins:
		node.basis = Basis(Vector3.UP, _spin_time + _c[PenguinMove.Channel.SPIN])
	for node in _flames:
		var flicker := 0.09 * sin(_time * 11.0) + 0.06 * sin(_time * 17.3)
		var high := maxf(0.2, 1.0 + flicker + _c[PenguinMove.Channel.FLAME])
		node.basis = Basis.from_scale(Vector3(1.0 + 0.25 * (high - 1.0) - flicker * 0.5, high, 1.0 + 0.25 * (high - 1.0) - flicker * 0.5))
		if node.name.begins_with("FlameBuzz"):  # wings of a bee: they whirr, now and then and always when it moves
			var whirr := maxf(clampf(_c[PenguinMove.Channel.FLAME] * 1.2, 0.0, 0.42), maxf(0.36 * maxf(_waddle, _swim), 0.30 * smoothstep(0.55, 0.8, sin(_time * 0.9)))) * (1.0 - 0.8 * _nap)
			node.basis = Basis(Vector3.UP, sin(_time * 78.0) * whirr * (1.0 if node.name.ends_with("L") else -1.0))
	for i in _flaps.size():
		var hinge := _c[PenguinMove.Channel.FLAME]
		if _flaps[i].name.begins_with("FlapWing"):  # beats a little all the time, quicker on the way, wide open when the penguin lifts its wings
			hinge += 0.07 * sin(_time * 2.1) + 0.16 * (_waddle + _swim + _belly) * sin(_time * 12.0) + 0.16 * (_c[PenguinMove.Channel.LIFT_L] + _c[PenguinMove.Channel.LIFT_R])
			hinge = clampf(hinge, -0.75, 0.95)
		_flaps[i].basis = _flap_rest[i] * Basis(Vector3.UP, hinge)
	for i in _holds.size():
		_holds[i].visible = _belly + _swim + _float + _lie < 0.35 and not (_move and _move.free_wings)
		var wing := 0 if _holds[i].get_parent() == _wing[0] else 1
		var upright := _wing[wing].basis.inverse() * torso * _wing_rest[wing].basis * _hold_rest[i]
		_holds[i].basis = Basis(upright.get_rotation_quaternion().slerp(_hold_rest[i].get_rotation_quaternion(), clampf(_c[PenguinMove.Channel.GRIP], 0.0, 1.0)))
	if not _props.is_empty():
		_show_props(roundi(_c[PenguinMove.Channel.PROP]))
	_jaw.transform = Transform3D(Basis(Vector3.RIGHT, minf(_c[PenguinMove.Channel.JAW], 1.3) * 0.55) * _jaw_rest.basis, _jaw_rest.origin)
	_show_face()
	if is_instance_valid(_gear):
		_gear.follow(self, _move_time)


func _show_props(state: int) -> void:
	for i in _props.size():
		if state != _prop:
			_props[i].visible = _prop_states[i].contains(str(state)) and not _props[i].get_meta("off", false)
		elif _props[i] in _holds:  # (these are shown and hidden above)
			_props[i].visible = _props[i].visible and _prop_states[i].contains(str(state))
	_prop = state


func _show_face() -> void:
	var face := eyes
	if _c[PenguinMove.Channel.SHUT] > 0.5:
		face = "sleep"
	elif _c[PenguinMove.Channel.JOY] > 0.5:
		face = "happy"
	if face != _face:
		_face = face
		for i in 2:
			_eye[i].visible = face == "open"
			_happy[i].visible = face != "open"
			var arc := _happy_rest[i]
			_happy[i].transform = Transform3D(Basis(Vector3.BACK, PI) * arc.basis, arc.origin) if face == "sleep" else arc
	if face == "open":
		var open := 1.0 - sin(_blink * PI) * 0.92
		for i in 2:
			_eye[i].transform = _eye_rest[i].scaled_local(Vector3(1.0, open, 1.0))


## Touched by the player: a quack, a trick and a few hearts.
func poke() -> void:
	trick("signature" if randf() < 0.35 else TRICKS.pick_random())
	quack()
	tapped.emit()


func quack() -> void:
	Sounds.play(self, ["quack_1", "quack_2"].pick_random(), -4.0, pitch * randf_range(0.93, 1.08))
	var mouth := create_tween()
	for i in 2:
		mouth.tween_property(self, "beak", 1.0, 0.06)
		mouth.tween_property(self, "beak", 0.0, 0.12)


## Whether a touch at this point of the screen hits the penguin.
func hit(camera: Camera3D, point: Vector2) -> bool:
	var middle := global_position + Vector3(0, touch_height, 0)
	if camera.is_position_behind(middle):
		return false
	var centre := camera.unproject_position(middle)
	var edge := camera.unproject_position(middle + camera.global_basis.x * touch_radius)
	var tall := camera.unproject_position(middle + Vector3(0, touch_height, 0))
	var offset := point - centre
	return Vector2(offset.x / centre.distance_to(edge), offset.y / centre.distance_to(tall)).length() <= 1.0


## Where a ray from the camera meets the body or the head: {part, at, out} in the space of that part; empty = missed.
func touch_point(from: Vector3, direction: Vector3) -> Dictionary:
	var shape: Dictionary = SHAPES[species]
	var body: Vector3 = shape["body"]
	var head: float = shape["head"]
	var best := {}
	var nearest := INF
	for part: String in ["Body", "Head"]:
		var radii := Vector3(body.x * 1.06, body.y, body.x * 0.97) if part == "Body" else Vector3(head, head * 0.95, head * 0.92)
		var inverse := _parts[part].global_transform.affine_inverse()
		# a stretched ball becomes a unit ball
		var o := (inverse * from) / radii
		var d := (inverse.basis * direction) / radii
		var b := o.dot(d)
		var root := b * b - d.length_squared() * (o.length_squared() - 1.0)
		if root < 0.0:
			continue
		var t := (-b - sqrt(root)) / d.length_squared()
		if t > 0.0 and t < nearest:
			nearest = t
			var at := on_skin(part, (o + d * t) * radii)
			best = {"part": part, "at": at, "out": (at / (radii * radii)).normalized()}
	return best


## Moves a point near the body or the head exactly onto its surface (egg_point in tools/blender/shapes.py).
func on_skin(part: String, at: Vector3) -> Vector3:
	var shape: Dictionary = SHAPES[species]
	var body: Vector3 = shape["body"]
	var radius: float = body.x if part == "Body" else float(shape["head"])
	var tall: float = body.y if part == "Body" else radius * 0.95
	var pear: float = body.z if part == "Body" else 0.08
	var full: float = shape["full"] if part == "Body" else shape["head_full"]
	var t := acos(clampf(-at.y / tall, -1.0, 1.0))
	var wide := radius * pow(sin(t), full) * (1.0 + pear * cos(t))
	var angle := atan2(at.x, at.z / 0.92)
	return Vector3(sin(angle) * wide, -tall * cos(t), cos(angle) * wide * 0.92)


func part(what: String) -> Node3D:
	if _full and is_light():
		if what in PenguinRig.HOOKS:  # (the eyes differ: the light twin has both in one)
			_parts["Head"].transform = _light.parts["Head"].transform
			_parts[what].transform = _light.parts[what].transform
	return _parts[what]


## Lays one more material over the big parts of both models (a coloured edge); null takes it off.
func overlay(look: Material) -> void:
	for rig: PenguinRig in [_full, _light]:
		if rig:
			for what: String in ["Body", "Head", "WingL", "WingR"]:
				if rig.parts[what] is MeshInstance3D:
					(rig.parts[what] as MeshInstance3D).material_overlay = look


## The height of the top of the head or the hat.
func tall() -> float:
	return float(SHAPES[species]["top"])


func beak_position() -> Vector3:
	return _head.to_global(_jaw.position) + _head.global_basis.z * 0.1
