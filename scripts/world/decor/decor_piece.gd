class_name DecorPiece
extends Node3D
## One decoration of the bay (decor.gd). Its own script says what it does; here is what they share.

## Size of the ice floes (their model is 2.2 m wide, the snow 0.24 m above the water).
const FLOE := 0.86
const STAR := Color("#ffffff")

## Shared by all.
static var _star: Mesh
static var _glow: Texture2D

var id := ""
var decor: Decor
var enclosure: Enclosure
var model: Node3D
var spot := Vector4.ZERO
## Where it stands, on the snow or on its floe.
var home := Vector3.ZERO
## Touch area in metres.
var wide := 0.6
var tall := 1.5
## Near enough to the camera to move.
var seen := true
var _was_seen := true
var time := randf() * 10.0
## Circles on the ground nobody walks through: x, z (from the middle, before turning) and radius.
var feet: Array[Vector3] = [Vector3(0, 0, 0.35)]
## How big its ice floe is.
var raft := FLOE
var _floe: Node3D
var _press: Tween
var _falling: Tween


static func make(what: String, all: Decor) -> DecorPiece:
	var path := "res://scripts/world/decor/%s.gd" % what
	var piece: DecorPiece = (load(path) as GDScript).new() if ResourceLoader.exists(path) else DecorPiece.new()
	piece.id = what
	piece.decor = all
	piece.enclosure = all.enclosure
	return piece


func _ready() -> void:
	model = load_model(id)
	add_child(model)
	setup()


func _process(delta: float) -> void:
	if not seen:
		if _was_seen:
			_was_seen = false
			rest()
		return
	_was_seen = true
	time += delta
	if _floe:
		_floe.position.y = enclosure.map.water + sin(time * 1.1) * 0.035
		_floe.rotation = Vector3(sin(time * 0.8) * 0.018, spot.x, cos(time * 0.9) * 0.022)
		if not falling():
			model.position.y = _floe.position.y + 0.24 * raft - position.y
		model.rotation = Vector3(_floe.rotation.x, 0, _floe.rotation.z)
	live(delta)


# --- every decoration has its own ---

## Finds the moving parts of the model.
func setup() -> void:
	pass


## One frame of its quiet life; only when somebody can see it.
func live(_delta: float) -> void:
	pass


## Put away or out of sight: music stops, everything goes back to its place.
func rest() -> void:
	pass


## Tapped.
func play() -> void:
	pass


## Now and then a penguin comes by on its own.
func visit() -> void:
	pass


# --- standing there ---

func stand(where: Vector4) -> void:
	spot = where
	rotation.y = where.z
	home = Vector3(where.x, enclosure.map.height_at(Vector3(where.x, 0, where.y)), where.y)
	if where.w > 0.0:
		home.y = enclosure.map.water + 0.24 * raft
		if _floe == null:
			_floe = load_model("floe")
			_floe.scale = Vector3.ONE * raft
			add_child(_floe)
			_floe.top_level = true
		_floe.position = Vector3(where.x, enclosure.map.water, where.y)
	elif _floe:
		_floe.queue_free()
		_floe = null
		model.rotation = Vector3.ZERO
	position = home
	model.position = Vector3.ZERO


func blocks() -> Array[Vector3]:
	var out: Array[Vector3] = []
	if spot.w > 0.0:
		return out
	for foot in feet:
		var at := Vector3(foot.x, 0, foot.y).rotated(Vector3.UP, spot.z)
		out.append(Vector3(spot.x + at.x, spot.y + at.z, foot.z))
	return out


## How far the finger is from the middle: 0..1 = touched.
func miss(camera: Camera3D, point: Vector2) -> float:
	var middle := home + Vector3(0, tall / 2.0, 0)
	if camera.is_position_behind(middle):
		return INF
	var centre := camera.unproject_position(middle)
	var across := maxf(34.0, centre.distance_to(camera.unproject_position(middle + camera.global_basis.x * wide)))
	var up := maxf(34.0, centre.distance_to(camera.unproject_position(middle + Vector3(0, tall / 2.0 + 0.12, 0))) + 8.0)
	return ((point - centre) / Vector2(across, up)).length()


func press() -> void:
	Sounds.play(self, "click", -4.0)
	if falling():
		return
	if _press:
		_press.kill()
	_press = model.create_tween()
	_press.tween_property(model, "scale", Vector3(1.08, 0.88, 1.08), 0.08)
	_press.tween_property(model, "scale", Vector3.ONE, 0.45).set_trans(Tween.TRANS_ELASTIC).set_ease(Tween.EASE_OUT)


