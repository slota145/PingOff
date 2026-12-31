class_name SlidePowers
extends Node3D
## The new powers of the belly slide (docs/references/slide_powers.jpg): what they do and how they look. slide.gd counts their seconds, takes coins and
## smashes snowmen; here is everything else. BIG ones carry the penguin, so there is only one of them at a time; the friends and the golden fish go along.
##   heli       the penguin hangs under a small helicopter and flies over everything
##   balloons   a slow flight through clouds of coins; the balloons pop one after another
##   whale      swallows the penguin, swims through the ice and blows it far ahead
##   roller     a snowball that grows and smashes snowmen
##   friends    a train of penguins: every one of them takes a coin, too
##   goldfish   swims in front, turns snowmen into coins and lays coins on the way
##   ufo        takes the penguin up in its beam and hurries on

const NEW: Array[String] = SlideTheme.NEW_POWERS
const BIG: Array[String] = ["heli", "balloons", "whale", "roller", "ufo"]
const AIR: Array[String] = ["heli", "balloons", "ufo"]
const COLORS: Dictionary[String, Color] = {"heli": Color("#ffd23c"), "balloons": Color("#ff9ac8"), "whale": Color("#8fd0ff"), "roller": Color("#ffffff"),
	"friends": Color("#ffb14d"), "goldfish": Color("#ffe14d"), "ufo": Color("#9dffb0")}
const LOOPS: Dictionary[String, String] = {"heli": "slide_heli", "ufo": "slide_ufo", "roller": "snow_roll"}
## Metres a second more (or less).
const FASTER: Dictionary[String, float] = {"heli": 2.0, "balloons": -3.5, "whale": 5.0, "roller": 3.0, "ufo": 11.0}
## How high the penguin flies.
const HIGH: Dictionary[String, float] = {"heli": 3.0, "balloons": 3.7, "ufo": 2.5}
## Speed upwards when the whale blows, and the pull of the earth then.
const SPOUT := 9.5
const GULP := 0.42
## Metres between the penguins of the train.
const GAP := 1.35

var ride: Slide
## The big one that carries the penguin now, or "".
var carry := ""
## Friends in the train.
var train: Array[Penguin] = []
var _since := 0.0
var _time := 0.0
var _all := 1.0
var _node: Node3D
var _parts: Dictionary[String, Node3D] = {}
var _balls: Array[Node3D] = []
var _hum: AudioStreamPlayer
var _roll := 0.0
## How big the snowball is.
var _round := 0.6
var _fish: Node3D
var _laid := 0.0
var _shine: CPUParticles3D
var _water: CPUParticles3D
## Where the penguin has been: (s, u, height), newest last.
var _trace: Array[Vector3] = []
var _from: Array[Vector3] = []
var _joined := 0.0
## Coins that the friends are about to take: {s, i}.
var _echo: Array[Dictionary] = []


static func model(what: String) -> Mesh:
	return SlideTheme.power_model(what)


func _ready() -> void:
	_shine = ride._trail(Color("#ffe27a"), 0.06, 26, 0.7)
	_water = ride._trail(Color("#d8f4ff"), 0.13, 60, 0.7)
	_water.direction = Vector3(0, 1, 0.25)
	_water.spread = 16.0
	_water.gravity = Vector3(0, -9, 0)
	_water.initial_velocity_min = 3.0
	_water.initial_velocity_max = 5.5
	_water.emission_sphere_radius = 0.08


# --- what slide.gd asks ---

func flying() -> bool:
	return carry in AIR


## The penguin cannot be hurt and snowmen burst.
func smashes() -> bool:
	return carry in ["whale", "roller"]


## How far to the side snowmen (or coins) are reached.
func reach(coins: bool) -> float:
	match carry:
		"whale":
			return 1.9 if coins else 1.7
		"roller":
			return 1.0 + _round * 0.6
		"ufo":
			return 1.9
	return 1.0 if coins else 0.9


func faster() -> float:
	return FASTER.get(carry, 0.0)


