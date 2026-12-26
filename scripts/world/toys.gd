class_name Toys
extends Node3D
## The toys from the shop and the hot spring: penguins play with them on their own, or at once when the player taps one.
## Whoever plays has its name in Resident.toy; stop() clears it, so nobody blocks a toy after being called away.

const NOTES: Array[Color] = [Color("#ff5f6d"), Color("#ffd23c"), Color("#5fd0ff"), Color("#8be36b"), Color("#ff8fd0")]
## Seconds before penguins come back to a toy by themselves.
const REST: Dictionary[String, float] = {"trampoline": 9.0, "radio": 50.0, "bubbles": 32.0, "carousel": 26.0, "cannon": 24.0, "spring": 5.0}
const PLACES: Dictionary[String, int] = {"trampoline": 1, "radio": 1, "bubbles": 1, "carousel": 4, "cannon": 1, "spring": 3}
const PARTY := 9.5
const BLOW := 7.0
## Landing in the pool.
const POOL := Vector2(1.3, 0.45)

var enclosure: Enclosure
## Everything penguins can use now, with the model (the spring has none).
var ready_toys: Dictionary[String, Node3D] = {}
var _models: Dictionary[String, Node3D] = {}
var _note: Mesh
var _rest: Dictionary[String, float] = {}
var _seats: Array[Resident] = [null, null, null, null]
var _spin := 0.0
var _party := 0.0
var _blow := 0.0
var _next_note := 0.0
var _next_bubble := 0.0
var _bubbles: Array[Dictionary] = []
var _bubble_look: StandardMaterial3D
var _radio: AudioStreamPlayer
var _organ: AudioStreamPlayer
var _steam: CPUParticles3D


func _ready() -> void:
	var all: Node3D = (load("res://assets/models/toys.glb") as PackedScene).instantiate()
	for toy: String in Catalog.TOYS:
		var model := all.find_child(toy.capitalize(), true, false) as Node3D
		_own(model, null)
		model.get_parent().remove_child(model)
		_models[toy] = model
	_note = (all.find_child("Note", true, false) as MeshInstance3D).mesh
	all.free()
	_radio = Sounds.loop(self, "radio", -10.0)
	_organ = Sounds.loop(self, "carousel", -10.0)
	_bubble_look = StandardMaterial3D.new()
	_bubble_look.albedo_color = Color(0.80, 0.95, 1.0, 0.30)
	_bubble_look.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	_bubble_look.roughness = 0.05
	_bubble_look.rim_enabled = true
	_bubble_look.rim = 1.0
	_bubble_look.emission_enabled = true
	_bubble_look.emission = Color("#5fa8d8")
	_bubble_look.emission_energy_multiplier = 0.25
	refresh()


static func _own(node: Node, by: Node) -> void:
	node.owner = by
	for child in node.get_children():
		_own(child, by)


func _exit_tree() -> void:
	for toy in _models:
		if not _models[toy].is_inside_tree():
			_models[toy].free()


## Puts out everything the player has, also after the bay has grown.
func refresh() -> void:
	var map := enclosure.map
	for toy in Save.toys:
		if Catalog.TOYS[toy].bay > Save.bay:
			continue
		var at: Vector3 = Catalog.TOYS[toy].at
		at.y = map.height_at(at)
		map.block(at, Catalog.TOYS[toy].radius)
		var model := _models[toy]
		if not model.is_inside_tree():
			add_child(model)
		model.position = at
		ready_toys[toy] = model
	if ready_toys.has("cannon"):
		var from := ready_toys["cannon"].position
		ready_toys["cannon"].rotation.y = atan2(POOL.x - from.x, POOL.y - from.z)
		_barrel().rotation.x = 0.72
	if map.spring.size.x > 0.0 and _steam == null:
		ready_toys["spring"] = null
		_make_steam()


func _barrel() -> Node3D:
	return ready_toys["cannon"].get_node("CannonBarrel")


