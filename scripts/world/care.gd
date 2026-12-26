class_name Care
extends Node3D
## Looking after one penguin close to the camera: petting, washing, brushing, feeding. The tool follows the finger.

const FOAM_NEEDED := 16
const TUFTS := 16
const FISH_NEEDED := 3
## Metres of stroking that make a penguin blissful.
const PETTING := 3.2

var enclosure: Enclosure
var who: Resident
var tool := ""
## 0..1 of the current care.
var progress := 0.0

var _finger := Vector2.INF
var _last_touch := {}
var _idle := 0.0
var _finishing := false
var _landed := false
var _leap: Tween
var _foam: Array[Node3D] = []
var _dirt: Array[Node3D] = []
var _tufts: Array[Node3D] = []
var _eaten := 0
## The fish under the finger is gone: a new one needs a new touch.
var _swallowed := false
var _hearts := 0.0
var _scrub: AudioStreamPlayer
var _brush: AudioStreamPlayer
var _rubbing := 0.0
var _foam_look: StandardMaterial3D


func _ready() -> void:
	_scrub = Sounds.loop(self, "scrub", -6.0)
	_brush = Sounds.loop(self, "brush", -6.0)
	_foam_look = StandardMaterial3D.new()
	_foam_look.albedo_color = Color("#ffffff")
	_foam_look.roughness = 0.3
	_foam_look.rim_enabled = true
	_foam_look.rim = 0.6


func start(penguin: Resident, spot: Vector3, first_tool: String) -> void:
	who = penguin
	who.held = true
	who.away = false
	_landed = false
	_swallowed = false
	_finishing = false
	_finger = Vector2.INF
	var from := who.position
	var high := 0.6 + from.distance_to(spot) * 0.25
	_leap = who.create_tween().set_parallel()
	var leap := _leap
	leap.tween_method(func(t: float) -> void: penguin.position = from.lerp(spot, t) + Vector3.UP * sin(t * PI) * high, 0.0, 1.0, 0.65)
	leap.tween_property(who, "rotation:y", who.rotation.y + wrapf(-who.rotation.y, -PI, PI), 0.5)
	leap.chain().tween_callback(func() -> void: _landed = true)
	if who.wish == "sponge":
		_get_dirty()
	elif who.wish == "brush":
		_get_fluffy()
	choose(first_tool)


func choose(what: String) -> void:
	if who == null or _finishing:
		return
	if tool != what:
		progress = 0.0
	tool = what
	_idle = 1.6
	_eaten = 0
	enclosure.hud.show_tool(tool)
	if tool == "brush" and _tufts.is_empty() and who.needs("brush"):
		_get_fluffy()


func finish() -> void:
	if _leap and _leap.is_running():  # left in the middle of the jump: onto the snow at once
		_leap.kill()
		who.position.y = enclosure.ground(who.position).height_at(who.position)
	for list: Array[Node3D] in [_foam, _dirt, _tufts]:
		_clear(list)
	_scrub.stop()
	_brush.stop()
	who.held = false
	who.stop()
	who.watch = Vector2.INF
	who.wings = 0.0
	who.steps.append({"trick": "hop"})
	who = null
	tool = ""
	progress = 0.0


static func _clear(list: Array[Node3D]) -> void:
	for node in list:
		if is_instance_valid(node):
			node.queue_free()
	list.clear()


func _unhandled_input(event: InputEvent) -> void:
	if who == null:
		return
	var click := event as InputEventMouseButton
	if click and click.button_index == MOUSE_BUTTON_LEFT:
		if click.pressed:
			_finger = click.position
			_swallowed = false
		else:
			_let_go(click.position)
			_swallowed = false
		_last_touch = {}
		if click.pressed:
			_rub()
	var move := event as InputEventMouseMotion
	if move and _finger != Vector2.INF:
		# fast fingers: every few pixels count
		var from := _finger
		var parts := clampi(ceili(from.distance_to(move.position) / 22.0), 1, 12)
		for i in parts:
			_finger = from.lerp(move.position, float(i + 1) / parts)
			_rub()