## The height to fly at: lower under the gates and in the ice cave.
func height_at(at: float) -> float:
	var here := SlideTrack.level(at)
	var near := minf(absf(at - SlideTrack.gate(here)) if here > 0 else 999.0, absf(SlideTrack.gate(here + 1) - at))
	var top: float = HIGH.get(carry, 3.0) - (0.8 if ride.track.theme_at(at).id == "cave" else 0.0)
	var begin: float = ride.track.border(at) - SlideTrack.LEVEL
	for row: Vector2 in ride.track.theme_at(at).arches:
		near = minf(near, maxf(maxf(begin + row.x - at, at - begin - row.y), 0.0))
	return lerpf(1.7, top, smoothstep(5.0, 22.0, near))


# --- on and off ---

func begin(what: String, seconds: float) -> void:
	match what:
		"friends":
			_begin_train()
			return
		"goldfish":
			_begin_fish()
			return
	_drop()
	carry = what
	_since = 0.0
	_all = seconds
	_node = Node3D.new()
	add_child(_node)
	var from := ride.s
	var far := (SlideTrack.speed_at(from) + faster()) * seconds
	match what:
		"heli":
			_part("HeliBody")
			_part("HeliRotor", Vector3(0, 1.70, 0))
			_part("HeliTail", Vector3(0.10, 1.28, 1.24))
			_wave(from, far)
			Sounds.play(ride, "jump", -6.0)
		"balloons":
			_part("Strings")
			for k in 8:
				_balls.append(_part("Balloon%d" % k, [Vector3(0, 1.30, -0.05), Vector3(-0.52, 1.05, 0), Vector3(0.52, 1.05, 0), Vector3(-0.27, 0.88, 0.36), Vector3(0.28, 0.86, 0.34), Vector3(-0.60, 0.52, 0.1), Vector3(0.60, 0.52, 0.1), Vector3(0, 0.72, -0.42)][k]))
			_clouds(from, far)
		"whale":
			_part("WhaleBody")
			_part("WhaleTail", Vector3(0, 1.0, 1.45))
			Sounds.play(ride, "whale_splash", -5.0)
		"roller":
			_part("RollerBall")
			_round = 0.6
			_roll = 0.0
		"ufo":
			_part("UfoHull")
			_glass()
			Sounds.play(ride, "slide_golden", -10.0, 0.7)
	if LOOPS.has(what):
		_hum = Sounds.loop(ride, LOOPS[what], -9.0)
		_hum.play()
	_show(0.0)


func _part(what: String, at := Vector3.ZERO) -> MeshInstance3D:
	var part := MeshInstance3D.new()
	part.mesh = model(what)
	part.position = at
	_node.add_child(part)
	_parts[what] = part
	return part


## The dome of the flying saucer and its beam.
func _glass() -> void:
	var dome := MeshInstance3D.new()
	var half := SphereMesh.new()
	half.radius = 0.86
	half.height = 0.86
	half.is_hemisphere = true
	half.radial_segments = 24
	half.rings = 8
	var glass := StandardMaterial3D.new()
	glass.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	glass.albedo_color = Color(0.75, 0.95, 1.0, 0.35)
	glass.roughness = 0.05
	glass.rim_enabled = true
	half.material = glass
	dome.mesh = half
	dome.position.y = 0.86
	_node.add_child(dome)
	var beam := MeshInstance3D.new()
	var cone := CylinderMesh.new()
	cone.top_radius = 0.42
	cone.bottom_radius = 1.25
	cone.height = 1.0
	cone.cap_bottom = false
	cone.cap_top = false
	cone.radial_segments = 24
	cone.rings = 1
	var light := StandardMaterial3D.new()
	light.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	light.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	light.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	light.cull_mode = BaseMaterial3D.CULL_DISABLED
	light.albedo_color = Color(0.75, 1.0, 0.55, 0.20)
	cone.material = light
	beam.mesh = cone
	beam.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_node.add_child(beam)
	_parts["Beam"] = beam


## The time is over: down again, or up in the air.
func finish(what: String) -> void:
	match what:
		"friends":
			_end_train()
			return
		"goldfish":
			_end_fish()
			return
	if what != carry:
		return
	var here := _node.position
	ride._safe = maxf(ride._safe, 2.2)
	match what:
		"heli", "ufo", "balloons":
			ride._flying = true
			ride._climb = 1.2
			ride.runner.eyes = "happy"
			_fly_off(12.0 if what == "ufo" else 7.0)
		"whale":
			ride._flying = true
			ride._climb = SPOUT
			ride.height = 1.4
			_arc()
			Sounds.play(ride, "slide_spout", -3.0)
			Puff.burst(ride, here + Vector3(0, 2.0, 0), 60, 24.0, 9.0, Color("#cdefff"), 0.12, 1.1)
			ride._hud.shout("SLIDE_JUMP", Color("#7fe9ff"))
			ride.runner.eyes = "happy"
			ride.runner.quack()
			_fly_off(-4.0)
		"roller":
			Puff.burst(ride, here, 70, 80.0, 6.0, Color("#f6fbff"), 0.11, 0.8)
			Puff.burst(ride, here, 16, 80.0, 4.0, Color("#d5e8f8"), 0.17, 0.7)
			Sounds.play(ride, "snow_boom", -4.0, 1.1)
			ride._flying = true
			ride._climb = 3.4
			ride.runner.quack()
	_drop()


