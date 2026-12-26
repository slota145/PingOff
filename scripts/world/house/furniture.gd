class_name Furniture
extends Node3D
## One piece of furniture in the ice house (house.gd). The model with its empty nodes Sit0.., Lie0.. and Stand0.. is enough: penguins come, sit,
## sleep or stand there. A script scripts/world/house/<id>.gd may add more: setup(), live(), play(), arrive(), at_work(), leave().
##
## What every script has to keep: penguins get only steps through use() and take(), tweens are made on the node they move,
## and nothing remembers a penguin by itself (users of a place: user_of()).

const STAR := Color("#fff6c8")

static var _star: Mesh
static var _soft: Texture2D

var id := ""
var house: House
var model: Node3D
## Where it stands: {room, x, z, turn} (HousePlan).
var place: Dictionary = {}
## Its size, not turned.
var box := AABB()
var time := randf() * 10.0
## Places for penguins, in the order of their numbers.
var sits: Array[Node3D] = []
var lies: Array[Node3D] = []
var stands: Array[Node3D] = []
## Seconds a penguin stays, from - to.
var stay := Vector2(5.0, 9.0)
var _users: Dictionary[Node3D, Resident] = {}
var _press: Tween


static func make(what: String, home: House) -> Furniture:
	var path := "res://scripts/world/house/%s.gd" % what
	var piece: Furniture = (load(path) as GDScript).new() if ResourceLoader.exists(path) else Furniture.new()
	piece.id = what
	piece.house = home
	return piece


func _ready() -> void:
	model = load_model(id)
	add_child(model)
	box = box_of(model)
	for mark: Node3D in model.find_children("*", "Node3D"):
		for kind: Array in [["Sit", sits], ["Lie", lies], ["Stand", stands]]:
			if str(mark.name).begins_with(kind[0]) and str(mark.name).trim_prefix(kind[0]).is_valid_int():
				(kind[1] as Array[Node3D]).append(mark)
	if Catalog.FURNITURE[id].on == "floor":
		_add_shadow()
	setup()


func _process(delta: float) -> void:
	time += delta
	live(delta)


# --- every piece has its own ---

## Finds the moving parts of the model: node("Door").
func setup() -> void:
	pass


## One frame of its quiet life.
func live(_delta: float) -> void:
	pass


## Tapped: somebody comes and uses it; those already here are happy. Scripts do their own show first and then call super().
func play() -> void:
	delight()
	invite(true)


## A penguin has just sat down, lain down or come up to it.
func arrive(_who: Resident, _slot: Node3D) -> void:
	pass


## Every frame while a penguin is there; t = seconds since it came.
func at_work(_who: Resident, _slot: Node3D, _t: float, _delta: float) -> void:
	pass


## The penguin goes away (not called when the player takes it or the piece away).
func leave(_who: Resident, _slot: Node3D) -> void:
	pass


# --- penguins ---

func slots() -> Array[Node3D]:
	return sits + lies + stands


## Who is here, or on the way here; null = the place is free.
func user_of(slot: Node3D) -> Resident:
	var who: Variant = _users.get(slot)
	return who if is_instance_valid(who) and who.toy == id else null


## Penguins that have arrived.
func guests() -> Array[Resident]:
	var out: Array[Resident] = []
	for slot in slots():
		var who := user_of(slot)
		if who and not who.steps.is_empty() and who.steps[0].has("act"):
			out.append(who)
	return out


func free_slot() -> Node3D:
	var free := slots().filter(func(slot: Node3D) -> bool: return user_of(slot) == null)
	return free.pick_random() if not free.is_empty() else null


## A penguin comes to a free place: the nearest one with nothing to do, at once when the player waits. False = nobody can.
func invite(hurry: bool, who: Resident = null) -> bool:
	var slot := free_slot()
	if slot == null:
		return false
	if who == null:
		who = house.free_friend(_at(slot))
	if who == null:
		return false
	use(who, slot, hurry)
	return true