func _process(delta: float) -> void:
	if who == null:
		return
	_rubbing = maxf(0.0, _rubbing - delta * 4.0)
	_sound(_scrub, tool == "sponge" and _rubbing > 0.0)
	_sound(_brush, tool == "brush" and _rubbing > 0.0)
	enclosure.hud.set_progress(progress)
	if _finishing:
		return
	_idle += delta
	if _finger != Vector2.INF:
		enclosure.hud.move_tool(_finger)
	elif _idle > 3.0 and _landed:
		_show_how()
	else:
		enclosure.hud.hide_tool()
	var pleased := _rubbing > 0.0 and tool in ["hand", "brush"]
	who.eyes = "happy" if pleased else "open"
	if not pleased:
		who.lean = who.lean.lerp(Vector2.ZERO, 1.0 - exp(-5.0 * delta))
		who.wings = move_toward(who.wings, 0.0, delta * 2.0)
	# eyes on the finger
	var middle := enclosure.camera.unproject_position(who.global_position + Vector3(0, who.tall() * 0.7, 0))
	var look := (_finger - middle) / 500.0 if _finger != Vector2.INF else Vector2.ZERO
	who.watch = Vector2(clampf(look.x, -0.5, 0.5), clampf(-look.y, -0.35, 0.35))
	who.beak = move_toward(who.beak, 1.0 if tool == "fish" and _finger != Vector2.INF else 0.0, delta * 6.0)


static func _sound(player: AudioStreamPlayer, on: bool) -> void:
	if on and not player.playing:
		player.play(randf_range(0.0, 1.0))
	elif not on and player.playing:
		player.stop()


## Nobody touches anything: a ghost of the tool shows what to do (the player may not read yet).
func _show_how() -> void:
	var middle := enclosure.camera.unproject_position(who.global_position + Vector3(0, who.tall() * 0.55, 0))
	var t := _idle * 2.2
	if tool == "fish":
		var beak := enclosure.camera.unproject_position(who.beak_position())
		enclosure.hud.move_tool(enclosure.hud.tool_place("fish").lerp(beak, smoothstep(0.0, 0.7, fposmod(t * 0.22, 1.0))), true)
	else:
		enclosure.hud.move_tool(middle + Vector2(sin(t) * 90.0, sin(t * 0.5) * 110.0), true)


## The button with the star: the penguin shows its own special trick.
func show_number() -> void:
	if who == null or _finishing or not _landed or who.busy:
		return
	_finger = Vector2.INF
	_idle = -2.0
	who.watch = Vector2.INF
	who.lean = Vector2.ZERO
	who.wings = 0.0
	who.quack()
	who.trick("signature")


## A fish pulled out of its button.
func carry_fish(at: Vector2, held: bool) -> void:
	if _finishing:
		enclosure.hud.hide_tool()
		return
	if tool != "fish":
		choose("fish")
	if held:
		if not _swallowed:
			_finger = at
			_rub()
	else:
		_let_go(at)
		_swallowed = false


## A fish let go near the beak flies into it.
func _let_go(at: Vector2) -> void:
	if _finger != Vector2.INF and tool == "fish" and _landed and not _finishing:
		var beak := enclosure.camera.unproject_position(who.beak_position())
		if at.distance_to(beak) < 260.0:
			_finger = beak
			_feed()
	_finger = Vector2.INF


## The finger is on the screen: does what the tool does.
func _rub() -> void:
	if _finishing or not _landed:
		return
	_idle = 0.0
	if tool == "fish":
		_feed()
		return
	var camera := enclosure.camera
	var touch := who.touch_point(camera.project_ray_origin(_finger), camera.project_ray_normal(_finger))
	if touch.is_empty():
		_last_touch = {}
		return
	var step := 0.0
	if not _last_touch.is_empty() and _last_touch.part == touch.part:
		step = (_last_touch.at as Vector3).distance_to(touch.at)
	_last_touch = touch
	if step > 0.004:
		_rubbing = 1.0
	match tool:
		"hand":
			_pet(touch, step)
		"sponge":
			_soap(touch)
		"brush":
			_comb(touch, step)
	if progress >= 1.0:
		_done()


func _pet(touch: Dictionary, step: float) -> void:
	progress = minf(1.0, progress + step / PETTING)
	who.lean = who.lean.lerp(Vector2(0.0, clampf(float(touch.at.x) * 0.5, -0.16, 0.16)), 0.15)
	who.wings = 0.25 + 0.15 * sin(progress * 30.0)
	_hearts += step
	if _hearts > 0.45:
		_hearts = 0.0
		MenuBay.hearts(enclosure, who, 1)
		if randf() < 0.35:
			Sounds.play(self, "coo", -8.0, who.pitch * randf_range(0.95, 1.08))