## What carried the penguin goes its own way: up into the sky or down under the ice.
func _fly_off(up: float) -> void:
	var gone := _node
	_node = null
	if _parts.has("Beam"):
		_parts["Beam"].hide()
	var way := gone.create_tween()
	var to := gone.position + Vector3(0, up, 0) + Basis(Vector3.UP, -ride.track.heading(ride.s)) * Vector3(0, 0, -ride.speed * (1.7 if up > 0.0 else 0.9))
	way.tween_property(gone, "position", to, 1.1).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN if up > 0.0 else Tween.EASE_OUT)
	way.tween_callback(gone.queue_free)


func _drop() -> void:
	if is_instance_valid(_node):
		_node.queue_free()
	_node = null
	_parts.clear()
	_balls.clear()
	carry = ""
	if is_instance_valid(_hum):
		_hum.queue_free()
	_hum = null
	_water.emitting = false
	ride.runner.show()
	ride.runner.transform = Transform3D(Basis.IDENTITY, Vector3(0, -Slide.HEART, 0))


# --- coins in the sky ---

## A wavy row of coins for the helicopter.
func _wave(from: float, far: float) -> void:
	var way := ride.u
	var at := 16.0
	var k := 0
	while at < far - 6.0:
		way = lerpf(way, 2.7 * sin(k * 0.36), 0.35)
		if ride.track.under_moment(from + at):
			at += 3.0
			continue
		ride.track._add("coin", from + at, way, height_at(from + at) + 0.35, 5 if k % 14 == 13 else 1)
		at += 3.0
		k += 1


## Soft clouds with coins inside, now left, now right.
func _clouds(from: float, far: float) -> void:
	var at := 17.0
	var side := 1.0 if ride.u < 0.0 else -1.0
	while at < far - 6.0:
		if ride.track.under_moment(from + at + 2.0):
			at += 11.0
			continue
		var way := side * ride.track.random.randf_range(0.9, 2.3)
		var up := height_at(from + at) + 0.35
		for k in 5:
			ride.track._add("coin", from + at + [0.0, 1.5, 1.5, 3.0, 1.5][k], way + [0.0, -0.75, 0.75, 0.0, 0.0][k], up + (0.0 if k < 4 else 0.7), 5 if k == 4 and ride.track.random.randf() < 0.35 else 1)
		var puff := MeshInstance3D.new()
		puff.mesh = model("Cloud")
		puff.position = ride.track.place(from + at + 1.5, way, up - 0.75)
		puff.scale = Vector3.ONE * 0.95
		puff.rotation.y = -ride.track.heading(from + at)
		puff.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		puff.visibility_range_end = 80.0
		add_child(puff)
		get_tree().create_timer(_all + 3.0, false).timeout.connect(puff.queue_free)
		side = -side
		at += 11.0


## Coins along the way through the air after the whale has blown.
func _arc() -> void:
	var fast := SlideTrack.speed_at(ride.s) + 4.0
	for k in 9:
		var t := 0.22 + k * 0.17
		if ride.track.under_moment(ride.s + fast * t):
			continue
		var up := 1.4 + SPOUT * t - ride.track.gravity(ride.s) / 2.0 * t * t
		ride.track._add("coin", ride.s + fast * t, ride.u, up, 5 if k == 4 else 1)


# --- the train ---

func _begin_train() -> void:
	if not train.is_empty():
		return
	var many := mini(Catalog.POWERS.friends.friends[Save.powers.get("friends", 1) - 1], ride._friends.size())
	train = ride._friends.slice(0, many)
	_from.clear()
	_joined = 0.0
	for friend in train:
		_from.append(friend.position)
		friend.show()
		friend.eyes = "happy"
	Sounds.play(ride, "slide_train", -4.0)


