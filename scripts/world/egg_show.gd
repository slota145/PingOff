class_name EggShow
extends Node3D
## Opening an egg: it falls into the snow, the player taps it three times, and with every tap it may turn into a rarer
## one. The rarer the penguin, the bigger the show. The herd gathers round and cheers.
## What is inside is already decided and saved (Save.buy_egg) before the show starts.

const SPOT := Vector3(-2.3, 0, 1.0)
const SIZE := 0.9
## Half the height of the egg model (tools/blender/eggs.py).
const HALF := 1.05
## The hole that opens first, above the middle of the egg.
const HOLE := 0.36
## A penguin curled up in the egg.
const CURLED := 0.62
const TAPS := 3
## How far the camera is from the egg.
const FAR := 6.4
const NIGHT := Color("#121c47")

var enclosure: Enclosure
var active := false
## Waiting for taps / showing the card.
var ready_to_tap := false
var done := false

var _prize := {}
var _rarity := 0
var _climb: Array[int] = []
var _taps := 0
var _pivot: Node3D
var _egg: Node3D
var _look: StandardMaterial3D
var _shards: Array[MeshInstance3D] = []
var _speeds: Array[Vector3] = []
var _spins: Array[Vector3] = []
var _star: Resident
## Instead of a penguin: something to wear, an animal, a decoration.
var _thing: Node3D
var _crowd: Array[Resident] = []
var _seats: Array[Vector3] = []
var _taken: Array[Vector3] = []
var _rays: MeshInstance3D
var _rays_look: ShaderMaterial
var _sky: MeshInstance3D
var _sky_look: ShaderMaterial
var _lamp: OmniLight3D
var _env: Environment
var _day := {}
var _shake := 0.0
var _tremble := 0.0
var _time := 0.0
var _hint := 0.0
var _next_wiggle := 1.0
var _extras: Array[Node] = []


func _ready() -> void:
	var world: WorldEnvironment = enclosure.get_node("Env")
	_env = world.environment.duplicate()  # the night must not stay in the scene file's copy
	world.environment = _env
	_rays = _sheet(Vector2(7, 7), "rays")
	_rays_look = _rays.material_override
	_sky = _sheet(Vector2(180, 120), "aurora")
	_sky_look = _sky.material_override
	_sky.position = Vector3(-2, 58, -45)
	_lamp = OmniLight3D.new()
	_lamp.omni_range = 7.0
	_lamp.light_energy = 0.0
	add_child(_lamp)


func _sheet(size: Vector2, shader: String) -> MeshInstance3D:
	var sheet := MeshInstance3D.new()
	var quad := QuadMesh.new()
	quad.size = size
	sheet.mesh = quad
	var look := ShaderMaterial.new()
	look.shader = load("res://assets/shaders/%s.gdshader" % shader)
	sheet.material_override = look
	sheet.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	sheet.hide()
	add_child(sheet)
	return sheet


## prize: {species, rarity, new, again, up} or {thing, rarity} from Save.buy_egg().
func start(prize: Dictionary) -> void:
	active = true
	Game.music.hush = true
	done = false
	ready_to_tap = false
	_prize = prize
	_rarity = 0
	_taps = 0
	_tremble = 0.0
	_climb = plan_climb(prize.rarity)
	var spot := SPOT
	spot.y = enclosure.map.height_at(spot)
	position = spot
	_look = StandardMaterial3D.new()
	_look.roughness = 0.35
	_look.emission_enabled = true
	_look.emission_operator = BaseMaterial3D.EMISSION_OP_MULTIPLY
	_look.emission = Color.WHITE
	_look.emission_energy_multiplier = 0.0
	_paint()
	_pivot = Node3D.new()
	add_child(_pivot)
	_egg = (load("res://assets/models/egg.glb") as PackedScene).instantiate()
	_egg.scale = Vector3.ONE * SIZE
	_egg.position.y = HALF * SIZE - 0.06
	_pivot.add_child(_egg)
	_shards.clear()
	for mesh: MeshInstance3D in _egg.find_children("*", "MeshInstance3D"):
		for i in mesh.mesh.get_surface_count():
			if mesh.mesh.surface_get_material(i).resource_name == "shell":
				mesh.set_surface_override_material(i, _look)
		mesh.visible = mesh.name == "Egg"
		if str(mesh.name).begins_with("Shard"):
			_shards.append(mesh)
	_rays.position = Vector3(0, 1.1, -0.9)
	_rays_look.set_shader_parameter("strength", 0.0)
	_rays.show()
	_lamp.position = Vector3(0, 2.2, 1.8)
	# somebody the player already has: it sneaked into the egg when nobody was looking
	_star = null if prize.has("thing") else enclosure.resident(prize.species)
	if _star:
		enclosure.drops(_star.position + Vector3(0, 0.6, 0), 24)
		_star.stop()
		_star.held = true
		_star.hide()
	_gather()
	_aim(1.15, FAR, 0.8)
	_pivot.position.y = 9.0
	var fall := create_tween()
	fall.tween_interval(0.55)
	fall.tween_property(_pivot, "position:y", 0.0, 0.55).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	fall.tween_callback(_landed)
	_squash(fall, 0.72, 0.09)
	_squash(fall, 1.12, 0.12)
	_squash(fall, 1.0, 0.15)
	fall.tween_callback(func() -> void:
		ready_to_tap = true
		_hint = 0.0)