func _make_steam() -> void:
	_steam = CPUParticles3D.new()
	var puff := Puff.ball(Color(1, 1, 1, 0.16), 0.34)
	(puff.material as StandardMaterial3D).transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	_steam.mesh = puff
	_steam.amount = 16
	_steam.lifetime = 3.6
	_steam.preprocess = 3.0
	_steam.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	_steam.emission_box_extents = Vector3(1.1, 0.02, 1.1)
	_steam.direction = Vector3.UP
	_steam.spread = 12.0
	_steam.gravity = Vector3.ZERO
	_steam.initial_velocity_min = 0.35
	_steam.initial_velocity_max = 0.6
	var fade := Curve.new()
	fade.add_point(Vector2(0, 0.1))
	fade.add_point(Vector2(0.4, 1.0))
	fade.add_point(Vector2(1, 0.0))
	_steam.scale_amount_curve = fade
	_steam.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_steam.position = middle("spring")
	add_child(_steam)


func middle(toy: String) -> Vector3:
	if toy == "spring":
		return enclosure.map.spring.position
	return ready_toys[toy].position


func radius(toy: String) -> float:
	return enclosure.map.spring.size.x + 0.35 if toy == "spring" else float(Catalog.TOYS[toy].radius)


## Those playing with it now, or on the way to it.
func users(toy: String) -> Array[Resident]:
	return enclosure.residents.filter(func(who: Resident) -> bool: return who.toy == toy)


## A place on the ice right beside the toy, on the side of the penguin.
func _edge(toy: String, who: Resident) -> Vector3:
	var out := who.position - middle(toy)
	out.y = 0.0
	out = out.normalized() if out.length() > 0.1 else Vector3.BACK
	var at := middle(toy) + out * (radius(toy) + 0.45)
	return enclosure.map.free_near(at)


# --- who plays ---

## Something to play with on this land for a bored penguin; "" = nothing now.
func tempting(land: int) -> String:
	var choice: Array[String] = []
	for toy in ready_toys:
		if _rest.get(toy, 0.0) <= 0.0 and users(toy).size() < PLACES[toy] and enclosure.map.land_at(middle(toy) + Vector3(0, 0, radius(toy) + 0.5)) == land:
			choice.append(toy)
	return choice.pick_random() if not choice.is_empty() else ""


## The toy under the finger.
func at_point(camera: Camera3D, point: Vector2) -> String:
	var best := ""
	var nearest := INF
	for toy in ready_toys:
		var tall: float = 0.0 if toy == "spring" else float(Catalog.TOYS[toy].tall)
		var foot := middle(toy)
		var centre := camera.unproject_position(foot + Vector3(0, tall / 2.0, 0))
		var wide := camera.unproject_position(foot + camera.global_basis.x * radius(toy)).distance_to(camera.unproject_position(foot))
		var high := maxf(wide * 0.7, camera.unproject_position(foot + Vector3(0, tall, 0)).distance_to(camera.unproject_position(foot)) / 2.0 + 14.0)
		var off := (point - centre) / Vector2(wide, high)
		if off.length() < minf(1.0, nearest):
			nearest = off.length()
			best = toy
	return best


## The player tapped the toy: it answers at once.
func play(toy: String) -> void:
	if not ready_toys.has(toy):  # the bay is too small for it
		return
	var model := ready_toys[toy]
	if model:
		var press := create_tween()
		press.tween_property(model, "scale", Vector3(1.10, 0.86, 1.10), 0.08)
		press.tween_property(model, "scale", Vector3.ONE, 0.45).set_trans(Tween.TRANS_ELASTIC).set_ease(Tween.EASE_OUT)
	Sounds.play(self, "click", -4.0)
	match toy:
		"radio":
			party()
		"bubbles":
			blow()
		_:
			for who in users(toy):  # somebody is walking here already: faster!
				if not who.away:
					who.stop()
					invite(who, toy, true)
			var room := PLACES[toy] - users(toy).size()
			var guests := enclosure._free_friends().filter(func(who: Resident) -> bool: return who.toy == "")
			guests.sort_custom(func(a: Resident, b: Resident) -> bool:
				return a.position.distance_squared_to(middle(toy)) < b.position.distance_squared_to(middle(toy)))
			for who: Resident in guests.slice(0, mini(room, 3 if toy != "cannon" and toy != "trampoline" else 1)):
				who.stop()
				who.quack()
				invite(who, toy, true)