func _end_train() -> void:
	_settle()
	for friend in train:
		if is_instance_valid(friend):
			if ride.deep == null:
				Puff.burst(ride, friend.position + Vector3(0, 0.4, 0), 18, 70.0, 3.5, Color("#f4fbff"), 0.12)
			friend.stance = "stand"
			friend.basis = Basis.IDENTITY
			friend.wings = 0.0
			ride._sit(ride._friends.find(friend))
			friend.visible = ride.deep == null
	train.clear()


## A coin was taken: each friend finds one at the same place.
func coin_taken() -> void:
	for i in train.size():
		_echo.append({"s": ride.s, "i": i})


## Coins the friends have not taken yet are the player's anyway.
func _settle() -> void:
	if not _echo.is_empty():
		ride.coins += _echo.size()
		ride._hud.set_coins(ride.coins)
	_echo.clear()


func _pull_train(delta: float) -> void:
	_joined = minf(1.0, _joined + delta * 1.6)
	for i in train.size():
		var friend := train[i]
		var back := ride.s - GAP * (i + 1)
		var at := Vector3(back, ride.u, 0.0)
		for k in range(_trace.size() - 1, -1, -1):
			if _trace[k].x <= back:
				at = _trace[k]
				break
		at.x = back
		friend.stance = "belly"
		friend.wings = 0.6 + 0.15 * sin(_time * 9.0 + i)
		var to := ride.track.place(at.x, at.y, at.z)
		var t := smoothstep(0.0, 1.0, _joined)
		var there: Variant = ride.moments.behind(GAP * (i + 1), at.y, at.z)
		if there is Transform3D:  # through the loop too
			friend.transform = Transform3D((there as Transform3D).basis * Basis(Vector3.UP, PI), _from[i].lerp((there as Transform3D).origin, t))
			continue
		friend.position = _from[i].lerp(to, t) + Vector3(0, sin(t * PI) * 1.6, 0)
		friend.basis = (ride.track.leaning(at.x, at.y) if at.z < 1.0 else Basis.IDENTITY) * Basis(Vector3.UP, PI - ride.track.heading(at.x))
	for one in _echo.duplicate():
		if ride.s - GAP * (int(one.i) + 1) >= float(one.s):
			_echo.erase(one)
			ride.coins += 1
			ride._hud.set_coins(ride.coins)
			Sounds.play(ride, "coin", -13.0, 1.25 + 0.14 * int(one.i))
			if int(one.i) < train.size() and ride.deep == null:
				Puff.burst(ride, train[one.i].position + Vector3(0, 0.6, 0), 4, 80.0, 2.4, Color("#ffd84d"), 0.06, 0.45)


# --- the golden fish ---

func _begin_fish() -> void:
	if is_instance_valid(_fish):
		return
	_fish = Node3D.new()
	add_child(_fish)
	for what: String in ["FishBody", "FishTail"]:
		var part := MeshInstance3D.new()
		part.mesh = model(what)
		part.position.z = 0.0 if what == "FishBody" else 0.40
		_fish.add_child(part)
	_fish.scale = Vector3.ONE * 1.7
	_laid = ride.s + 9.0
	_fish.position = ride._rig.position
	Sounds.play(ride, "slide_golden", -4.0)


func _end_fish() -> void:
	if is_instance_valid(_fish):
		if ride.deep == null:
			Puff.burst(ride, _fish.position, 40, 80.0, 5.0, Color("#ffd84d"), 0.09, 0.9)
		_fish.queue_free()
	_fish = null
	_shine.emitting = false


func _fish_way(at: float) -> float:
	return 2.3 * sin(at * 0.085)