## How far around the finger a tool works: more on a big belly.
func _reach() -> float:
	return 0.28 * maxf(1.0, (Penguin.SHAPES[who.species]["body"] as Vector3).x / 0.5)


func _soap(touch: Dictionary) -> void:
	var part := who.part(touch.part)
	for spot: Node3D in _dirt.duplicate():
		if spot.get_parent() == part and spot.position.distance_to(touch.at) < _reach():
			_dirt.erase(spot)
			var fade := create_tween()
			fade.tween_property(spot, "scale", Vector3.ONE * 0.01, 0.25)
			fade.tween_callback(spot.queue_free)
	if _foam.all(func(blob: Node3D) -> bool: return blob.get_parent() != part or blob.position.distance_to(touch.at) > 0.105):
		var bubble := _ball(0.115, _foam_look)
		part.add_child(bubble)
		bubble.position = touch.at
		bubble.scale = Vector3.ONE * 0.1
		create_tween().tween_property(bubble, "scale", Vector3.ONE * randf_range(0.75, 1.25), 0.3) \
			.set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		_foam.append(bubble)
	progress = minf(1.0, float(_foam.size()) / FOAM_NEEDED)
	if not _dirt.is_empty():
		progress = minf(progress, 0.95)


func _comb(touch: Dictionary, step: float) -> void:
	if not who.needs("brush"):  # tidy already: it simply likes it
		progress = minf(1.0, progress + step / PETTING)
		return
	var part := who.part(touch.part)
	for tuft: Node3D in _tufts.duplicate():
		if tuft.get_parent() == part and tuft.position.distance_to(touch.at) < _reach():
			_tufts.erase(tuft)
			var fall := create_tween()
			fall.tween_property(tuft, "scale", Vector3(1.2, 0.05, 1.2), 0.22)
			fall.tween_callback(tuft.queue_free)
	progress = 1.0 - float(_tufts.size()) / TUFTS


func _feed() -> void:
	var beak := enclosure.camera.unproject_position(who.beak_position())
	if _finger.distance_to(beak) > 120.0:
		return
	_finger = Vector2.INF
	_swallowed = true
	enclosure.hud.hide_tool()
	_eaten += 1
	progress = float(_eaten) / FISH_NEEDED
	Sounds.play(self, "munch", -5.0, who.pitch)
	var chew := create_tween()
	for i in 3:
		chew.tween_property(who, "beak", 0.0, 0.08)
		chew.tween_property(who, "beak", 0.7, 0.08)
	chew.tween_property(who, "beak", 0.0, 0.08)
	if _eaten >= FISH_NEEDED:
		_done()


## Everything done: the finale of each care, then coins.
func _done() -> void:
	_finishing = true
	progress = 1.0
	_finger = Vector2.INF
	enclosure.hud.hide_tool()
	var penguin := who
	var used := tool
	who.watch = Vector2.INF
	who.eyes = "happy"
	match used:
		"sponge":
			await _shower()
		"hand":
			MenuBay.hearts(enclosure, who, 8)
			who.trick("spin")
			who.quack()
		"brush":
			_sparkle()
			who.trick("flap")
			who.quack()
		"fish":
			who.trick("hop")
			MenuBay.hearts(enclosure, who, 4)
	if who != penguin:  # the player has already left
		return
	who.cared[used] = Time.get_ticks_msec() / 1000.0
	enclosure.reward(who, used)
	await get_tree().create_timer(1.8).timeout
	if who != penguin:
		return
	_finishing = false
	progress = 0.0
	tool = ""
	choose("hand")  # clean, tidy and full: now it can only be cuddled


func _shower() -> void:
	var penguin := who
	Sounds.play(self, "shower", -5.0)
	var tween := create_tween().set_parallel()
	for i in _foam.size():
		tween.tween_property(_foam[i], "scale", Vector3.ONE * 0.01, 0.35).set_delay(0.3 + 0.9 * i / _foam.size())
	for i in 9:
		enclosure.drops(who.global_position + Vector3(randf_range(-0.3, 0.3), who.tall() + 0.5, 0.2), 10, 70.0, 1.6)
		await get_tree().create_timer(0.16).timeout
		if who != penguin:
			return
	_clear(_foam)
	Sounds.play(self, "shake", -5.0, who.pitch)
	who.trick("shake")
	enclosure.drops(who.global_position + Vector3(0, who.tall() * 0.6, 0.2), 40, 90.0, 3.6)
	await get_tree().create_timer(0.7).timeout
	if who == penguin:
		_sparkle()


