class_name SiteView
extends Node3D
## Everything round the ground: sky, fence, the snowy town, penguins who watch, the marks of the pool and of treasures, the water, new houses, the museum of bones.

const LOOK := 0.32
const WATCH: Array[Vector2] = [Vector2(-9.6, -27.6), Vector2(-8.0, -27.9), Vector2(8.2, -27.7), Vector2(10.0, -27.5), Vector2(-33.6, 1.5), Vector2(-33.8, 3.4)]
const MUSEUM := Vector3(-11.5, 0, 28.8)

static var _tall: Dictionary = {}

var game: SiteGame
var sun: DirectionalLight3D
var env: Environment
var sky: ProceduralSkyMaterial
var people: Array[Penguin] = []
var news: Dictionary[int, Node3D] = {}
var _pool_marks: Node3D
var _water: Node3D
var _swimmers: Array[Penguin] = []
var _glints: Array[Node3D] = []
var _bones: Node3D
var _silo: Node3D
var _arrow: Node3D
var _arrow_time := 0.0
var _arrow_goal := Vector2.ZERO
var _time := 0.0
var _calm := 0.0
var _smoke: Array[CPUParticles3D] = []


## Penguins of all kinds have to fit into the same seats.
static func size_of(species: String) -> float:
	if _tall.is_empty():
		_tall = JSON.parse_string(FileAccess.get_file_as_string("res://assets/models/penguins.json"))
	var shape: Dictionary = _tall.get(species, _tall["kaniek"])
	return clampf(1.5 / (float(shape.head_z) + float(shape.head)), 0.6, 1.45)


func build(game_: SiteGame) -> void:
	game = game_
	_around()
	_people()
	_marks()
	for i in game.lots.size():
		if game.lots[i].state == "built" and game.lots[i].house and game.lots[i].house.whole:
			show_new(i)
	_light()


func _light() -> void:
	sun = DirectionalLight3D.new()
	sun.rotation = Vector3(-0.95, 0.55, 0)
	sun.light_color = Color("#fff3dc")
	sun.light_energy = 0.95
	sun.shadow_enabled = Game.shadows()
	sun.shadow_opacity = 0.62
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL
	sun.directional_shadow_max_distance = 46.0
	add_child(sun)
	sky = ProceduralSkyMaterial.new()
	sky.use_debanding = false
	sky.sun_angle_max = 0.0
	sky.sky_top_color = Color("#63b7ee")
	sky.sky_horizon_color = Color("#d9effb")
	sky.ground_bottom_color = Color("#d9effb")
	sky.ground_horizon_color = Color("#d9effb")
	env = Environment.new()
	env.background_mode = Environment.BG_SKY
	env.sky = Sky.new()
	env.sky.sky_material = sky
	env.sky.process_mode = Sky.PROCESS_MODE_INCREMENTAL
	env.sky.radiance_size = Sky.RADIANCE_SIZE_32
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color("#cfe2ff")
	env.ambient_light_energy = 0.52
	env.fog_enabled = true
	env.fog_mode = Environment.FOG_MODE_DEPTH
	env.fog_light_color = Color("#d9effb")
	env.fog_density = 1.0
	env.fog_depth_begin = 60.0
	env.fog_depth_end = 170.0
	env.fog_sky_affect = 0.0
	var world := WorldEnvironment.new()
	world.environment = env
	add_child(world)


func _put(id: String, at: Vector3, turn := 0.0, size := 1.0) -> Node3D:
	var one := SiteModel.make(id)
	one.position = at
	one.rotation.y = turn
	one.scale = Vector3.ONE * size
	add_child(one)
	return one


## Many of the same: one drawing for all.
func _plant(id: String, spots: Array[Transform3D], shadow := true) -> void:
	for mesh: Mesh in SiteModel.meshes(id).values():
		var all := SiteModel.many(mesh, spots.size())
		all.multimesh.visible_instance_count = spots.size()
		for i in spots.size():
			all.multimesh.set_instance_transform(i, spots[i])
		if not shadow:
			all.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(all)


static func _spot(x: float, z: float, turn := 0.0, size := 1.0) -> Transform3D:
	return Transform3D(Basis(Vector3.UP, turn).scaled(Vector3.ONE * size), Vector3(x, 0, z))