func _swim(delta: float) -> void:
	var at := ride.s + 7.0
	var to := ride.track.place(at, _fish_way(at), 1.2 + 0.25 * sin(_time * 5.0))
	_fish.position = _fish.position.lerp(to, 1.0 - exp(-10.0 * delta))
	_fish.rotation = Vector3(0.12 * cos(_time * 5.0), -ride.track.heading(at) - 0.5 * cos(at * 0.085), 0)
	(_fish.get_child(1) as Node3D).rotation.y = 0.6 * sin(_time * 14.0)
	_shine.emitting = ride.deep == null
	_shine.position = _fish.position
	if ride.deep or ride._diving:
		return
	while _laid < at:  # coins fall out of its fins
		_laid += 2.6
		if not ride.track.under_moment(_laid):
			ride.track._add("coin", _laid, _fish_way(_laid), ride.track.ramp_height(_laid, _fish_way(_laid)))
	for item in ride.track.items.duplicate():
		var ahead := float(item.s) - ride.s
		if ahead > 13.0:
			break
		if ahead > 0.5 and item.kind == "snowman" and not item.has("met"):
			item["met"] = true
			var node: Node3D = item.node
			node.hide()
			Puff.burst(ride, node.position + Vector3(0, 0.7, 0), 34, 80.0, 5.0, Color("#ffd84d"), 0.09, 0.8)
			Sounds.play(ride, "slide_golden", -8.0, randf_range(0.95, 1.15))
			for k in 3:
				ride.track._add("coin", item.s, float(item.u), k * 0.62)


# --- every frame ---

func step(delta: float) -> void:
	_time += delta
	_since += delta
	_trace.append(Vector3(ride.s, ride.u, ride.height))
	if _trace.size() > 60:
		_trace.pop_front()
	if not train.is_empty():
		_pull_train(delta)
	if is_instance_valid(_fish):
		_swim(delta)
	if carry != "" and is_instance_valid(_node):
		_show(delta)
		if carry == "ufo":
			_suck_up()


## In a great moment what carries the penguin and the golden fish wait; the train goes along.
func wait(on: bool) -> void:
	visible = not on
	if on:
		_water.emitting = false
		_shine.emitting = false
	else:
		_laid = maxf(_laid, ride.s + 8.0)
		_trace.clear()
		if is_instance_valid(_fish):
			_fish.position = ride.track.place(ride.s + 7.0, 0.0, 3.0)
	if is_instance_valid(_hum):
		_hum.stream_paused = on


func step_aside(delta: float) -> void:
	_time += delta
	_trace.append(Vector3(ride.s, ride.u, ride.height))
	if _trace.size() > 60:
		_trace.pop_front()
	if not train.is_empty():
		_pull_train(delta)


## A snowman was smashed by the ball: it grows.
func grow() -> void:
	if carry == "roller":
		_round = minf(1.2, _round + 0.10)


func _suck_up() -> void:
	for item in ride.track.items:
		var ahead := float(item.s) - ride.s
		if ahead > 5.0:
			break
		if ahead < -0.5 or item.has("met") or absf(float(item.u) - ride.u) > 2.4:
			continue
		if item.kind == "coin" or item.kind == "snowman":
			item["met"] = true
			if item.kind == "snowman":
				item["worth"] = 3
				Sounds.play(ride, "slide_golden", -10.0, 1.2)
			ride._pull(item)