## Which rarity the egg has after every tap. Never goes down, ends one step early for the grand prize:
## its last change comes when everybody thinks the show is over.
static func plan_climb(rarity: int) -> Array[int]:
	var ups := mini(rarity, TAPS)
	var taps := range(TAPS)
	taps.shuffle()
	var lucky := taps.slice(0, ups)
	var out: Array[int] = []
	var now := 0
	for i in TAPS:
		if i in lucky:
			now += 1
		out.append(now)
	return out


func _paint() -> void:
	var picture: Texture2D = load("res://assets/models/egg_%s.png" % Catalog.EGGS[_rarity])
	_look.albedo_texture = picture
	_look.emission_texture = picture


func _squash(tween: Tween, height: float, time: float) -> void:
	var wide := 1.0 + (1.0 - height) * 0.6
	tween.tween_property(_pivot, "scale", Vector3(wide, height, wide), time).set_trans(Tween.TRANS_SINE)


func _aim(height: float, far: float, time: float) -> void:
	var at := position + Vector3(0, height + 0.55, far)
	enclosure.move_camera(Transform3D(Basis.IDENTITY, at).looking_at(position + Vector3(0, height, 0)), 40.0, time)


func _landed() -> void:
	Sounds.play(self, "egg_land", -2.0)
	enclosure.drops(global_position + Vector3(0, 0.1, 0), 60, 75.0, 4.5, Color.WHITE)
	_shake = 0.10
	_buzz(60)
	for who in _crowd:
		who.trick("hop")


static func _buzz(time: int) -> void:
	if OS.has_feature("mobile"):
		Input.vibrate_handheld(time)


# --- the herd ---

## Everybody on dry land jumps closer and looks at the egg; swimmers join when they come out of the water.
func _gather() -> void:
	_seats = enclosure.map.seats(position, enclosure.residents.size())
	_taken.assign(_seats)
	_crowd.clear()
	var guests := enclosure.residents.filter(func(who: Resident) -> bool: return not who.away and who != _star and enclosure.island.at(who.position) == null)
	guests.sort_custom(func(a: Resident, b: Resident) -> bool: return a.tall() < b.tall())
	for who: Resident in guests:
		join(who)


## The penguin in the egg, as long as the show lasts.
func star() -> Resident:
	return _star if active else null


func join(who: Resident) -> void:
	who.stop()
	who.held = true
	_crowd.append(who)
	var to := who.position
	if not _seats.is_empty():
		to = _seats.pop_front()
		if active and ready_to_tap:  # a late one takes a seat on its own side
			_seats.append(to)
			_seats.sort_custom(func(a: Vector3, b: Vector3) -> bool: return a.distance_to(who.position) < b.distance_to(who.position))
			to = _seats.pop_front()
	elif blocks(to):  # no seat left: at least out of the picture
		to = aside(to)
	else:  # it does not disturb anybody there
		return
	_taken.append(to)
	var from := who.position
	var high := 0.6 + from.distance_to(to) * 0.22
	var turn := atan2(position.x - to.x, position.z - to.z) * 0.55  # half to the egg, half to the player
	var leap := who.create_tween().set_parallel()
	leap.tween_method(func(t: float) -> void: who.position = from.lerp(to, t) + Vector3.UP * sin(t * PI) * high, 0.0, 1.0, 0.7)
	leap.tween_property(who, "rotation:y", who.rotation.y + wrapf(turn - who.rotation.y, -PI, PI), 0.6)