func _around() -> void:
	var luck := RandomNumberGenerator.new()
	luck.seed = 5
	var fence := SiteModel.make("fence")
	var long := SiteModel.box_of(fence).size.x
	fence.free()
	var half := SiteGround.HALF
	var rows: Array[Transform3D] = []
	for k in 4:
		var side := half.x * 2.0 if k % 2 == 0 else half.y * 2.0
		var count := roundi(side / long)
		var wide := side / count / long
		for i in count:
			var along := (i + 0.5) * side / count - side / 2.0
			var at: Vector2 = [Vector2(along, -half.y), Vector2(half.x, along), Vector2(along, half.y), Vector2(-half.x, along)][k]
			if k == 2 and absf(at.x - MUSEUM.x) < 3.6:
				continue  # the museum
			rows.append(Transform3D(Basis(Vector3.UP, -k * PI / 2.0) * Basis.from_scale(Vector3(wide, 1, 1)), Vector3(at.x, 0, at.y)))
	_plant("fence", rows)
	var pines: Array[Transform3D] = []
	for i in 90:
		var a := luck.randf() * TAU
		var at := Vector2(sin(a), cos(a)) * luck.randf_range(42.0, 88.0)
		if absf(at.x) < half.x + 3.5 and absf(at.y) < half.y + 4.0 or at.y > 44.0 or at.y < -26 and at.y > -44.0:
			continue
		pines.append(_spot(at.x, at.y, luck.randf() * TAU, luck.randf_range(0.8, 1.5)))
	_plant("pine", pines, false)
	var kinds := 3
	for k in kinds:
		var spots: Array[Transform3D] = []
		for i in range(k, 13, kinds):
			spots.append(_spot(-46.0 + i * 7.7 + luck.randf_range(-0.8, 0.8), -35.0 - (i % 2) * 6.5, luck.randf_range(-0.25, 0.25), 1.15))
		for i in range(k, 6, kinds):
			for side: float in [-1.0, 1.0]:
				spots.append(_spot(side * (41.0 + (i % 2) * 6.0), -20.0 + i * 8.4, -side * PI / 2.0 + luck.randf_range(-0.2, 0.2), 1.15))
		_plant("house_%d" % k, spots, false)
	# the other side, drawn only when the camera has been turned
	for k in kinds:
		var spots: Array[Transform3D] = []
		for i in range(k, 12, kinds):
			spots.append(_spot(-42.0 + i * 7.7 + luck.randf_range(-0.8, 0.8), 51.0 + (i % 2) * 6.5, PI + luck.randf_range(-0.25, 0.25), 1.15))
		_plant("house_%d" % k, spots, false)
	var more: Array[Transform3D] = []
	for i in 34:
		more.append(_spot(luck.randf_range(-70.0, 70.0), luck.randf_range(63.0, 90.0), luck.randf() * TAU, luck.randf_range(0.8, 1.5)))
	_plant("pine", more, false)
	var far := _put("mountains", Vector3.ZERO)
	var south := _put("mountains", Vector3.ZERO, PI)
	for part: MeshInstance3D in south.find_children("*", "MeshInstance3D"):
		part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	for part: MeshInstance3D in far.find_children("*", "MeshInstance3D"):
		part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	if game.town:  # its streets reach to the fence
		return
	_silo = _put("silo", Vector3(SiteGame.SILO.x, 0, SiteGame.SILO.y), 0.0)
	_put("logs", Vector3(-28.5, 0, -19.5), 0.4)
	_put("towercrane", Vector3(-29.5, 0, -31.5), 0.7)
	for at: Vector3 in [Vector3(-12.5, 0, -22.5), Vector3(12.8, 0, -22.3), Vector3(25.6, 0, 22.6)]:
		_put("barrier", at, luck.randf_range(-0.4, 0.4))


# --- penguins who watch ---

func _people() -> void:
	var some := Save.penguins.duplicate()
	some.shuffle()
	for i in mini(WATCH.size(), maxi(2, some.size())):
		var who := _penguin(some[i % some.size()])
		add_child(who)
		who.position = Vector3(WATCH[i].x, 0.35, WATCH[i].y)
		who.rotation.y = 0.0 if i < 4 else PI / 2.0
		who.scale = Vector3.ONE * size_of(who.species) * 1.25
		people.append(who)


func _penguin(species: String) -> Penguin:
	var who := Penguin.new()
	who.species = species
	who.playful = false
	who.light = true
	who.pitch = Catalog.PITCH.get(species, 1.0)
	return who


func cheer(big := false) -> void:
	if _calm > 0.0 and not big:
		return
	_calm = 1.6
	for who in people + _swimmers:
		if big or randf() < 0.6:
			who.trick("dance" if big and randf() < 0.5 else ["hop", "flap", "spin"].pick_random())
	Sounds.play(self, "cheer", -13.0 if big else -18.0, randf_range(1.0, 1.15))


# --- marks ---