## Sends a penguin to the toy. In a hurry it takes one big leap, so that the player does not wait.
func invite(who: Resident, toy: String, hurry := false) -> void:
	who.toy = toy
	var edge := _edge(toy, who)
	if hurry:
		var far := who.position.distance_to(edge)
		if far > 1.0:
			who.steps.append({"jump": edge, "high": 0.8 + far * 0.16, "time": 0.55 + far * 0.035})
	else:
		enclosure._walk_to(who, edge, "stand", 1.2)
	match toy:
		"trampoline":
			_on_trampoline(who)
		"radio":
			who.steps.append({"call": party})
		"bubbles":
			who.steps.append({"call": blow})
		"carousel":
			_on_carousel(who)
		"cannon":
			_in_cannon(who, hurry)
		"spring":
			_in_spring(who)


func _done(who: Resident) -> void:
	_rest[who.toy] = REST.get(who.toy, 10.0)
	who.toy = ""
	who.away = false


# --- trampoline ---

func _on_trampoline(who: Resident) -> void:
	var top := middle("trampoline") + Vector3(0, 0.44, 0)
	who.steps.append({"call": func() -> void: who.away = true})
	who.steps.append({"jump": top, "high": 0.7})
	var jumps: Array[float] = [0.5, 0.9, 1.4, 1.9, 2.1, 2.1, 1.5]
	var flips: Array[int] = [0, 0, 0, 1, 0, 2 if randf() < 0.5 else -1, 1]
	var state := {"jump": -1, "t": 1.0, "long": 0.0001}
	who.steps.append({"act": func(_time: float, delta: float) -> bool:
		state.t += delta / state.long
		if state.t >= 1.0:
			state.jump += 1
			_bounce()
			if state.jump >= jumps.size():
				who.rotation.x = 0.0
				who.position = top
				return true
			state.t = 0.0
			state.long = 2.0 * sqrt(2.0 * jumps[state.jump] / 12.0)
		var t: float = state.t
		who.eyes = "happy"
		who.wings = 0.25 + 0.75 * sin(t * PI)
		who.rotation.y += delta * (3.0 if flips[state.jump] == 0 and jumps[state.jump] > 1.0 else 0.0)
		_tumble(who, top + Vector3(0, 4.0 * jumps[state.jump] * t * (1.0 - t), 0), flips[state.jump] * TAU * smoothstep(0.1, 0.9, t))
		return false})
	_leave(who, "trampoline")


## Turned head over heels round the middle of the body.
static func _tumble(who: Resident, foot: Vector3, angle: float) -> void:
	who.rotation.x = angle
	var centre := Vector3(0, who.tall() * 0.45, 0)
	who.position = foot + centre - who.basis.orthonormalized() * centre


func _bounce() -> void:
	Sounds.play(self, "boing", -9.0, randf_range(0.9, 1.15))
	var mat: Node3D = ready_toys["trampoline"].get_node("TrampolineMat")
	var dip := create_tween()
	dip.tween_property(mat, "position:y", 0.22, 0.05)
	dip.tween_property(mat, "position:y", 0.40, 0.5).set_trans(Tween.TRANS_ELASTIC).set_ease(Tween.EASE_OUT)


## Down from the toy to a free place beside it, proud.
func _leave(who: Resident, toy: String) -> void:
	var jump := {"jump": middle(toy), "high": 0.7}
	who.steps.append({"call": func() -> void: jump.jump = _edge(toy, who)})
	who.steps.append(jump)
	who.steps.append({"call": _done.bind(who)})
	who.steps.append({"trick": ["flop", "wobble", "wave"].pick_random()})


# --- radio ---