## Would somebody standing here hide the egg, or stand right behind it?
func blocks(at: Vector3) -> bool:
	var front := at.z - position.z
	var side := absf(at.x - position.x)
	if front < 0.25:  # beside and behind it, like the seats
		return front > -3.4 and side < 1.45
	return front < FAR + 1.0 and side < maxf(1.6, (FAR - front) * 0.85 + 0.7)  # everything the camera sees


## A free place on the snow where nobody is in the way, if possible on the same side: no leaping past the egg.
func aside(from: Vector3) -> Vector3:
	var best := position + Vector3(0, 0, -3.5)
	var most := -1.0
	for i in 80:
		var at := enclosure.map.random_place(enclosure.map.land_at(position))
		if blocks(at) or (i < 60 and (at.x - position.x) * (from.x - position.x) < 0.0):
			continue
		var gap := 9.0
		for other in _taken:
			gap = minf(gap, at.distance_to(other))
		if gap > most:
			most = gap
			best = at
		if gap > 1.0:
			break
	return best


## A trick going through the herd from left to right, like a wave in a stadium.
func _cheer(trick: String, gap := 0.12, rounds := 1) -> void:
	var line := _crowd.duplicate()
	line.sort_custom(func(a: Resident, b: Resident) -> bool: return a.position.x < b.position.x)
	var wave := create_tween()
	for i in rounds:
		for place in line.size():
			wave.tween_callback(func() -> void:
				if is_instance_valid(line[place]):  # the show may end sooner and send somebody to the igloo
					line[place].eyes = "happy"
					line[place].trick(trick))
			wave.tween_interval(gap)
		wave.tween_interval(0.35)


# --- tapping ---

func _unhandled_input(event: InputEvent) -> void:
	if not active:
		return
	var click := event as InputEventMouseButton
	if click == null or not click.pressed or click.button_index != MOUSE_BUTTON_LEFT:
		return
	if ready_to_tap:
		tap()  # anywhere: small fingers do not have to aim
	elif done and _thing:
		_thing_jumps()
	elif done and _star.hit(enclosure.camera, click.position):
		_star.poke()


func tap() -> void:
	ready_to_tap = false
	_hint = 0.0
	enclosure.hud.hide_tool()
	var before := _rarity
	_rarity = _climb[_taps]
	(_egg.find_child("Crack%d" % _taps) as Node3D).show()
	_taps += 1
	Sounds.play(self, "egg_crack", -2.0, 0.9 + 0.12 * _taps)
	_buzz(40 + 30 * _taps)
	_shake = 0.05 + 0.03 * _taps
	enclosure.drops(global_position + Vector3(0, 1.2, 0.8), 14, 70.0, 3.0, Color("#fff1d6"))
	var hit := create_tween()
	_squash(hit, 0.84, 0.06)
	_squash(hit, 1.08, 0.09)
	_squash(hit, 1.0, 0.12)
	if _rarity > before:
		await _wait(0.18)
		_upgrade()
		await _wait(1.1)
	else:
		_cheer("wobble", 0.05)
		await _wait(0.35)
	if _taps < TAPS:
		ready_to_tap = true
		return
	await _wait(0.2)
	if _prize.rarity == Catalog.COSMIC:
		await _launch()
	else:
		await _peep()
		_burst()
	await _wait(1.4 + 0.35 * int(_prize.rarity))
	_reveal()