## The whole visit: there, being there, and back to the floor.
func use(who: Resident, slot: Node3D, hurry := false) -> void:
	take(who)
	_users[slot] = who
	var standing := slot in stands
	# short ones lie higher up, so that the head is on the pillow
	var up := slot.global_basis.z * minf(0.0, float(Penguin.SHAPES[who.species]["top"]) - 1.65) * 0.5 if slot in lies else Vector3.ZERO
	var to := _at(slot) + up
	var near := house.plan.free_near(to)
	if standing and near.distance_to(to) < 0.5:
		to = near  # the way it can really go
	bring(who, near, hurry)
	who.steps.append({"call": func() -> void: who.away = true})
	if not standing:
		var far := near.distance_to(to)
		who.steps.append({"jump": to, "high": 0.45 + far * 0.18, "time": 0.42 + far * 0.05})
	elif near != to:
		who.steps.append({"jump": to, "high": 0.4, "time": 0.4})
	var long := randf_range(stay.x, stay.y)
	var stance := "stand" if standing else "lie" if slot in lies else "sit"
	who.steps.append({"act": func(t: float, delta: float) -> bool:
		if t - delta <= 0.0001:
			who.stance = stance
			who.eyes = "sleep" if stance == "lie" else "happy"
			arrive(who, slot)
		# goes along with seats that swing or roll
		var there := to if standing else _at(slot) + up
		who.position = there if t > 0.3 else who.position.lerp(there, 1.0 - exp(-14.0 * delta))
		var turn := slot.global_basis.get_rotation_quaternion()
		who.quaternion = turn if t > 0.7 else who.quaternion.slerp(turn, 1.0 - exp(-12.0 * delta))
		at_work(who, slot, t, delta)
		return t >= long})
	who.steps.append({"call": func() -> void:
		leave(who, slot)
		who.rotation = Vector3(0, who.rotation.y, 0)
		who.stance = "stand"
		who.eyes = "open"})
	if not standing:
		who.steps.append({"jump": near, "high": 0.4, "time": 0.45})
	who.steps.append({"call": func() -> void:
		who.away = false
		who.toy = ""})


## The penguin drops everything and belongs to this piece; stop() or its next plan sets it free again.
func take(who: Resident) -> void:
	for slot: Node3D in _users.keys():
		if user_of(slot) == null or user_of(slot) == who:
			_users.erase(slot)
	who.stop()
	who.toy = id


## Comes to a place on the floor: with leaps when the player waits or there is no way, otherwise on foot.
func bring(who: Resident, to: Vector3, hurry: bool) -> void:
	var way := house.plan.way(who.position, to)
	var far := who.position.distance_to(to)
	if way.is_empty() or hurry and far > 0.8:
		who.steps.append({"jump": to, "high": 0.6 + far * 0.14, "time": 0.45 + far * 0.035})
	else:
		who.steps.append({"way": way, "speed": 1.8 if hurry else 1.1})


## Those here already laugh and wave.
func delight() -> void:
	for who in guests():
		who.eyes = "happy"
		who.quack()
		MenuBay.hearts(house, who, 2)
		if who.stance != "lie":
			who.trick("wave" if randf() < 0.5 else "flap")


## All leave at once (the piece is being moved).
func clear() -> void:
	for slot: Node3D in _users:
		var who := user_of(slot)
		if who:
			leave(who, slot)
			who.stop()
	_users.clear()


func _at(slot: Node3D) -> Vector3:
	return house.to_local(slot.global_position)


# --- standing there ---

func stand(where: Dictionary) -> void:
	place = where.duplicate()
	transform = HousePlan.spot(id, place)


## How far along the ray it is touched; INF = missed.
func touched(from: Vector3, direction: Vector3) -> float:
	var back := global_transform.affine_inverse()
	var small := box.size.x < 0.8 or box.size.y < 0.8
	var at: Variant = box.grow(0.14 if small else 0.04).intersects_ray(back * from, back.basis * direction)
	return from.distance_to(global_transform * (at as Vector3)) if at != null else INF


func press() -> void:
	Sounds.play(self, "click", -6.0)
	if _press:
		_press.kill()
	_press = model.create_tween()
	_press.tween_property(model, "scale", Vector3(1.06, 0.90, 1.06), 0.08)
	_press.tween_property(model, "scale", Vector3.ONE, 0.45).set_trans(Tween.TRANS_ELASTIC).set_ease(Tween.EASE_OUT)


## Suddenly here.
func pop() -> void:
	if _press:
		_press.kill()
	model.scale = Vector3.ONE * 0.05
	_press = model.create_tween()
	_press.tween_property(model, "scale", Vector3.ONE, 0.6).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)


# --- help ---

## A model of tools/blender/furniture_*.py: the colours are painted on its points, the glowing ones need no light.
static func load_model(what: String) -> Node3D:
	var out: Node3D = (load("res://assets/models/house/%s.glb" % what) as PackedScene).instantiate()
	for mesh: MeshInstance3D in out.find_children("*", "MeshInstance3D"):
		for i in mesh.mesh.get_surface_count():
			var look := mesh.mesh.surface_get_material(i) as StandardMaterial3D
			look.vertex_color_use_as_albedo = true
			if look.resource_name == "paint_glow":
				look.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
				mesh.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			elif look.resource_name == "glass":
				look.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
				look.albedo_color.a = 0.45
				mesh.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return out