## Everybody dances.
func party() -> void:
	if _party <= 0.0:
		_radio.play()
	_party = PARTY
	_rest["radio"] = REST["radio"]
	for who in enclosure._free_friends():
		if who.toy in ["", "radio"]:
			who.stop()
			who.steps.append({"wait": randf_range(0.0, 0.5), "eyes": "happy"})
			who.steps.append({"face": randf_range(-0.5, 0.5)})
			for trick: String in ["dance", ["spin", "flap", "hop"].pick_random(), "dance"]:
				who.steps.append({"trick": trick})


func _make_note() -> void:
	var note := MeshInstance3D.new()
	note.mesh = _note
	var look := StandardMaterial3D.new()
	look.albedo_color = NOTES.pick_random()
	look.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	note.material_override = look
	note.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(note)
	var from := middle("radio") + Vector3(randf_range(-0.4, 0.4), 1.0, 0.2)
	var away := Vector3(randf_range(-1.4, 1.4), randf_range(1.4, 2.2), randf_range(0.0, 0.8))
	var rise := note.create_tween()
	rise.tween_method(func(t: float) -> void:
		note.position = from + away * t + Vector3(sin(t * 9.0) * 0.18, 0, 0)
		note.rotation.z = sin(t * 11.0) * 0.4
		note.scale = Vector3.ONE * 1.7 * minf(1.0, minf(t * 6.0, (1.0 - t) * 4.0) + 0.02), 0.0, 1.0, 1.9)
	rise.tween_callback(note.queue_free)


# --- bubbles ---

func blow() -> void:
	if _blow <= 0.0:
		Sounds.play(self, "bubbles", -8.0)
	_blow = BLOW
	_rest["bubbles"] = REST["bubbles"]
	for who in enclosure._free_friends():
		if who.toy in ["", "bubbles"] and who.position.distance_to(middle("bubbles")) < 6.0:
			who.stop()
			who.steps.append({"wait": randf_range(0.3, 1.2), "eyes": "happy"})
			for i in 3:
				who.steps.append({"trick": ["hop", "flap", "hop"].pick_random()})


func _make_bubble() -> void:
	var bubble := MeshInstance3D.new()
	var ball := SphereMesh.new()
	ball.radius = randf_range(0.13, 0.27)
	ball.height = ball.radius * 2.0
	ball.radial_segments = 16
	ball.rings = 8
	ball.material = _bubble_look
	bubble.mesh = ball
	bubble.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	bubble.position = middle("bubbles") + Vector3([-0.2, 0.22].pick_random(), 0.95, 0.0)
	add_child(bubble)
	_bubbles.append({"node": bubble, "life": randf_range(5.0, 8.5), "drift": Vector3(randf_range(-0.55, 0.35), randf_range(0.18, 0.42), randf_range(0.1, 0.75)), "phase": randf() * TAU})


## Bubbles under the finger go pop.
func pop_at(camera: Camera3D, point: Vector2) -> bool:
	for bubble in _bubbles:
		if camera.unproject_position((bubble.node as Node3D).global_position).distance_to(point) < 46.0:
			_pop(bubble)
			return true
	return false


func _pop(bubble: Dictionary) -> void:
	_bubbles.erase(bubble)
	var node: Node3D = bubble.node
	Puff.burst(self, node.position, 8, 180.0, 1.8, Color("#e6fbff"), 0.035, 0.4)
	Sounds.play(self, "click", -10.0, randf_range(1.5, 2.1))
	node.queue_free()


# --- carousel ---