## The egg turns round and becomes a rarer one.
func _upgrade() -> void:
	var color := Catalog.COLORS[_rarity]
	Sounds.play(self, "egg_upgrade", -3.0, 0.86 + 0.13 * _rarity)
	_buzz(120)
	var turn := create_tween().set_parallel()
	turn.tween_property(_egg, "rotation:y", TAU, 0.9).from(0.0).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	turn.tween_property(_pivot, "position:y", 0.45, 0.25).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_QUAD)
	turn.tween_property(_pivot, "position:y", 0.0, 0.35).set_delay(0.45).set_trans(Tween.TRANS_BOUNCE).set_ease(Tween.EASE_OUT)
	turn.tween_property(_look, "emission_energy_multiplier", 3.0, 0.2)
	turn.tween_callback(func() -> void:
		_paint()
		enclosure.hud.flash(Color(color, 0.45), 0.5)
		_sparkle(color, 30 + 20 * _rarity)).set_delay(0.22)
	turn.tween_property(_look, "emission_energy_multiplier", 0.12 * _rarity, 0.6).set_delay(0.3)
	_rays_look.set_shader_parameter("color", color)
	turn.tween_method(func(v: float) -> void: _rays_look.set_shader_parameter("strength", v), 0.2 * (_rarity - 1), 0.25 + 0.2 * _rarity, 0.5)
	_lamp.light_color = color
	turn.tween_property(_lamp, "light_energy", 0.5 * _rarity, 0.4)
	if _rarity >= Catalog.LEGENDARY:
		_night(true)
	_cheer("hop" if _rarity > 1 else "flap", 0.06)


## Drum roll, silence, and two eyes in the hole.
func _peep() -> void:
	Sounds.play(self, "egg_drumroll", -5.0)
	_tremble = 1.0
	await _wait(1.45)
	_tremble = 0.0
	if _prize.has("thing"):
		await _wait(0.25)
		_open_shell()
		return
	_place_star()
	_star.scale = Vector3.ONE * CURLED
	var shape: Dictionary = Penguin.SHAPES[_star.species]
	var eyes: float = float(shape.head_z) + float(shape.head) * 0.12
	_star.position = position + Vector3(0, HALF * SIZE - 0.06 + HOLE * SIZE - eyes * CURLED, 0.10)
	_open_shell()
	Sounds.play(self, "egg_crack", -6.0, 1.5)
	_fly(0, Vector3(0.6, 2.6, 3.4))
	await _wait(0.85)


## The whole egg becomes loose pieces standing in the same place.
func _open_shell() -> void:
	for mesh: MeshInstance3D in _egg.find_children("*", "MeshInstance3D"):
		mesh.visible = mesh in _shards
	_speeds.clear()
	_spins.clear()
	for shard in _shards:
		_speeds.append(Vector3.ZERO)
		_spins.append(Vector3.ZERO)


func _fly(i: int, speed: Vector3) -> void:
	_speeds[i] = speed
	_spins[i] = Vector3(randf_range(-7, 7), randf_range(-7, 7), randf_range(-7, 7))


func _place_star() -> void:
	if _star == null:
		_star = enclosure._add(_prize.species, position)
		_star.steps.clear()
		_star.held = true
	_star.position = position
	_star.rotation = Vector3.ZERO
	_star.show()


func _shell_flies(power: float) -> void:
	for i in _shards.size():
		if _speeds[i] == Vector3.ZERO:
			var out := _shards[i].position.normalized()
			_fly(i, out * power * randf_range(0.8, 1.3) + Vector3(0, power * 0.5, 0))


func _burst() -> void:
	var rarity: int = _prize.rarity
	var color := Catalog.COLORS[rarity]
	Sounds.play(self, "egg_burst", 0.0)
	_buzz(150 + 100 * rarity)
	_shake = 0.10 + 0.05 * rarity
	enclosure.hud.flash(Color(1, 1, 1, 0.8), 0.45)
	_shell_flies(3.6)
	enclosure.drops(global_position + Vector3(0, 0.8, 0), 50, 80.0, 5.0, Color.WHITE)
	if _prize.has("thing"):
		_show_thing()
		_shine(color, 0.45 + 0.2 * rarity)
		Sounds.play(self, "power", -4.0)
		_cheer(["flap", "hop", "dance", "dance"][rarity], 0.06)
		if rarity > Catalog.COMMON:
			Sounds.play(self, "confetti", -4.0)
			_confetti(90)
		if rarity >= Catalog.EPIC:
			Sounds.play(self, "fireworks", -4.0)
			_fireworks(6, 0.38)
		if rarity >= Catalog.LEGENDARY:
			Sounds.play(self, "choir", -3.0)
			_gold_rain()
		return
	var grow := create_tween().set_parallel()
	grow.tween_property(_star, "scale", Vector3.ONE, 0.5).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	grow.tween_property(_star, "position", position, 0.35).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	_star.eyes = "happy"
	_star.quack()
	_shine(color, 0.45 + 0.2 * rarity)
	match rarity:
		Catalog.COMMON:
			_star.trick("flop")
			_cheer("flap", 0.05)
		Catalog.RARE:
			_star.trick("spin")
			Sounds.play(self, "confetti", -4.0)
			_confetti(90)
			_cheer("hop", 0.08)
		Catalog.EPIC:
			_star.trick("spin")
			Sounds.play(self, "confetti", -5.0)
			Sounds.play(self, "fireworks", -4.0)
			_confetti(90)
			_fireworks(6, 0.38)
			_cheer("dance", 0.05)
		Catalog.LEGENDARY:
			_star.trick("dance")
			Sounds.play(self, "choir", -2.0)
			_gold_rain()
			_fireworks(4, 0.6)
			_cheer("dance", 0.08)