## Out of sight and without moving; come_back() makes it live again.
func go_away() -> void:
	if _press:
		_press.kill()
	if _falling:
		_falling.kill()
	model.scale = Vector3.ONE
	rest()
	hide()
	process_mode = Node.PROCESS_MODE_DISABLED


func come_back() -> void:
	process_mode = Node.PROCESS_MODE_INHERIT
	show()


## Suddenly here, in a cloud of snow.
func pop() -> void:
	Puff.burst(decor, home + Vector3(0, 0.4, 0), 40, 70.0, 3.6, Color.WHITE, 0.08)
	model.scale = Vector3.ONE * 0.05
	_press = model.create_tween()
	_press.tween_property(model, "scale", Vector3.ONE, 0.7).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)


func falling() -> bool:
	return _falling != null and _falling.is_running()


## New: falls from the sky.
func fall() -> void:
	if _falling:
		_falling.kill()
	if _press:
		_press.kill()
	model.scale = Vector3.ONE
	model.position.y = 9.0
	_falling = model.create_tween()
	_falling.tween_property(model, "position:y", 0.0, 0.65).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	_falling.tween_callback(func() -> void:
		Sounds.play(self, "egg_land", -2.0)
		Sounds.play(self, "confetti", -5.0)
		Sounds.play(self, "cheer", -6.0)
		if _floe:
			enclosure.splash(home + Vector3(0.9, 0, 0.6))
		Puff.burst(decor, home, 60, 80.0, 5.0, Color.WHITE, 0.09)
		for color in Toys.NOTES:
			Puff.burst(decor, home + Vector3(0, 0.6, 0), 16, 50.0, 7.5, color, 0.06, 1.5))
	_falling.tween_property(model, "scale", Vector3(1.25, 0.7, 1.25), 0.07)
	_falling.tween_property(model, "scale", Vector3.ONE, 0.7).set_trans(Tween.TRANS_ELASTIC).set_ease(Tween.EASE_OUT)
	_falling.tween_callback(play)


# --- help ---

## A model of tools/blender/decor.py: the colours are painted on its points, the glowing ones need no light.
static func load_model(what: String) -> Node3D:
	var out: Node3D = (load("res://assets/models/decor/%s.glb" % what) as PackedScene).instantiate()
	for mesh: MeshInstance3D in out.find_children("*", "MeshInstance3D"):
		for i in mesh.mesh.get_surface_count():
			var look := mesh.mesh.surface_get_material(i) as StandardMaterial3D
			look.vertex_color_use_as_albedo = true
			if look.resource_name == "paint_glow":
				look.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
				mesh.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return out


func node(what: String) -> Node3D:
	return model.find_child(what, true, false) as Node3D


## A soft round light in the air.
func halo(at: Vector3, size: float, color: Color, to: Node3D = null) -> MeshInstance3D:
	if _glow == null:
		var fade := Gradient.new()
		fade.offsets = PackedFloat32Array([0.0, 0.35, 1.0])
		fade.colors = PackedColorArray([Color(1, 1, 1, 1), Color(1, 1, 1, 0.42), Color(1, 1, 1, 0)])
		var picture := GradientTexture2D.new()
		picture.gradient = fade
		picture.fill = GradientTexture2D.FILL_RADIAL
		picture.fill_from = Vector2(0.5, 0.5)
		picture.fill_to = Vector2(1.0, 0.5)
		_glow = picture
	var look := StandardMaterial3D.new()
	look.albedo_texture = _glow
	look.albedo_color = color
	look.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	look.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	look.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED
	look.billboard_keep_scale = true
	var quad := QuadMesh.new()
	quad.size = Vector2.ONE * size
	quad.material = look
	var out := MeshInstance3D.new()
	out.mesh = quad
	out.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	out.position = at
	(to if to else model).add_child(out)
	return out


## A round light lying on the snow; in the space of the bay.
func light_on_snow(size: float, color: Color) -> MeshInstance3D:
	var out := halo(Vector3.ZERO, size, color, self)
	var look := (out.mesh as QuadMesh).material as StandardMaterial3D
	look.billboard_mode = BaseMaterial3D.BILLBOARD_DISABLED
	out.top_level = true
	out.rotation.x = -PI / 2.0
	return out