func _on_carousel(who: Resident) -> void:
	var top: Node3D = ready_toys["carousel"].get_node("CarouselTop")
	who.steps.append({"call": func() -> void: who.away = true})
	var ride := {"seat": -1, "from": Vector3.ZERO, "long": randf_range(9.0, 13.0)}
	who.steps.append({"act": func(time: float, _delta: float) -> bool:
		if ride.seat < 0:
			for i in 4:
				if not is_instance_valid(_seats[i]) or _seats[i].toy != "carousel" or _seats[i] == who:
					_seats[i] = who
					ride.seat = i
					ride.from = who.position
					break
			if ride.seat < 0:
				return true
		var arm := Vector3(1.12, 0, 0).rotated(Vector3.UP, ride.seat * TAU / 4.0 + top.rotation.y)
		var seat := middle("carousel") + arm + Vector3(0, 0.47, 0)
		var t := clampf(time / 0.55, 0.0, 1.0)
		who.position = (ride.from as Vector3).lerp(seat, t) + Vector3.UP * sin(t * PI) * 0.7
		who.rotation.y = lerp_angle(who.rotation.y, atan2(arm.z, -arm.x), 1.0 if t >= 1.0 else 0.15)
		who.eyes = "happy"
		who.wings = 0.35 + 0.2 * sin(time * 5.0) if t >= 1.0 else 0.8
		return time > ride.long})
	who.steps.append({"call": func() -> void:
		if ride.seat >= 0:
			_seats[ride.seat] = null})
	_leave(who, "carousel")


func _riders() -> int:
	return _seats.filter(func(who: Variant) -> bool: return is_instance_valid(who) and who.toy == "carousel").size()


# --- cannon ---

func _in_cannon(who: Resident, watched: bool) -> void:
	who.steps.append({"call": func() -> void: who.away = true})
	var shot := {"from": Vector3.ZERO, "lit": false, "fired": false}
	who.steps.append({"act": func(time: float, delta: float) -> bool:
		var barrel := _barrel()
		var aim := barrel.global_basis.orthonormalized()
		var inside := barrel.global_position + aim.y * 0.42
		if time <= delta * 1.5:
			shot.from = who.position
		if time < 0.7:  # a leap into the barrel
			var t := time / 0.7
			who.position = (shot.from as Vector3).lerp(inside, t) + Vector3.UP * sin(t * PI) * 1.9
			who.rotation = Vector3(barrel.rotation.x * t, ready_toys["cannon"].rotation.y, 0)
			who.wings = 0.9
			return false
		who.position = inside
		who.wings = 0.0
		who.eyes = "open" if time < 1.5 else "happy"
		barrel.scale = Vector3.ONE * (1.0 + 0.03 * sin(time * 60.0) if shot.lit else 1.0)
		if time > 1.2 and not shot.lit:
			shot.lit = true
			Sounds.play(self, "cannon", -4.0)
			Puff.burst(self, barrel.global_position - aim.z * 0.7, 24, 60.0, 2.4, Color("#ffb13d"), 0.035, 0.5)
		return time > 1.62})
	who.steps.append({"call": func() -> void:
		shot.from = who.position
		var barrel := _barrel()
		barrel.scale = Vector3.ONE
		var kick := create_tween()
		kick.tween_property(barrel, "scale", Vector3(1.25, 0.72, 1.25), 0.05)
		kick.tween_property(barrel, "scale", Vector3.ONE, 0.7).set_trans(Tween.TRANS_ELASTIC).set_ease(Tween.EASE_OUT)
		var mouth := barrel.global_position + barrel.global_basis.y * 1.3
		Puff.burst(self, mouth, 46, 70.0, 5.0, Color("#f4faff"), 0.16, 1.1)
		Puff.burst(self, mouth, 30, 80.0, 6.0, Color("#ffd23c"), 0.06, 0.9)
		who.quack()
		if watched:
			enclosure.follow = who})
	who.steps.append({"act": func(time: float, _delta: float) -> bool:
		var t := clampf(time / 1.9, 0.0, 1.0)
		var to := Vector3(POOL.x, enclosure.map.water, POOL.y)
		who.eyes = "happy"
		who.wings = 0.6 + 0.4 * sin(time * 24.0)
		_tumble(who, (shot.from as Vector3).lerp(to, t) + Vector3(0, 16.0 * t * (1.0 - t), 0), lerpf(0.72, TAU * 2.0, t))
		return t >= 1.0})
	who.steps.append({"call": func() -> void:
		who.rotation.x = 0.0
		who.wings = 0.0
		who.position = Vector3(POOL.x, enclosure.map.water, POOL.y)
		if enclosure.follow == who:
			enclosure.follow = null
		_done(who)
		who.away = true
		enclosure.drops(who.position, 70, 50.0, 7.0)})
	enclosure._in_water(who, randi() % 2)