## The grand prize: the golden egg turns into a galaxy, starts like a rocket and blows up among the stars.
## The king comes down from the sky, and the herd makes a wave.
func _launch() -> void:
	Sounds.play(self, "egg_drumroll", -4.0)
	_tremble = 1.6
	await _wait(1.45)
	_rarity = Catalog.COSMIC
	_upgrade()
	await _wait(1.0)
	Sounds.play(self, "rocket", 0.0)
	_buzz(900)
	_tremble = 2.2
	_shake = 0.22
	var fire := _particles(120, 0.7, Color("#ffb52e"), 0.13)
	fire.one_shot = false
	fire.explosiveness = 0.0
	fire.direction = Vector3.DOWN
	fire.spread = 24.0
	fire.initial_velocity_min = 3.0
	fire.initial_velocity_max = 6.0
	fire.gravity = Vector3.ZERO
	_pivot.add_child(fire)
	fire.emitting = true
	await _wait(0.6)
	var up := create_tween()
	up.tween_property(_pivot, "position:y", 17.0, 1.7).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN)
	await _wait(0.35)
	var at := position + Vector3(0, 1.7, 6.4)
	enclosure.move_camera(Transform3D(Basis.IDENTITY, at).looking_at(position + Vector3(0, 8.4, -4.0)), 55.0, 1.3)
	for who in _crowd:
		who.watch = Vector2(0, 0.5)
	await _wait(1.75)  # silence: only the sky
	fire.emitting = false
	_pivot.position.y = 6.5
	_open_shell()
	_shell_flies(6.0)
	Sounds.play(self, "egg_burst", 2.0, 0.8)
	Sounds.play(self, "fireworks", -1.0)
	enclosure.hud.flash(Color.WHITE, 0.9)
	_buzz(500)
	_shake = 0.3
	_fireworks(12, 0.24, 3.0)
	await _wait(1.3)
	Sounds.play(self, "fanfare", 0.0)
	_place_star()
	_star.scale = Vector3.ONE
	_star.eyes = "happy"
	_star.position = position + Vector3(0, 6.5, 0)
	_rays.position.y = 7.4
	_shine(Catalog.COLORS[Catalog.COSMIC], 1.2)
	var land := create_tween().set_parallel()
	land.tween_property(_star, "position", position, 2.8).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)
	land.tween_property(_star, "wings", 0.9, 0.4)
	land.tween_property(_star, "rotation:y", TAU, 2.8).from(0.0).set_trans(Tween.TRANS_SINE)
	land.tween_property(_rays, "position:y", 1.1, 2.8).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)
	_aim(1.15, FAR, 2.6)
	_gold_rain()
	for who in _crowd:
		who.watch = Vector2.INF
	await _wait(2.8)
	_star.rotation.y = 0.0
	_star.trick("hop")
	_star.quack()
	_shake = 0.12
	enclosure.drops(global_position + Vector3(0, 0.1, 0), 50, 80.0, 4.0, Color.WHITE)
	_confetti(120)
	_cheer("hop", 0.16, 3)


# --- the end ---

func _reveal() -> void:
	done = true
	if _thing:
		enclosure.hud.show_thing(_prize.thing, finish)
		return
	_star.eyes = "open"
	_star.playful = true
	enclosure.hud.show_card(_prize.species, _prize.rarity, _prize.new, finish)
	if not _prize.new:
		enclosure.hud.show_snow(_prize.again, _prize.up)
	if _prize.up:
		_snow_star()
	var star := _star
	get_tree().create_timer(1.4, false).timeout.connect(func() -> void:  # its best number, for the player
		if is_instance_valid(star) and star == _star and not star.busy:
			star.trick("signature"))