static func tint(light: MeshInstance3D, color: Color) -> void:
	((light.mesh as QuadMesh).material as StandardMaterial3D).albedo_color = color


## A little star that shines up and is gone; at = in the space of the model.
func twinkle(at: Vector3, size := 0.16) -> void:
	if _star == null:
		_star = _make_star()
	var star := MeshInstance3D.new()
	star.mesh = _star
	star.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	star.position = at
	star.scale = Vector3.ONE * 0.01
	model.add_child(star)
	var shine := star.create_tween()
	shine.tween_property(star, "scale", Vector3.ONE * size, 0.22).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	shine.tween_property(star, "scale", Vector3.ONE * 0.01, 0.35)
	shine.tween_callback(star.queue_free)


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


## The land of the bay it belongs to (number of the bank).
func land() -> int:
	return enclosure.map.land_at(home)


## The angle for a penguin looking from there to here.
func toward(from: Vector3) -> float:
	return atan2(home.x - from.x, home.z - from.z)


## The penguin drops everything and comes along; stop() or its next plan sets it free again.
func take(who: Resident) -> void:
	who.stop()
	who.toy = id


func let_go(who: Resident) -> void:
	who.steps.append({"call": func() -> void: who.toy = ""})


## Comes to a place on the snow: with a leap when the player waits, on foot when it was its own idea.
func bring(who: Resident, to: Vector3, hurry: bool) -> void:
	if hurry:
		var far := who.position.distance_to(to)
		if far > 0.5:
			who.steps.append({"jump": to, "high": 0.7 + far * 0.14, "time": 0.5 + far * 0.035})
	else:
		enclosure._walk_to(who, to, "stand", 1.2)


## A point beside the decoration in the world.
func beside(off: Vector3) -> Vector3:
	return home + off.rotated(Vector3.UP, spot.z)


## Is this penguin still busy with this decoration?
func has(who: Resident) -> bool:
	return is_instance_valid(who) and who.toy == id and not who.held


## Comes to a place right beside the decoration. Where nobody can walk (a floe, the edge of the ice) it leaps there, and has to leave() later.
func come(who: Resident, off: Vector3, hurry: bool) -> void:
	var at := beside(off)
	var near := enclosure.map.free_near(at)
	if Vector2(near.x - at.x, near.z - at.z).length() < 0.45 or (spot.w <= 0.0 and enclosure.map.height_at(at) < -0.2):
		bring(who, near, hurry)
	else:
		at.y = home.y if spot.w > 0.0 else enclosure.map.height_at(at)
		mount(who, at)


## With a leap onto the decoration.
func mount(who: Resident, at: Vector3) -> void:
	var far := who.position.distance_to(at)
	who.steps.append({"call": func() -> void: who.away = true})
	who.steps.append({"jump": at, "high": 0.8 + far * 0.14, "time": 0.5 + far * 0.035})


## Back to the snow, and free again.
func leave(who: Resident) -> void:
	var jump := {"jump": who.position, "high": 0.7}
	who.steps.append({"call": func() -> void:
		jump.jump = decor._aside(who) if who.away or not enclosure.map.is_free(who.position) else who.position
		jump.high = 0.6 + who.position.distance_to(jump.jump) * 0.12 if who.position.distance_to(jump.jump) > 0.05 else 0.0})
	who.steps.append(jump)
	who.steps.append({"call": func() -> void:
		who.toy = ""
		who.away = false})


## A fish for throwing: bigger than real, and turned so that it is seen from the side.
func herring() -> Node3D:
	var fish := load_model("herring")
	fish.scale = Vector3.ONE * 1.5
	fish.rotation.y = PI / 2.0
	return fish


## Something flies in an arc from one point to another, then done is called and it is gone.
func fling(thing: Node3D, from: Vector3, to: Vector3, high: float, seconds: float, turns: float, done: Callable) -> void:
	thing.position = from
	if thing.get_parent() == null:
		decor.add_child(thing)
	var start := thing.rotation
	var fly := thing.create_tween()
	fly.tween_method(func(t: float) -> void:
		thing.position = from.lerp(to, t) + Vector3.UP * sin(t * PI) * high
		thing.rotation = start + Vector3(t * turns * TAU, 0, 0), 0.0, 1.0, seconds)
	fly.tween_callback(func() -> void:
		done.call()
		thing.queue_free())


