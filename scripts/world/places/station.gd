extends Place
## The polar station. Penguins look at the sky through the telescope and see the strangest things; go in through one door and
## come out of the other one much smaller (or much bigger); or listen to signals from the sky, and then everybody dances.

enum Job {SCOPE, HUT, SIGNAL}

## The telescope looks to the right and a little to the back.
const AIM := 0.38
## From the head of the tripod to the eyepiece.
const EYEPIECE := Vector2(-1.16, 0.22)
const BUBBLE := Vector3(2.15, 3.35, 0.9)
const COLORS: Array[Color] = [Color("#ffd23c"), Color("#ff5f6d"), Color("#8be36b"), Color("#b48bff")]
const DARK := Color("#4f97c8")

var _jobs: Array[Resident] = [null, null, null]
var _hut: Node3D
var _doors: Array[Node3D] = []
## Until when each door stays open (seconds of the place).
var _open: Array[float] = [-1.0, -1.0]
var _dish: Node3D
var _scope: Node3D
var _tip: Node3D
var _views: Array[Node3D] = []
var _view := 0
var _shown := 0.0  # 0..1, the bubble with the picture
var _frame := -9  # when somebody last looked through the telescope
var _pitch := 0.45
var _panes: StandardMaterial3D
var _work := 0.0  # something is going on inside
var _turn := 0.0
var _signal := 0.0
var _next_ring := 0.0


func _build() -> void:
	seats = 3
	guests = 3
	tall = 4.3
	rest = 12.0
	_hut = node("Hut")
	_doors = [node("Door0"), node("Door1")]
	_dish = node("Dish")
	_scope = node("Telescope")
	_tip = node("Tip")
	var panes := node("Panes") as MeshInstance3D
	_panes = (panes.mesh.surface_get_material(0) as StandardMaterial3D).duplicate()
	panes.material_override = _panes
	for i in 4:
		var view := node("View%d" % i)
		view.hide()
		for mesh: MeshInstance3D in [view] + view.find_children("*", "MeshInstance3D"):
			mesh.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			for k in mesh.mesh.get_surface_count():  # a picture, not a thing: no light and shade on it
				var look := mesh.mesh.surface_get_material(k).duplicate() as StandardMaterial3D
				look.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
				look.emission_enabled = false
				mesh.set_surface_override_material(k, look)
		_views.append(view)
	var who := Sprite3D.new()  # a penguin is there already
	who.texture = load("res://assets/ui/penguin_astronaut.png")
	who.pixel_size = 0.92 / who.texture.get_height()
	who.position = Vector3(0, 0.30, 0.22)
	who.name = "Who"
	_views[3].add_child(who)


func _live(delta: float) -> void:
	# the dish wanders about, or catches a signal
	_signal = maxf(0.0, _signal - delta)
	if _signal > 0.0:
		_turn += delta * 5.0 * smoothstep(0.0, 1.0, _signal - 3.4)
		_dish.rotation.y = lerp_angle(_dish.rotation.y, _turn, 1.0 - exp(-7.0 * delta))
		_next_ring -= delta
		if _next_ring <= 0.0:
			_next_ring = 0.45
			_ring()
	else:
		_dish.rotation.y = lerp_angle(_dish.rotation.y, 0.35 + 0.9 * sin(_time * 0.35), 1.0 - exp(-1.5 * delta))
		_turn = _dish.rotation.y
	_tip.scale = Vector3.ONE * (1.25 if fmod(_time, 1.4) < 0.25 else 0.85)
	# doors
	for i in 2:
		var goal := -1.75 if _time < _open[i] else 0.0
		_doors[i].rotation.y = lerpf(_doors[i].rotation.y, goal, 1.0 - exp(-9.0 * delta))
	# the machine inside
	_work = maxf(0.0, _work - delta)
	var shake := minf(_work, 1.0)
	_hut.scale = Vector3(1.0 + 0.012 * shake * sin(_time * 27.0), 1.0 + 0.022 * shake * sin(_time * 21.0), 1.0 + 0.012 * shake * cos(_time * 24.0))
	_panes.emission = DARK.lerp(COLORS[int(_time * 6.0) % 4], shake)
	_panes.emission_energy_multiplier = lerpf(0.05, 1.3, shake)
	# the telescope and its picture
	var looking := Engine.get_process_frames() - _frame <= 2
	var pitch := _pitch if looking else 0.45 + 0.06 * sin(_time * 0.5)
	_scope.rotation = Vector3(0, AIM + (0.0 if looking else 0.25 * sin(_time * 0.3)), lerpf(_scope.rotation.z, pitch, 1.0 - exp(-6.0 * delta)))
	if not looking or _shown < 0.0:
		_shown = move_toward(_shown, 0.0, delta * 4.0)
	_show_view()