## The thing from the egg floats above the snow and turns slowly, about as big as a small penguin.
func _show_thing() -> void:
	_thing = Node3D.new()
	var model := thing_model(_prize.thing)
	var box := box_of(model)
	model.position = -box.get_center()
	var middle := Node3D.new()
	middle.add_child(model)
	middle.scale = Vector3.ONE * 1.15 / maxf(0.01, maxf(box.size.y, maxf(box.size.x, box.size.z) * 0.8))
	_thing.add_child(middle)
	add_child(_thing)
	_thing.position = Vector3(0, 0.95, 0.1)
	_thing.create_tween().tween_property(_thing, "scale", Vector3.ONE, 0.6).from(Vector3.ONE * 0.1).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)


func _thing_jumps() -> void:
	Sounds.play(self, "boing", -8.0, 1.2)
	var jump := _thing.create_tween()
	jump.tween_property(_thing, "scale", Vector3(1.2, 0.8, 1.2), 0.08)
	jump.tween_property(_thing, "scale", Vector3.ONE, 0.5).set_trans(Tween.TRANS_ELASTIC).set_ease(Tween.EASE_OUT)


static func thing_model(id: String) -> Node3D:
	var folder: String = {"wear": "wear", "pet": "pets", "decor": "decor"}[Catalog.THINGS[id].kind]
	var model: Node3D = (load("res://assets/models/%s/%s.glb" % [folder, id]) as PackedScene).instantiate()
	for mesh: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
		for i in mesh.mesh.get_surface_count():
			var look := mesh.mesh.surface_get_material(i) as StandardMaterial3D
			if look and (look.resource_name.begins_with("paint") or look.resource_name == "gauze"):
				look.vertex_color_use_as_albedo = true
				if look.resource_name == "paint_glow":
					look.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	return model


## The space a model takes, also before it is in the scene.
static func box_of(model: Node3D) -> AABB:
	var box := AABB()
	for mesh: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false) + ([model] if model is MeshInstance3D else []):
		var at := mesh.transform
		var up := mesh.get_parent()
		while mesh != model and up != model and up is Node3D:
			at = (up as Node3D).transform * at
			up = up.get_parent()
		var own := at * mesh.get_aabb()
		box = own if box.size == Vector3.ZERO else box.merge(own)
	return box


## A snow star: a shower of flakes, and at once the new thing it brings.
func _snow_star() -> void:
	Sounds.play(self, "egg_upgrade", -2.0, 1.25)
	Sounds.play(self, "cheer", -6.0)
	enclosure.hud.flash(Color(0.75, 0.93, 1.0, 0.6), 0.6)
	var flakes := _papers(60, 2.6, Vector2(0.3, 0.3), load("res://assets/icons/snowflake.svg"))
	flakes.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	flakes.emission_box_extents = Vector3(3.6, 0.4, 1.4)
	flakes.direction = Vector3.DOWN
	flakes.initial_velocity_min = 0.8
	flakes.initial_velocity_max = 1.6
	flakes.gravity = Vector3(0, -0.5, 0)
	_throw(flakes, Vector3(0, 4.4, -1.0))
	_cheer("hop", 0.08)
	enclosure.refresh_snow()
	if _star.snow == 1:
		enclosure.tracks.ring(_star.species, position, 1.25)


## The button on the card (or the phone's back button, once the card is there).
func finish() -> void:
	if not active or not done:
		return
	active = false
	Game.music.hush = false
	done = false
	for who in _crowd:
		who.held = false
		who.stop()
	_crowd.clear()
	if _star:
		_star.playful = false
		_star.held = false
		_star.stop()
		_star.steps.append({"trick": "hop"})
		_star = null
	if _thing:
		_thing.queue_free()
		_thing = null
	_pivot.queue_free()
	_shards.clear()
	for extra in _extras:
		if is_instance_valid(extra):
			extra.queue_free()
	_extras.clear()
	_night(false)
	_shine(Color.WHITE, 0.0)
	enclosure.egg_finished()
	if _prize.has("thing"):
		enclosure.new_thing(_prize.thing)