func _sparkle() -> void:
	for i in 9:
		var star := Label3D.new()
		star.text = "✦"
		star.font_size = 96
		star.pixel_size = 0.0026
		star.outline_size = 14
		star.modulate = Color("#fff3b0")
		star.outline_modulate = Color("#ffb52e")
		star.billboard = BaseMaterial3D.BILLBOARD_ENABLED
		star.no_depth_test = true
		enclosure.add_child(star)
		star.global_position = who.global_position + Vector3(randf_range(-0.65, 0.65), randf_range(0.2, who.tall() + 0.15), 0.6)
		star.scale = Vector3.ONE * 0.01
		var shine := create_tween()
		shine.tween_property(star, "scale", Vector3.ONE * randf_range(0.7, 1.4), 0.2).set_delay(i * 0.09)
		shine.tween_property(star, "scale", Vector3.ONE * 0.01, 0.35)
		shine.tween_callback(star.queue_free)


static func _ball(radius: float, look: Material) -> MeshInstance3D:
	var mesh := SphereMesh.new()
	mesh.radius = radius
	mesh.height = radius * 2.0
	mesh.radial_segments = 14
	mesh.rings = 7
	mesh.material = look
	var out := MeshInstance3D.new()
	out.mesh = mesh
	return out


## Turns a node on the skin so that its Y axis sticks out.
static func _stick_out(node: Node3D, at: Vector3, out: Vector3) -> void:
	var side := out.cross(Vector3.FORWARD if absf(out.z) < 0.9 else Vector3.UP).normalized()
	node.transform = Transform3D(Basis(side, out, side.cross(out)), at)


func _get_dirty() -> void:
	_clear(_dirt)
	var mud := StandardMaterial3D.new()
	mud.albedo_color = Color("#8a6a4c")
	for place: Array in [["Body", -0.5, 0.1], ["Body", 0.45, -0.25], ["Body", 0.1, 0.45], ["Body", -0.15, -0.5], ["Head", 0.75, 0.25], ["Head", -0.35, 0.72]]:
		var spot := _ball(0.12, mud)
		who.part(place[0]).add_child(spot)
		_put_on(spot, place[0], place[1], place[2])
		spot.scale = Vector3(randf_range(0.8, 1.2), 0.16, randf_range(0.7, 1.0))
		_dirt.append(spot)


## Feathers stand on end and wait for the brush.
func _get_fluffy() -> void:
	var shape: Dictionary = Penguin.SHAPES[who.species]
	for i in TUFTS:
		var head := i % 4 == 3
		var angle := lerpf(-1.25, 1.25, fmod(i * 0.618, 1.0))
		var up := lerpf(-0.6, 0.55, fmod(i * 0.377 + 0.1, 1.0)) if not head else randf_range(0.62, 0.85)
		var mesh := CylinderMesh.new()
		mesh.top_radius = 0.0
		mesh.bottom_radius = 0.055
		mesh.height = 0.24
		mesh.radial_segments = 7
		var look := StandardMaterial3D.new()
		look.albedo_color = shape["back"] if head or absf(angle) > 1.0 else (shape["belly"] as Color).darkened(0.10)
		mesh.material = look
		var tuft := Node3D.new()
		for k in 3:
			var feather := MeshInstance3D.new()
			feather.mesh = mesh
			feather.position = Vector3((k - 1) * 0.04, 0.08, 0)
			feather.rotation.z = -(k - 1) * 0.45
			tuft.add_child(feather)
		var part := "Head" if head else "Body"
		who.part(part).add_child(tuft)
		_put_on(tuft, part, angle, up)
		tuft.scale = Vector3.ONE * 0.05
		create_tween().tween_property(tuft, "scale", Vector3.ONE, 0.35).set_delay(0.5 + i * 0.03) \
			.set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		_tufts.append(tuft)


## Puts a node on the skin: the angle from the front and the height -1..1.
func _put_on(node: Node3D, part: String, angle: float, up: float) -> void:
	var shape: Dictionary = Penguin.SHAPES[who.species]
	var body: Vector3 = shape["body"]
	var tall: float = body.y if part == "Body" else float(shape["head"]) * 0.94
	var wide: float = body.x if part == "Body" else float(shape["head"])
	var at := who.on_skin(part, Vector3(sin(angle) * wide, up * tall, cos(angle) * wide))
	_stick_out(node, at, Vector3(at.x / (wide * wide), at.y / (tall * tall), at.z / (wide * wide)).normalized())