func _show_view() -> void:
	for i in 4:
		_views[i].visible = i == _view and _shown > 0.01
	if _shown <= 0.01:
		return
	var view := _views[_view]
	var size := 0.88 * (_shown + 0.25 * sin(_shown * PI))
	var camera := enclosure.camera.global_basis.orthonormalized()
	view.global_transform = Transform3D(camera.scaled(Vector3.ONE * size), position + BUBBLE + camera.y * 0.05 * sin(_time * 2.0))
	view.rotate_object_local(Vector3.BACK, 0.06 * sin(_time * 1.7))
	if _view == 3:
		var who := view.get_node("Who") as Sprite3D
		who.position.y = 0.30 + absf(sin(_time * 4.0)) * 0.12
		who.rotation.z = sin(_time * 4.0) * 0.12


## Waves of a signal come down to the dish.
func _ring() -> void:
	var ring := MeshInstance3D.new()
	var shape := TorusMesh.new()
	shape.inner_radius = 0.80
	shape.outer_radius = 0.90
	shape.rings = 20
	shape.ring_segments = 6
	ring.mesh = shape
	var look := StandardMaterial3D.new()
	look.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	look.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	look.albedo_color = COLORS.pick_random()
	ring.material_override = look
	ring.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(ring)
	var way := Vector3(sin(_dish.rotation.y) * 0.73, 0.68, cos(_dish.rotation.y) * 0.73)
	var from := point("dish") - position + way * 0.5
	ring.basis = Basis(Quaternion(Vector3.UP, way))
	var fly := ring.create_tween()
	fly.tween_method(func(t: float) -> void:
		ring.position = from + way * (1.0 - t) * 1.7
		ring.scale = Vector3.ONE * lerpf(1.15, 0.25, t)
		look.albedo_color.a = 0.75 * minf(1.0, t * 3.0), 0.0, 1.0, 0.8)
	fly.tween_callback(ring.queue_free)


func _tapped() -> void:
	_listen()


func _listen() -> void:
	if _signal <= 0.0:
		for i in 3:
			get_tree().create_timer(0.05 + 0.22 * i).timeout.connect(func() -> void: sound("beep", -9.0, [1.0, 1.5, 1.25][i]))
	_signal = 5.0
	_next_ring = 0.0


func _play(who: Resident, hurry: bool) -> void:
	for i in 3:
		if _jobs[i] == who:
			_jobs[i] = null
	var free: Array = range(3).filter(func(i: int) -> bool: return not (is_instance_valid(_jobs[i]) and _jobs[i].toy == id))
	if free.is_empty():
		who.toy = ""
		return
	var job: int = Job.SCOPE if hurry and Job.SCOPE in free else free.pick_random()
	_jobs[job] = who
	match job:
		Job.SCOPE:
			_look(who)
		Job.HUT:
			_shrink(who)
		Job.SIGNAL:
			_receive(who)


# --- the telescope ---