func _process(delta: float) -> void:
	_time += delta
	var camera := enclosure.camera
	_shake = move_toward(_shake, 0.0, delta * 0.30)
	camera.h_offset = randf_range(-1, 1) * _shake
	camera.v_offset = randf_range(-1, 1) * _shake
	if not active:
		return
	if _thing:
		_thing.rotation.y = sin(_time * 1.3) * 0.7
		_thing.position.y = 0.95 + sin(_time * 2.4) * 0.05
	# somebody inside is impatient
	if ready_to_tap:
		_next_wiggle -= delta
		if _next_wiggle <= 0.0:
			_next_wiggle = randf_range(1.3, 2.2)
			var wiggle := create_tween()
			for angle: float in [0.10, -0.10, 0.06, 0.0]:
				wiggle.tween_property(_pivot, "rotation:z", angle, 0.09)
			if _prize.has("thing"):
				Sounds.play(self, "beep", -22.0, 1.3)
			else:
				Sounds.play(self, "quack_1", -20.0, Catalog.PITCH[_prize.species] * 1.1)
		_hint += delta
		if _hint > 1.2:  # a hand shows what to do
			var at := camera.unproject_position(global_position + Vector3(0.25, 0.75, 0.8))
			enclosure.hud.move_tool(at + Vector2(0, absf(sin(_time * 4.0)) * 46.0), true)
	elif _tremble > 0.0:
		_pivot.rotation.z = sin(_time * 55.0) * 0.035 * _tremble
	for i in _speeds.size():
		if i < _shards.size() and _speeds[i] != Vector3.ZERO and _shards[i].visible:
			_speeds[i].y -= 9.0 * delta
			_shards[i].position += _speeds[i] * delta
			_shards[i].rotation += _spins[i] * delta
			_shards[i].scale *= 1.0 - 0.7 * delta
			if _shards[i].global_position.y < -1.5:
				_shards[i].hide()


func _wait(time: float) -> void:
	await get_tree().create_timer(time).timeout


# --- light and fireworks ---

func _shine(color: Color, strength: float) -> void:
	_rays_look.set_shader_parameter("color", color)
	var from: float = _rays_look.get_shader_parameter("strength")
	var glow := create_tween().set_parallel()
	glow.tween_method(func(v: float) -> void: _rays_look.set_shader_parameter("strength", v), from, strength, 0.4)
	_lamp.light_color = color
	glow.tween_property(_lamp, "light_energy", strength, 0.4)


func _night(on: bool) -> void:
	var sun: DirectionalLight3D = enclosure.get_node("%Sun")
	if on == not _day.is_empty():
		return
	if on:
		_day = {"sky": _env.background_color, "light": _env.ambient_light_energy, "sun": sun.light_energy}
		_sky.show()
	var sea: ShaderMaterial = ((enclosure.get_node("Sea") as MeshInstance3D).mesh as PlaneMesh).material
	var dusk := create_tween().set_parallel()
	dusk.tween_property(_env, "background_color", NIGHT if on else _day.sky, 0.9)
	dusk.tween_property(_env, "ambient_light_energy", 0.34 if on else _day.light, 0.9)
	dusk.tween_property(sun, "light_energy", 0.20 if on else _day.sun, 0.9)
	dusk.tween_method(func(v: float) -> void: sea.set_shader_parameter("night", v), 0.0 if on else 1.0, 1.0 if on else 0.0, 0.9)
	dusk.tween_method(func(v: float) -> void: _sky_look.set_shader_parameter("strength", v), 0.0 if on else 1.0, 1.0 if on else 0.0, 0.9)
	if not on:
		_day = {}
		dusk.chain().tween_callback(_sky.hide)


## A burst of little glowing balls; the caller adds it to the scene and starts it.
func _particles(amount: int, life: float, color: Color, size: float) -> CPUParticles3D:
	var burst := CPUParticles3D.new()
	var mesh := SphereMesh.new()
	mesh.radius = size / 2.0
	mesh.height = size
	mesh.radial_segments = 6
	mesh.rings = 3
	var look := StandardMaterial3D.new()
	look.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	look.albedo_color = color
	mesh.material = look
	burst.mesh = mesh
	burst.amount = amount
	burst.lifetime = life
	burst.one_shot = true
	burst.explosiveness = 1.0
	burst.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var fade := Curve.new()
	fade.add_point(Vector2(0, 1))
	fade.add_point(Vector2(0.6, 0.8))
	fade.add_point(Vector2(1, 0))
	burst.scale_amount_curve = fade
	return burst