static func box_of(what: Node3D) -> AABB:
	var out := AABB()
	for mesh: MeshInstance3D in what.find_children("*", "MeshInstance3D"):
		var to := Transform3D.IDENTITY
		var up: Node = mesh
		while up != what:
			to = (up as Node3D).transform * to
			up = up.get_parent()
		var part := to * mesh.get_aabb()
		out = part if out.size == Vector3.ZERO else out.merge(part)
	return out


func node(what: String) -> Node3D:
	return model.find_child(what, true, false) as Node3D


## A soft dark spot on the floor under it.
func _add_shadow() -> void:
	var size: Vector2 = Catalog.FURNITURE[id].size
	var spot := MeshInstance3D.new()
	var quad := PlaneMesh.new()
	quad.size = size + Vector2.ONE * 0.45
	quad.material = _fading(Color(0.16, 0.12, 0.20, 0.55))
	spot.mesh = quad
	spot.position.y = 0.012
	spot.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(spot)


static func _fading(color: Color) -> StandardMaterial3D:
	if _soft == null:
		var fade := Gradient.new()
		fade.offsets = PackedFloat32Array([0.0, 0.45, 1.0])
		fade.colors = PackedColorArray([Color(1, 1, 1, 1), Color(1, 1, 1, 0.55), Color(1, 1, 1, 0)])
		var picture := GradientTexture2D.new()
		picture.gradient = fade
		picture.fill = GradientTexture2D.FILL_RADIAL
		picture.fill_from = Vector2(0.5, 0.5)
		picture.fill_to = Vector2(1.0, 0.5)
		_soft = picture
	var look := StandardMaterial3D.new()
	look.albedo_texture = _soft
	look.albedo_color = color
	look.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	look.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	return look


## A soft round light in the air.
static func halo(at: Vector3, size: float, color: Color, to: Node3D) -> MeshInstance3D:
	var look := _fading(color)
	look.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED
	look.billboard_keep_scale = true
	var quad := QuadMesh.new()
	quad.size = Vector2.ONE * size
	quad.material = look
	var out := MeshInstance3D.new()
	out.mesh = quad
	out.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	out.position = at
	to.add_child(out)
	return out


## Drops, crumbs, feathers; at = in the space of the piece.
func puff(at: Vector3, amount := 14, color := Color.WHITE, size := 0.05, speed := 2.6, fall := -7.0) -> void:
	Puff.burst(house, house.to_local(to_global(at)), amount, 45.0, speed, color, size, 0.8, Vector3.UP, fall)


## A little star that shines up and is gone; at = in the space of the piece.
func twinkle(at: Vector3, size := 0.16) -> void:
	if _star == null:
		_star = _make_star()
	var star := MeshInstance3D.new()
	star.mesh = _star
	star.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	star.position = at
	star.scale = Vector3.ONE * 0.01
	add_child(star)
	var shine := star.create_tween()
	shine.tween_property(star, "scale", Vector3.ONE * size, 0.22).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	shine.tween_property(star, "scale", Vector3.ONE * 0.01, 0.35)
	shine.tween_callback(star.queue_free)


## A hop of a part, back to where it rests.
func hop(part: Node3D, high := 0.25, time_ := 0.45) -> void:
	if part == null:
		return
	if not part.has_meta("rest"):
		part.set_meta("rest", part.position)
	var rest: Vector3 = part.get_meta("rest")
	if part.has_meta("hop") and is_instance_valid(part.get_meta("hop")):
		(part.get_meta("hop") as Tween).kill()
	var jump := part.create_tween()
	part.set_meta("hop", jump)
	jump.tween_property(part, "position", rest + Vector3(0, high, 0), time_ * 0.4).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	jump.tween_property(part, "position", rest, time_ * 0.6).set_trans(Tween.TRANS_BOUNCE).set_ease(Tween.EASE_OUT)


static func _make_star() -> Mesh:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in 8:
		for k: Array in [[0.0, i], [1.0 if i % 2 == 0 else 0.22, i], [1.0 if i % 2 == 1 else 0.22, i + 1]]:
			var a: float = -float(k[1]) * TAU / 8.0
			tool.add_vertex(Vector3(cos(a), sin(a), 0) * float(k[0]))
	var look := StandardMaterial3D.new()
	look.albedo_color = STAR
	look.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	look.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED
	look.billboard_keep_scale = true
	look.cull_mode = BaseMaterial3D.CULL_DISABLED
	tool.set_material(look)
	return tool.commit()