func _look(who: Resident) -> void:
	var eye := float(Penguin.SHAPES[who.species]["head_z"]) + 0.03
	var head := point("scope")
	var forward := Vector3(cos(AIM), 0, -sin(AIM))
	var pitch := clampf(asin(clampf((head.y - position.y + 0.18 - eye) / 1.16, 0.0, 1.0)), 0.12, 0.95)
	var reach := -EYEPIECE.x * cos(pitch) + EYEPIECE.y * sin(pitch) + float(Penguin.SHAPES[who.species]["head"]) + 0.06
	var stand := head - forward * reach
	stand.y = map.height_at(stand)
	walk(who, stand.x - position.x - 0.2, stand.z - position.z + 0.2)
	enter(who)
	who.steps.append({"way": PackedVector3Array([stand]), "speed": 1.0})
	who.steps.append({"face": AIM + PI / 2.0})
	var seen_it := {"what": -1}
	who.steps.append({"act": func(time: float, delta: float) -> bool:
		_frame = Engine.get_process_frames()
		_pitch = pitch + 0.07 * sin(time * 2.6) * maxf(0.0, 1.0 - time / 1.6)  # searches the sky
		who.lean.x = 0.10
		who.watch = Vector2(0, 0.12)
		who.wings = 0.2 + 0.1 * sin(time * 3.0)
		if time > 1.5 and seen_it.what < 0:
			seen_it.what = (_view + 1 + randi() % 3) % 4
			_view = seen_it.what
			_shown = 0.01
			sound("crystal", -9.0, 1.1)
			puff(position + BUBBLE, 16, 180.0, 2.4, Color("#ffe69a"), 0.05, 0.7, Vector3.UP, 0.0)
		if seen_it.what >= 0:
			_shown = move_toward(maxf(_shown, 0.01), 1.0, delta * 3.0)
		if time > 2.3:  # what is THAT?!
			who.eyes = "open"
			who.beak = 0.8
			who.wings = 0.75 + 0.25 * sin(time * 16.0)
			who.position.y = stand.y + absf(sin(time * 8.0)) * 0.10
		return time > 4.6})
	who.steps.append({"call": func() -> void:
		who.position.y = stand.y
		who.watch = Vector2.INF
		who.quack()})
	# tells the player, and looks again to be sure
	who.steps.append({"face": 0.1})
	who.steps.append({"trick": ["hop", "admire", "flap"].pick_random()})
	who.steps.append({"face": AIM + PI / 2.0})
	who.steps.append({"act": func(time: float, delta: float) -> bool:
		_frame = Engine.get_process_frames()
		_pitch = pitch
		_view = maxi(int(seen_it.what), 0)
		_shown = move_toward(maxf(_shown, 0.01), 1.0, delta * 3.0)
		who.lean.x = 0.10
		who.eyes = "happy"
		who.wings = 0.4 + 0.3 * sin(time * 9.0)
		return time > 2.4})
	leave(who, 0.7, 2.3, ["dance", "wave", "wobble"].pick_random())


# --- in through one door, out of the other ---