func _throw(burst: CPUParticles3D, at: Vector3) -> void:
	_extras.append(burst)
	burst.position = at  # before it enters the scene: the particles start at once
	add_child(burst)
	burst.emitting = true


func _sparkle(color: Color, amount: int) -> void:
	var burst := _particles(amount, 0.9, color.lerp(Color.WHITE, 0.3), 0.10)
	burst.spread = 180.0
	burst.initial_velocity_min = 2.0
	burst.initial_velocity_max = 5.0
	burst.gravity = Vector3(0, -2.0, 0)
	_throw(burst, Vector3(0, 1.0, 0))


func _fireworks(count: int, gap: float, high := 0.0) -> void:
	var show_ := create_tween()
	for i in count:
		show_.tween_callback(func() -> void:
			var color: Color = [Color("#ff5f6d"), Color("#ffd93b"), Color("#5fe0ff"), Color("#7dff8a"), Color("#ff8fe8")][i % 5]
			var burst := _particles(70, 1.3, color, 0.13)
			burst.spread = 180.0
			burst.initial_velocity_min = 3.4
			burst.initial_velocity_max = 4.2
			burst.damping_min = 1.5
			burst.damping_max = 2.0
			burst.gravity = Vector3(0, -1.6, 0)
			_throw(burst, Vector3((1.0 if i % 2 == 0 else -1.0) * randf_range(1.2, 4.2), high + randf_range(2.6, 4.2), randf_range(-4.5, -2.5))))
		show_.tween_interval(gap)


func _confetti(amount: int) -> void:
	for side: float in [-1.0, 1.0]:
		var burst := _papers(amount / 2, 3.0, Vector2(0.10, 0.15), null)
		var colors := Gradient.new()
		colors.interpolation_mode = Gradient.GRADIENT_INTERPOLATE_CONSTANT
		colors.offsets = PackedFloat32Array([0.0, 0.2, 0.4, 0.6, 0.8])
		colors.colors = PackedColorArray([Color("#ff5f6d"), Color("#ffd93b"), Color("#49a8ff"), Color("#5fd068"), Color("#ff8fe8")])
		burst.color_initial_ramp = colors
		burst.one_shot = true
		burst.explosiveness = 0.95
		burst.direction = Vector3(-side * 0.45, 1, 0)
		burst.spread = 22.0
		burst.initial_velocity_min = 4.5
		burst.initial_velocity_max = 8.0
		burst.damping_min = 1.5
		burst.damping_max = 2.5
		burst.gravity = Vector3(0, -3.6, 0)
		_throw(burst, Vector3(side * 2.4, 0.2, 0.6))


## Golden coins falling from the sky (just for joy, they do not count).
func _gold_rain() -> void:
	var rain := _papers(70, 3.2, Vector2(0.26, 0.26), load("res://assets/ui/coin.png"))
	rain.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	rain.emission_box_extents = Vector3(4.5, 0.5, 2.0)
	rain.direction = Vector3.DOWN
	rain.spread = 5.0
	rain.initial_velocity_min = 1.0
	rain.initial_velocity_max = 2.0
	rain.gravity = Vector3(0, -0.7, 0)
	_throw(rain, Vector3(0, 5.6, -1.2))


func _papers(amount: int, life: float, size: Vector2, picture: Texture2D) -> CPUParticles3D:
	var burst := CPUParticles3D.new()
	var quad := QuadMesh.new()
	quad.size = size
	var look := StandardMaterial3D.new()
	look.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	look.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	look.vertex_color_use_as_albedo = true
	look.cull_mode = BaseMaterial3D.CULL_DISABLED
	if picture:
		look.albedo_texture = picture
		look.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
	quad.material = look
	burst.mesh = quad
	burst.amount = amount
	burst.lifetime = life
	burst.angle_min = -180.0
	burst.angle_max = 180.0
	burst.angular_velocity_min = -260.0
	burst.angular_velocity_max = 260.0
	burst.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return burst