func _show(delta: float) -> void:
	var runner := ride.runner
	var tall := runner.tall()
	var turn := Basis(Vector3.UP, -ride.track.heading(ride.s))
	var left: float = ride.powers.get(carry, 0.0) / maxf(_all, 0.1)
	var here := ride.track.place(ride.s, ride.u, ride.height)
	var sway := clampf(ride._swerve * 0.05, -0.35, 0.35)
	var come := smoothstep(0.0, 0.5, _since)
	match carry:
		"heli":
			_node.position = here + Vector3(0, tall + 0.02 + (1.0 - come) * 5.0, 0)
			_node.basis = turn * Basis(Vector3.BACK, -sway) * Basis(Vector3.RIGHT, -0.14)
			_parts["HeliRotor"].rotation.y = _time * 26.0
			_parts["HeliTail"].rotation.x = _time * 31.0
			_dangle(sway)
		"balloons":
			_node.position = here + Vector3(0, tall + 0.62 + (1.0 - come) * 4.0, 0)
			_node.basis = turn * Basis(Vector3.BACK, -sway * 1.2 + 0.06 * sin(_time * 1.9))
			_node.scale = Vector3.ONE * 1.35
			for k in _balls.size():
				var stays := left > float(k) / _balls.size() - 0.02
				if _balls[k].visible and not stays:
					_balls[k].hide()
					Sounds.play(ride, "kart_pop", -9.0, randf_range(0.95, 1.25))
					Puff.burst(ride, _balls[k].global_position, 16, 80.0, 4.0, Color(["#ef4540", "#3f86dc", "#ffcb35", "#58c04c", "#f78a2d", "#f583b4", "#38bfb0", "#9a5cd6"][k]), 0.08, 0.5)
				_balls[k].rotation = Vector3(0.07 * sin(_time * 2.3 + k), 0, 0.07 * cos(_time * 1.9 + k * 2.0))
			_dangle(sway * 1.3 + 0.08 * sin(_time * 1.9))
		"whale":
			_show_whale(here, turn)
		"roller":
			_round = minf(1.2, _round + delta * 0.05)
			_roll += ride.speed * delta / _round
			var middle := ride.track.place(ride.s, ride.u, ride.height + _round)
			_node.position = middle
			_node.basis = turn * Basis(Vector3.RIGHT, -_roll)
			_node.scale = Vector3.ONE * _round
			# the penguin turns with the ball: head and feet look out
			var size := clampf(_round * 2.5 / tall, 0.6, 1.9)
			var over := Basis(Vector3.RIGHT, _roll)
			var inside := ride._rig.global_transform.affine_inverse() * middle
			runner.transform = Transform3D(over.scaled(Vector3.ONE * size), inside - over.y * tall * size * 0.5)
			runner.wings = 1.0
		"ufo":
			var hang := here + Vector3(0, tall + 0.75, 0)
			_node.position = hang + Vector3(0, (1.0 - come) * 7.0, 0)
			_node.basis = turn * Basis(Vector3.BACK, -sway) * Basis(Vector3.UP, _time * 2.2)
			var beam := _parts["Beam"]
			var long := maxf(_node.position.y - ride.track.place(ride.s, ride.u).y, 0.5)
			beam.scale = Vector3(1, long, 1)
			beam.position.y = -long / 2.0
			beam.visible = _since > 0.35
			runner.transform = Transform3D(Basis(Vector3.UP, _time * 2.6) * Basis(Vector3.RIGHT, 0.35 * sin(_time * 3.1)), Vector3(0, -Slide.HEART, 0))
			runner.wings = 0.7 + 0.3 * sin(_time * 12.0)


## Hanging by the wings: the feet swing.
func _dangle(sway: float) -> void:
	var tall := ride.runner.tall()
	var turn := Basis(Vector3.BACK, sway * 1.4) * Basis(Vector3.RIGHT, 0.20 + 0.10 * sin(_time * 3.4))
	ride.runner.transform = Transform3D(turn, Vector3(0, tall - Slide.HEART, 0) - turn.y * tall)
	ride.runner.wings = 1.0


## First it comes up out of the ice with an open mouth, then it swims on with the penguin inside.
func _show_whale(here: Vector3, turn: Basis) -> void:
	var tail := _parts["WhaleTail"]
	tail.rotation.x = 0.30 * sin(_time * 7.0)
	if _since < GULP:
		var t := _since / GULP
		var at := ride.s + lerpf(7.5, 1.4, t)
		_node.position = ride.track.place(at, ride.u, lerpf(-2.4, 0.0, minf(1.0, t * 2.2)))
		_node.basis = turn * Basis(Vector3.UP, PI) * Basis(Vector3.RIGHT, 0.25 * (1.0 - t))
		return
	if ride.runner.visible:
		ride.runner.hide()
		Sounds.play(ride, "slide_gulp", -2.0)
		Puff.burst(ride, _node.position + Vector3(0, 0.8, 0), 30, 60.0, 5.0, Color("#cdefff"), 0.10, 0.7)
	var round_ := smoothstep(GULP, GULP + 0.45, _since)
	_node.position = here + Vector3(0, 0.16 * sin(_time * 4.2) - 0.12, 0)
	_node.basis = (ride.track.leaning(ride.s, ride.u) if ride.height < 1.0 else Basis.IDENTITY) * turn * Basis(Vector3.UP, PI * (1.0 - round_) - ride._swerve * 0.05) * Basis(Vector3.RIGHT, 0.10 * cos(_time * 4.2))
	_water.emitting = round_ >= 1.0
	_water.position = _node.position + _node.basis.y * 1.9 - _node.basis.z * 0.0
	if Engine.get_process_frames() % 5 == 0:
		Puff.burst(ride, _node.position + Vector3(randf_range(-1.0, 1.0), 0.15, 1.2), 5, 55.0, 3.5, Color("#e2f6ff"), 0.13, 0.6)