func _marks() -> void:
	_pool_marks = Node3D.new()
	add_child(_pool_marks)
	for i in 10 if not game.town else 0:
		var a := i * TAU / 10.0
		var cone := SiteModel.make("cone")
		cone.position = Vector3(SiteGame.POOL.x + sin(a) * 5.6, 0, SiteGame.POOL.y + cos(a) * 5.6)
		_pool_marks.add_child(cone)
	var sign_ := Sprite3D.new()
	sign_.texture = load("res://assets/ui/site_pool.png")
	sign_.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	sign_.pixel_size = 0.013
	sign_.position = Vector3(SiteGame.POOL.x, 3.4, SiteGame.POOL.y - 5.4)
	_pool_marks.add_child(sign_)
	_pool_marks.visible = not game.pool and not game.town
	if game.pool:
		_fill(false)
	for one in game.finds:  # a soft twinkle over what is hidden
		var glint := Sprite3D.new()
		glint.texture = load("res://assets/ui/site_glint.png")
		glint.billboard = BaseMaterial3D.BILLBOARD_ENABLED
		glint.pixel_size = 0.012
		glint.position = Vector3(one.at.x, 0.8, one.at.y)
		glint.visible = not one.done
		add_child(glint)
		_glints.append(glint)
	var cone := CylinderMesh.new()
	cone.top_radius = 0.75
	cone.bottom_radius = 0.0
	cone.height = 1.3
	cone.radial_segments = 4
	var look := StandardMaterial3D.new()
	look.albedo_color = Color("#ffc21f")
	look.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	cone.material = look
	var mesh := MeshInstance3D.new()
	mesh.mesh = cone
	_arrow = Node3D.new()
	_arrow.add_child(mesh)
	_arrow.hide()
	add_child(_arrow)
	_museum()


## An arrow hops over the place for a while.
func point_at(at: Vector2) -> void:
	_arrow_goal = at
	_arrow_time = 5.0


func arrow_place() -> Vector3:
	return Vector3(_arrow_goal.x, 0, _arrow_goal.y) if _arrow_time > 0.0 else Vector3.INF


func pool_ready() -> void:
	_pool_marks.hide()
	_fill(true)


func _fill(show: bool) -> void:
	_water = Node3D.new()
	_water.position = Vector3(SiteGame.POOL.x, 0, SiteGame.POOL.y)
	add_child(_water)
	var disk := CylinderMesh.new()
	disk.top_radius = SiteGame.POOL_WIDE + 0.55
	disk.bottom_radius = SiteGame.POOL_WIDE + 0.5
	disk.height = 0.1
	disk.radial_segments = 40
	disk.rings = 1
	var look := ShaderMaterial.new()
	look.shader = load("res://assets/shaders/water.gdshader")
	look.set_shader_parameter("deep", Color("#2fb4e6"))
	look.set_shader_parameter("shallow", Color("#6fdcf2"))
	disk.material = look
	var water := MeshInstance3D.new()
	water.mesh = disk
	water.position.y = -0.25
	water.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_water.add_child(water)
	var ring := TorusMesh.new()
	ring.inner_radius = SiteGame.POOL_WIDE + 0.15
	ring.outer_radius = SiteGame.POOL_WIDE + 0.95
	ring.rings = 40
	ring.ring_segments = 10
	var stone := StandardMaterial3D.new()
	stone.albedo_color = Color("#f4f0e6")
	ring.material = stone
	var rim := MeshInstance3D.new()
	rim.mesh = ring
	rim.position.y = 0.05
	_water.add_child(rim)
	if show:
		water.position.y = -2.2
		water.create_tween().tween_property(water, "position:y", -0.25, 1.6).set_trans(Tween.TRANS_SINE)
		rim.scale = Vector3.ONE * 0.05
		var tween := rim.create_tween()
		tween.tween_interval(0.9)
		tween.tween_property(rim, "scale", Vector3.ONE, 0.6).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	var some := Save.penguins.duplicate()
	some.shuffle()
	for i in mini(3, some.size()):
		var who := _penguin(some[i])
		_water.add_child(who)
		who.scale = Vector3.ONE * size_of(who.species) * 1.15
		_swimmers.append(who)
		var a := i * TAU / 3.0 + 0.5
		var goal := Vector3(sin(a) * 2.2, -0.95, cos(a) * 2.2)
		who.rotation.y = a + 1.2
		who.position = goal
		if show:
			var from := Vector3(sin(a) * 6.4, 0.0, cos(a) * 6.4)
			who.position = from
			who.hide()
			var tween := who.create_tween()
			tween.tween_interval(1.7 + i * 0.5)
			tween.tween_callback(who.show)
			tween.tween_method(func(t: float) -> void: who.position = from.lerp(goal, t) + Vector3(0, sin(t * PI) * 2.6, 0), 0.0, 1.0, 0.7)
			tween.tween_callback(func() -> void:
				Sounds.play(self, "splash", -8.0, randf_range(1.0, 1.25))
				Puff.burst(_water, goal + Vector3(0, 0.8, 0), 22, 50.0, 5.0, Color("#c9f3ff"), 0.10))