# --- the hot spring ---

func _in_spring(who: Resident) -> void:
	var spot := middle("spring")
	who.steps.append({"call": func() -> void: who.away = true})
	var angle := randf() * TAU
	for i in 8:  # not on top of somebody
		var place := spot + Vector3(cos(angle), 0, sin(angle)) * 0.85
		if users("spring").all(func(other: Resident) -> bool: return other == who or other.position.distance_to(place) > 1.1):
			break
		angle += TAU / 8.0
	var seat := spot + Vector3(cos(angle), 0, sin(angle)) * 0.85
	who.steps.append({"jump": seat, "high": 1.1})
	who.steps.append({"call": func() -> void:
		Sounds.play(self, "splash", -11.0, 1.2)
		Puff.burst(self, seat + Vector3(0, 0.1, 0), 24, 45.0, 3.0, Color("#c9fff2"))})
	who.steps.append({"wait": randf_range(9.0, 16.0), "stance": "float", "eyes": "happy"})
	_leave(who, "spring")
	who.steps.append({"trick": "shake"})


# --- every frame ---

func _process(delta: float) -> void:
	for toy in _rest:
		_rest[toy] = maxf(0.0, _rest[toy] - delta)
	if ready_toys.has("carousel"):
		var goal := 1.25 if _riders() > 0 else 0.0
		_spin = move_toward(_spin, goal, delta * 0.5)
		(ready_toys["carousel"].get_node("CarouselTop") as Node3D).rotation.y += _spin * delta
		_music(_organ, _spin > 0.05 and not _quiet() and _party <= 0.0)
		_organ.pitch_scale = clampf(0.6 + _spin * 0.32, 0.6, 1.0)
	if _party > 0.0:
		_party -= delta
		_next_note -= delta
		if _next_note <= 0.0:
			_next_note = 0.34
			_make_note()
		var beat := absf(sin(_party * TAU))
		ready_toys["radio"].scale = Vector3(1.0 + 0.05 * beat, 1.0 - 0.06 * beat, 1.0 + 0.05 * beat) if _party > 0.0 else Vector3.ONE
	_music(_radio, _party > 0.0 and not _quiet())
	if _blow > 0.0:
		_blow -= delta
		_next_bubble -= delta
		if _next_bubble <= 0.0:
			_next_bubble = 0.3
			_make_bubble()
	for bubble: Dictionary in _bubbles.duplicate():
		bubble.life -= delta
		var node: Node3D = bubble.node
		node.position += (bubble.drift as Vector3) * delta + Vector3(sin(bubble.life * 2.0 + bubble.phase) * 0.25 * delta, 0, 0)
		if bubble.life <= 0.0:
			_pop(bubble)


## No music while the player takes care of somebody or opens an egg.
func _quiet() -> bool:
	return enclosure.care.who != null or enclosure.egg.active


static func _music(player: AudioStreamPlayer, on: bool) -> void:
	if on and not player.playing:
		player.play()
	elif not on and player.playing:
		player.stop()


## A new toy falls from the sky.
func drop(toy: String) -> void:
	refresh()
	var model := ready_toys[toy]
	var at := model.position
	model.position.y = at.y + 8.0
	var fall := create_tween()
	fall.tween_property(model, "position:y", at.y, 0.6).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	fall.tween_callback(func() -> void:
		Sounds.play(self, "egg_land", -2.0)
		Sounds.play(self, "confetti", -5.0)
		Sounds.play(self, "cheer", -6.0)
		Puff.burst(self, at, 60, 80.0, 5.0, Color.WHITE, 0.09)
		for color in NOTES:
			Puff.burst(self, at + Vector3(0, 0.6, 0), 16, 50.0, 7.5, color, 0.06, 1.5))
	fall.tween_property(model, "scale", Vector3(1.25, 0.7, 1.25), 0.07)
	fall.tween_property(model, "scale", Vector3.ONE, 0.7).set_trans(Tween.TRANS_ELASTIC).set_ease(Tween.EASE_OUT)