func _shrink(who: Resident) -> void:
	var door := randi() % 2
	var ins: Array[Vector3] = [point("door0"), point("door0_in")]
	var outs: Array[Vector3] = [point("door1"), point("door1_in")]
	if door == 1:
		var other := ins
		ins = outs
		outs = other
	var size: float = [0.45, 0.45, 1.45].pick_random()
	var away := outs[0] - outs[1]
	walk(who, ins[0].x - position.x, ins[0].z - position.z)
	enter(who)
	who.steps.append({"way": PackedVector3Array([ins[0]]), "speed": 1.4})
	who.steps.append({"face": atan2(ins[1].x - ins[0].x, ins[1].z - ins[0].z)})
	who.steps.append({"call": func() -> void:
		_open[door] = _time + 1.5
		sound("creak", -12.0, 1.3)})
	who.steps.append({"wait": 0.4})
	who.steps.append({"act": func(time: float, _delta: float) -> bool:
		var t := minf(time / 0.8, 1.0)
		who.position = ins[0].lerp(ins[1] - (ins[0] - ins[1]) * 0.25, t)
		who.position.y = lerpf(ins[0].y, ins[1].y, smoothstep(0.1, 0.6, t)) + absf(sin(t * TAU)) * 0.10
		who.scale = Vector3.ONE * lerpf(1.0, minf(1.0, 1.15 / who.tall()), t)
		who.waddle = 1.0
		return t >= 1.0})
	# bubbling, banging and coloured lights
	who.steps.append({"act": func(time: float, delta: float) -> bool:
		who.hide()
		if time > 0.5:
			_work = maxf(_work, 0.7)
			if int(time * 3.2) != int((time - delta) * 3.2):
				sound(["beep", "bubbles", "boing", "beep", "click"].pick_random(), -14.0, randf_range(0.8, 1.6))
				puff(point("dish") + Vector3(-1.6, -0.6, 0.7), 5, 40.0, 1.6, COLORS.pick_random(), 0.10, 0.9, Vector3.UP, 1.0)
		return time > 3.0})
	who.steps.append({"call": func() -> void:
		_open[1 - door] = _time + 1.7
		sound("bell", -10.0, 1.5)})
	who.steps.append({"wait": 0.35})
	who.steps.append({"act": func(time: float, _delta: float) -> bool:
		var t := minf(time / 0.9, 1.0)
		who.show()
		who.scale = Vector3.ONE * lerpf(minf(size, 0.6), size, smoothstep(0.4, 1.0, t))
		who.rotation.y = atan2(away.x, away.z)
		who.position = (outs[1] - away * 0.2).lerp(outs[0] + away * 0.25, t)
		who.position.y = lerpf(outs[1].y, outs[0].y, smoothstep(0.35, 0.8, t)) + absf(sin(t * TAU * 1.5)) * 0.12
		who.waddle = 1.0
		return t >= 1.0})
	who.steps.append({"call": func() -> void: puff(who.position + Vector3.UP * 0.4, 14, 80.0, 2.0, COLORS.pick_random(), 0.06)})
	who.steps.append({"face": 0.0})
	# what has happened to me?
	who.steps.append({"act": func(time: float, _delta: float) -> bool:
		who.eyes = "open"
		who.beak = 0.9 if time < 2.2 else 0.0
		who.watch = Vector2(0.9 * signf(sin(time * 4.0)), -0.3 if size < 1.0 else 0.3)
		who.wings = 0.5 + 0.3 * signf(sin(time * 8.0))
		if time < 2.4:
			return false
		var t := minf((time - 2.4) / 0.5, 1.0)  # shakes itself back
		who.scale = Vector3.ONE * lerpf(size, 1.0, t) * (1.0 + 0.18 * sin(t * PI * 3.0) * (1.0 - t))
		return t >= 1.0})
	who.steps.append({"call": func() -> void:
		who.scale = Vector3.ONE
		who.watch = Vector2.INF
		who.quack()
		sound("boing", -8.0, 1.1)
		puff(who.position + Vector3.UP * 0.6, 24, 180.0, 2.6, Color("#ffd23c"), 0.06)})
	leave(who, clampf(outs[0].x - position.x, -3.0, 1.0), 2.0, ["wobble", "sneeze", "spin"].pick_random())


# --- signals ---

func _receive(who: Resident) -> void:
	walk(who, 0.2, 1.3)
	enter(who)
	who.steps.append({"face": PI + 0.25})
	who.steps.append({"call": _listen})
	who.steps.append({"act": func(time: float, _delta: float) -> bool:  # listens with the whole body
		who.watch = Vector2(0.25 * sin(time * 2.0), 0.6)
		who.wings = 0.9 if fmod(time, 0.9) < 0.45 else 0.3
		who.lean.y = 0.12 * sin(time * 7.0)
		return time > 2.2})
	who.steps.append({"call": func() -> void:
		who.watch = Vector2.INF
		who.lean = Vector2.ZERO
		who.quack()
		_party()})
	who.steps.append({"face": 0.0})
	for trick: String in ["dance", "spin", "dance"]:
		who.steps.append({"trick": trick})
	leave(who, 0.4, 2.2, "flap")


## A message from the stars: everybody on this land dances.
func _party() -> void:
	sound("cheer", -14.0)
	puff(point("dish"), 40, 60.0, 5.0, COLORS.pick_random(), 0.07, 1.4)
	for who in enclosure.residents:
		if who.toy == "" and not who.away and not who.held and enclosure.island.at(who.position) == self:
			who.stop()
			who.steps.append({"wait": randf_range(0.0, 0.4), "eyes": "happy"})
			who.steps.append({"face": randf_range(-0.5, 0.5)})
			for trick: String in ["dance", ["spin", "flap", "hop"].pick_random(), "dance"]:
				who.steps.append({"trick": trick})