## A snowball in a nice arc; hit is called where it lands.
func snowball(from: Vector3, to: Vector3, hit: Callable) -> void:
	var ball := MeshInstance3D.new()
	ball.mesh = Puff.ball(Color("#f4faff"), 0.12)
	ball.position = from
	decor.add_child(ball)
	Sounds.play(self, "jump", -14.0, 1.6)
	var high := 0.5 + from.distance_to(to) * 0.12
	var fly := ball.create_tween()
	fly.tween_method(func(t: float) -> void: ball.position = from.lerp(to, t) + Vector3.UP * sin(t * PI) * high, 0.0, 1.0, 0.25 + from.distance_to(to) * 0.06)
	fly.tween_callback(func() -> void:
		Puff.burst(decor, to, 16, 70.0, 2.4, Color.WHITE, 0.055)
		Sounds.play(decor, "egg_land", -16.0, 1.9)
		hit.call()
		ball.queue_free())


## Drops, flakes or steam that go on as long as emitting is set.
func shower(mesh: Mesh, amount: int, life: float, at: Vector3, way: Vector3, spread: float, speed: Vector2, fall: float, box := Vector3.ZERO) -> CPUParticles3D:
	var out := CPUParticles3D.new()
	out.mesh = mesh
	out.amount = amount
	out.lifetime = life
	out.emitting = false
	if box != Vector3.ZERO:
		out.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
		out.emission_box_extents = box
	out.direction = way
	out.spread = spread
	out.gravity = Vector3(0, fall, 0)
	out.initial_velocity_min = speed.x
	out.initial_velocity_max = speed.y
	out.scale_amount_min = 0.5
	out.scale_amount_max = 1.2
	out.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	out.position = at
	return out


## White puffs of steam over something warm.
func steam(at: Vector3, size: float, to: Node3D) -> CPUParticles3D:
	var mesh := Puff.ball(Color(1, 1, 1, 0.30), size)
	(mesh.material as StandardMaterial3D).transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	var out := shower(mesh, 7, 1.9, at, Vector3.UP, 14.0, Vector2(0.25, 0.45), 0.0, Vector3(size, 0.01, size) * 0.7)
	var fade := Curve.new()
	fade.add_point(Vector2(0, 0.15))
	fade.add_point(Vector2(0.4, 1.0))
	fade.add_point(Vector2(1, 0.0))
	out.scale_amount_curve = fade
	to.add_child(out)
	return out


## A note of music flies up.
func note(from: Vector3) -> void:
	var one := MeshInstance3D.new()
	one.mesh = enclosure.toys._note
	var look := StandardMaterial3D.new()
	look.albedo_color = Toys.NOTES.pick_random()
	look.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	one.material_override = look
	one.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	decor.add_child(one)
	var way := Vector3(randf_range(-1.2, 1.2), randf_range(1.1, 1.8), randf_range(0.0, 0.7))
	var rise := one.create_tween()
	rise.tween_method(func(t: float) -> void:
		one.position = from + way * t + Vector3(sin(t * 9.0) * 0.18, 0, 0)
		one.rotation.z = sin(t * 11.0) * 0.4
		one.scale = Vector3.ONE * 1.5 * minf(1.0, minf(t * 6.0, (1.0 - t) * 4.0) + 0.02), 0.0, 1.0, 1.8)
	rise.tween_callback(one.queue_free)


## All those near by dance for a while.
func dance(count: int, times: int, reach := 9.0) -> void:
	for who in decor.friends(home, count, reach):
		take(who)
		who.steps.append({"wait": randf_range(0.0, 0.35), "eyes": "happy"})
		who.steps.append({"face": randf_range(-0.5, 0.5)})
		for i in times:
			who.steps.append({"trick": "dance" if i % 2 == 0 else ["spin", "flap", "hop"].pick_random()})
		let_go(who)


## No music while the player looks after somebody or opens an egg.
func hush() -> bool:
	return enclosure.care.who != null or enclosure.egg.active


## Those near by turn to it and show that they like it.
func cheer(count := 3, tricks: Array[String] = ["hop", "flap"], reach := 6.5) -> void:
	for who in decor.friends(home, count, reach):
		take(who)
		who.steps.append({"wait": randf_range(0.0, 0.3), "eyes": "happy"})
		who.steps.append({"face": toward(who.position)})
		who.steps.append({"trick": tricks.pick_random()})
		let_go(who)
		who.steps.append({"trick": tricks.pick_random()})