# --- the museum of bones ---

func _museum() -> void:
	if is_instance_valid(_bones):
		_bones.queue_free()
	_bones = Node3D.new()
	_bones.position = MUSEUM
	_bones.rotation.y = PI
	add_child(_bones)
	var foot := CylinderMesh.new()
	foot.top_radius = 2.7
	foot.bottom_radius = 2.9
	foot.height = 0.5
	foot.radial_segments = 28
	foot.rings = 1
	var stone := StandardMaterial3D.new()
	stone.albedo_color = Color("#8fb7d6")
	foot.material = stone
	var stand := MeshInstance3D.new()
	stand.mesh = foot
	stand.position.y = 0.25
	_bones.add_child(stand)
	var have := int(Save.site.bones) % SiteGame.BONES.size()
	if have == 0 and int(Save.site.bones) > 0:
		var whole := SiteModel.make("skeleton")
		whole.position.y = 0.5
		_bones.add_child(whole)
		return
	for i in have:
		var bone := SiteModel.make(SiteGame.BONES[i])
		bone.position = Vector3(-1.5 + i * 1.5, 0.7, 0)
		bone.scale = Vector3.ONE * 0.8
		_bones.add_child(bone)


func new_bone() -> void:
	_museum()
	_bones.scale = Vector3.ONE * 0.6
	_bones.create_tween().tween_property(_bones, "scale", Vector3.ONE, 0.6).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)


# --- new houses ---

func show_new(i: int) -> Node3D:
	var lot := game.lots[i]
	var one := SiteModel.make(lot.id)
	one.position = Vector3(lot.at.x, 0, lot.at.y)
	add_child(one)
	news[i] = one
	return one


## Somebody has knocked at a new house: from now on SiteBlocksView draws it.
func open_house(i: int) -> void:
	if not news.has(i):
		return
	var one := news[i]
	news.erase(i)
	if one.find_child("Water", true, false):
		Sounds.play(self, "splash", -5.0, 0.9)
		Puff.burst(self, one.position + Vector3(0, 1.4, 0), 40, 45.0, 9.0, Color("#bfeeff"), 0.16, 1.2)
	one.queue_free()


## A machine has bumped into something that stays.
func boing(at: Vector2) -> void:
	for i in news:
		if game.lots[i].at.distance_to(at) < 7.0:
			var one := news[i]
			var tween := one.create_tween()
			tween.tween_property(one, "scale", Vector3(1.06, 0.92, 1.06), 0.08)
			tween.tween_property(one, "scale", Vector3.ONE, 0.5).set_trans(Tween.TRANS_ELASTIC).set_ease(Tween.EASE_OUT)


func frame(delta: float) -> void:
	_time += delta
	_calm -= delta
	for i in _glints.size():
		var one := _glints[i]
		if game.finds[i].done:
			one.hide()
			continue
		var beat := fmod(_time * 0.55 + i * 0.27, 1.0)
		one.visible = beat < 0.5
		var big := sin(beat / 0.5 * PI)
		one.scale = Vector3.ONE * maxf(big, 0.01)
		var spot := game.finds[i].at  # it moves when a house comes here
		one.position = Vector3(spot.x, maxf(game.ground.height(spot), -2.0) + 0.7 + beat, spot.y)
	for i in _swimmers.size():
		var who := _swimmers[i]
		if who.position.y < -0.5:
			who.position.y = -0.95 + 0.08 * sin(_time * 2.2 + i * 2.0)
			who.rotation.y += delta * 0.3
	for i in news:
		for part: Node in news[i].get_children():
			_sway(part)
	_arrow_time -= delta
	_arrow.visible = _arrow_time > 0.0
	if _arrow.visible:
		_arrow.position = Vector3(_arrow_goal.x, maxf(0.0, game.ground.height(_arrow_goal)) + 2.6 + absf(sin(_time * 4.0)) * 1.2, _arrow_goal.y)
		_arrow.rotation.y = _time * 2.0


func _sway(part: Node) -> void:
	var name_ := str(part.name)
	if name_.begins_with("SwaySwing"):
		(part as Node3D).rotation.x = 0.45 * sin(_time * 2.4)
	elif name_ == "SpinSails":
		(part as Node3D).rotation.z = _time * 0.9
	elif name_ == "SpinWheel":
		(part as Node3D).rotation.z = -_time * 0.35
	elif name_.begins_with("Hang"):  # the cabins stay upright
		(part as Node3D).rotation.z = _time * 0.35 + 0.08 * sin(_time * 1.9 + name_.right(1).to_int())
	for more in part.get_children():
		if more is Node3D:
			_sway(more)
