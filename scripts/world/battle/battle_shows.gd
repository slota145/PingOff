class_name BattleShows
extends Node3D
## What only one penguin has in its star show: the big phone of the gamer, the foam of the waltz with the mop, a cannon, a wall of ice.

## species: [model, seconds, size, behind the penguin (metres)].
const PROPS: Dictionary[String, Array] = {
	"olek": ["phonescreen", 2.4, 1.75, 1.5],
	"pirate": ["cannon", 1.6, 1.0, -0.7],
	"king": ["iglooshield", 2.6, 0.9, 1.0],
	"robot": ["iglooshield", 0.0, 1.0, 1.0],
	"gold": ["iglooshield", 1.6, 0.9, 1.0],
	"angel": ["bigwings", 2.6, 0.95, 0.45],
	"devil": ["kettle", 2.8, 1.0, -1.05],
	"viking": ["longship", 0.0, 1.1, 0.0],
}

## The game on the big phone is won.
signal phone_won

var _props: Dictionary[String, Node3D] = {}
var _age: Dictionary[String, float] = {}
var _screens: Dictionary[String, ShaderMaterial] = {}
var _waltz: Dictionary[int, CPUParticles3D] = {}
var _stars: Dictionary[int, CPUParticles3D] = {}

var _swirls: Dictionary[int, MeshInstance3D] = {}
# the forest: snow before the antlers, a tree of light, a rainbow
var _heaps: Dictionary[int, MeshInstance3D] = {}
var _sprays: Dictionary[int, CPUParticles3D] = {}
var _trees: Dictionary[int, Node3D] = {}
var _tree_left: Dictionary[int, float] = {}
var _arches: Dictionary[int, MeshInstance3D] = {}
var _arch_age: Dictionary[int, float] = {}
## Light from above on every friend of the angel: seconds left for each team.
var _lights: Array[MeshInstance3D] = []
var _light := PackedFloat32Array([0.0, 0.0])
## The cloud a vampire turns into, the boats of the vikings, the stars round dizzy heads.
const CLOUD := 10
var _bats: Dictionary[int, MultiMesh] = {}
var _bats_age: Dictionary[int, float] = {}
var _boats: Dictionary[int, Node3D] = {}
var _spray: Dictionary[int, CPUParticles3D] = {}
var _dizzy: MultiMesh
var _time := 0.0


func ready_for(fighters: Array[BattleFighter]) -> void:
	for who in fighters:
		if PROPS.has(who.species) and PROPS[who.species][1] > 0.0 and not BattleStyles.own(who.species, "STAR"):  # a kit brings its own
			var prop := BattleModel.make(PROPS[who.species][0])
			prop.hide()
			add_child(prop)
			_props[who.species] = prop
			_age[who.species] = 99.0
			var screen := prop.find_child("Screen") as MeshInstance3D
			if screen:
				var game := ShaderMaterial.new()
				game.shader = load("res://assets/shaders/battle_phone.gdshader")
				screen.material_override = game
				_screens[who.species] = game
		_forest_ready(who)
		if who.species == "angel" and _lights.is_empty():
			for other in fighters:
				var beam := MeshInstance3D.new()
				beam.mesh = _beam_mesh()
				beam.material_override = BattleMeshes.film(Color("#fff2b0"))
				beam.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				beam.hide()
				add_child(beam)
				_lights.append(beam)
		if who.species == "vampire":
			_bats[who.index] = _many("bat", CLOUD)
			_bats_age[who.index] = 9.0
		if who.species == "viking":
			var boat := BattleModel.make(PROPS.viking[0])
			boat.hide()
			add_child(boat)
			_boats[who.index] = boat
			_spray[who.index] = _foam(BattleMeshes.of("snow"), 40, 1.0, 0.6)
			_spray[who.index].gravity = Vector3(0, -6, 0)
			_spray[who.index].initial_velocity_max = 3.4
		if who.species == "ola":
			_waltz[who.index] = _foam(BattleMeshes.of("bubble"), 40, 0.95, 1.6)
			_stars[who.index] = _foam(BattleMeshes.of("star"), 20, 1.0, 1.1)
			var swirl := MeshInstance3D.new()
			swirl.mesh = _swirl_mesh()
			swirl.material_override = BattleMeshes.film(Color.WHITE)
			swirl.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			swirl.hide()
			add_child(swirl)
			_swirls[who.index] = swirl
	_dizzy = _many("star", 18)


func _many(look: String, most: int) -> MultiMesh:
	var many := MultiMesh.new()
	many.transform_format = MultiMesh.TRANSFORM_3D
	many.mesh = BattleMeshes.of(look)
	many.instance_count = most
	many.visible_instance_count = 0
	var node := MultiMeshInstance3D.new()
	node.multimesh = many
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.custom_aabb = AABB(Vector3(-20, -1, -16), Vector3(40, 12, 32))
	add_child(node)
	return many


func _foam(mesh: Mesh, amount: int, size: float, time: float) -> CPUParticles3D:
	var drops := CPUParticles3D.new()
	drops.mesh = mesh
	drops.amount = amount
	drops.lifetime = time
	drops.emitting = false
	drops.emission_shape = CPUParticles3D.EMISSION_SHAPE_SPHERE
	drops.emission_sphere_radius = 0.8
	drops.direction = Vector3.UP
	drops.spread = 60.0
	drops.initial_velocity_min = 0.5
	drops.initial_velocity_max = 1.8
	drops.gravity = Vector3(0, 0.5, 0)
	drops.scale_amount_min = size * 0.35
	drops.scale_amount_max = size
	var curve := Curve.new()
	curve.add_point(Vector2(0, 0.2))
	curve.add_point(Vector2(0.2, 1.0))
	curve.add_point(Vector2(0.8, 0.9))
	curve.add_point(Vector2(1, 0.0))
	drops.scale_amount_curve = curve
	drops.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(drops)
	return drops


## Three coloured tails of foam round the dancer, one metre wide.
static func _swirl_mesh() -> ArrayMesh:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	var colors: Array[Color] = [Color("#ff9ad0"), Color("#ffffff"), Color("#a98bff")]
	for arm in 3:
		for i in 14:
			for one: Array in [[i, 0], [i + 1, 0], [i + 1, 1], [i, 0], [i + 1, 1], [i, 1]]:
				var t := float(one[0]) / 14.0
				var way := arm * TAU / 3.0 + t * 1.9
				tool.set_color(Color(colors[arm], (1.0 - t) * 0.9))
				tool.set_normal(Vector3.UP)
				tool.add_vertex(Vector3(cos(way), 0.12, sin(way)) * (1.0 - (0.0 if one[1] else 0.26) * (1.0 - t * 0.8)))
	return tool.commit()


## A column of light, wider at the bottom, that fades towards the sky.
static func _beam_mesh() -> ArrayMesh:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in 16:
		for one: Array in [[i, 0], [i + 1, 0], [i + 1, 1], [i, 0], [i + 1, 1], [i, 1]]:
			var way := float(one[0]) * TAU / 16.0
			tool.set_color(Color(1, 1, 1, 0.0 if one[1] else 0.26))
			tool.set_normal(Vector3.UP)
			tool.add_vertex(Vector3(cos(way), 0, sin(way)) * (0.55 if one[1] else 0.85) + Vector3(0, 4.6 if one[1] else 0.05, 0))
	return tool.commit()


## A ball of fluttering bats: it bursts out of the penguin, flies high and pours down again.
func _flutter(who: BattleFighter, delta: float) -> void:
	var age := _bats_age[who.index]
	if who.flying() and age > 4.0:
		age = 0.0
	elif not who.flying() and age < 4.0:
		age = 4.0  # flies apart
	age += delta
	_bats_age[who.index] = age
	var many := _bats[who.index]
	many.visible_instance_count = CLOUD if age < 4.45 else 0
	if age >= 4.45:
		return
	var apart := maxf(0.0, age - 4.0) / 0.45
	var up := smoothstep(0.0, 0.35, age) * smoothstep(0.0, 0.22, who.dash) if apart == 0.0 else 0.0
	var way := Vector3(who.velocity.x, 0, who.velocity.y)
	for i in CLOUD:
		var turn := i * 2.4 + _time * (5.0 + i % 3)
		var tall := (i + 0.5) / CLOUD * 2.0 - 1.0
		var wide := sqrt(1.0 - 0.6 * tall * tall) * (1.55 + 0.18 * sin(_time * 6.0 + i)) * (0.3 + 0.7 * smoothstep(0.0, 0.25, age)) + apart * 2.4
		var at := Vector3(who.at.x + cos(turn) * wide, 0.8 + up * 1.5 + tall * 0.75 + apart * 1.3 + 0.1 * sin(_time * 9.0 + i * 1.7), who.at.y + sin(turn) * wide * 0.8)
		many.set_instance_transform(i, Transform3D(BattleFlying.flap(_time + i * 0.19, way).scaled(Vector3.ONE * (1.0 + 0.25 * sin(i * 5.0)) * 1.35 * (1.0 - apart)), at))


func _sail(who: BattleFighter, delta: float) -> void:
	var boat := _boats[who.index]
	var on := who.playing() and who.dash > 0.0 and who.dash_block.has("boat")
	_spray[who.index].emitting = on
	if on and not boat.visible:
		boat.scale = Vector3.ONE * 0.1
		boat.rotation.y = atan2(who.dash_way.x, who.dash_way.y)
	boat.scale = boat.scale.move_toward(Vector3.ONE * (float(PROPS.viking[2]) if on else 0.05), delta * 9.0)
	boat.visible = on or boat.scale.x > 0.1
	if not boat.visible:
		return
	boat.position = Vector3(who.at.x, 0.05 * sin(_time * 9.0), who.at.y)
	boat.rotation = Vector3(0.07 * sin(_time * 8.0), lerp_angle(boat.rotation.y, atan2(who.dash_way.x, who.dash_way.y), 1.0 - exp(-14.0 * delta)), 0.08 * sin(_time * 5.0))
	_spray[who.index].position = Vector3(who.at.x + who.dash_way.x * 0.9, 0.15, who.at.y + who.dash_way.y * 0.9)
	for side: String in ["OarL", "OarR"]:
		var oar := boat.find_child(side) as Node3D
		if oar:
			oar.rotation = Vector3(0, 0.5 * sin(_time * 14.0) * (1.0 if side == "OarL" else -1.0), 0)


func begin(who: BattleFighter) -> void:
	if who.species == "angel":
		_light[who.team] = 2.4
	if not _props.has(who.species):
		return
	var prop := _props[who.species]
	var back: float = PROPS[who.species][3]
	var out := who.show_way
	if who.species == "olek":  # always behind him and turned to the player's eyes
		prop.position = Vector3(who.at.x, 1.3, who.at.y - back)
		prop.rotation = Vector3(-0.45, 0, 0)
	elif who.species == "angel":  # his wings grow as wide as a house
		prop.position = Vector3(who.at.x, 0.95, who.at.y - back)
		prop.rotation = Vector3(-0.25, 0, 0)
	else:
		prop.position = Vector3(who.at.x - out.x * back, 0, who.at.y - out.y * back)
		prop.rotation = Vector3(0, atan2(out.x, out.y), 0)
	if who.species == "devil":
		prop.rotation.y = 0.35  # its heart and its bather look at the player
	_age[who.species] = 0.0
	prop.show()


func move(delta: float, fighters: Array[BattleFighter]) -> void:
	for species in _props:
		var age := _age[species] + delta
		if species == "olek" and age >= 1.7 and _age[species] < 1.7:
			phone_won.emit()
		_age[species] = age
		var long: float = PROPS[species][1]
		var prop := _props[species]
		prop.visible = age < long
		if prop.visible:
			var grown := minf(1.0, age * 5.0)
			grown = (1.0 + 0.25 * sin(grown * PI)) * grown * minf(1.0, (long - age) * 6.0)
			prop.scale = Vector3.ONE * maxf(0.01, grown * float(PROPS[species][2]))
			if species == "angel":
				prop.scale.x *= 1.0 + 0.14 * sin(age * 9.0)
			elif species == "devil":  # boils over
				prop.rotation.z = 0.05 * sin(age * 31.0)
				prop.position.y = 0.06 * absf(sin(age * 17.0))
			if _screens.has(species):
				_screens[species].set_shader_parameter("age", age)
	_forest_move(delta, fighters)
	for team in 2:
		_light[team] = maxf(0.0, _light[team] - delta)
	for i in _lights.size():
		var who := fighters[i]
		_lights[i].visible = _light[who.team] > 0.0 and who.playing()
		if _lights[i].visible:
			var wide := minf(1.0, minf((2.4 - _light[who.team]) * 5.0, _light[who.team] * 3.0))
			_lights[i].position = Vector3(who.at.x, 0, who.at.y)
			_lights[i].scale = Vector3(maxf(0.01, wide), 1, maxf(0.01, wide))
			_lights[i].rotation.y += delta
	_time += delta
	var stars := 0
	for who in fighters:
		if who.dizzy > 0.0 and who.playing():
			for i in 3:
				var turn := _time * 6.0 + i * TAU / 3.0
				_dizzy.set_instance_transform(stars, Transform3D(Basis(Vector3.RIGHT, -0.6).scaled(Vector3.ONE * 0.5 * minf(1.0, who.dizzy * 4.0)), Vector3(who.at.x + cos(turn) * 0.5, 1.75, who.at.y + sin(turn) * 0.35)))
				stars += 1
		if _bats.has(who.index):
			_flutter(who, delta)
		if _boats.has(who.index):
			_sail(who, delta)
		if _waltz.has(who.index):
			var on := who.dash > 0.0 and who.playing()
			_waltz[who.index].emitting = on
			_stars[who.index].emitting = on
			var at := Vector3(who.at.x, 0.6, who.at.y)
			_waltz[who.index].position = at
			_stars[who.index].position = at
			var swirl := _swirls[who.index]
			swirl.visible = on
			if on:
				swirl.position = Vector3(at.x, 0.15, at.z)
				swirl.rotation.y -= delta * 11.0
				swirl.scale = Vector3.ONE * 1.75 * minf(1.0, who.dash * 4.0)
	_dizzy.visible_instance_count = stars


# --- the forest ---

## The height of the rainbow, t = 0..1 of the way.
static func arch(t: float) -> float:
	return sin(clampf(t, 0.0, 1.0) * PI) * 2.3


func _forest_ready(who: BattleFighter) -> void:
	if who.style == "antlers":
		var heap := MeshInstance3D.new()
		heap.mesh = BattleMeshes.put_together([[BattleMeshes._ball(0.34), Vector3(0, 0.10, 0), Vector3(1.5, 0.9, 0.8), Color("#ffffff")], [BattleMeshes._ball(0.26), Vector3(-0.38, 0.06, -0.08), Vector3.ONE, Color("#eaf4ff")],
			[BattleMeshes._ball(0.26), Vector3(0.38, 0.06, -0.08), Vector3.ONE, Color("#eaf4ff")], [BattleMeshes._ball(0.2), Vector3(0.05, 0.36, 0.02), Vector3.ONE, Color("#ffffff")]] as Array[Array])
		heap.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		heap.hide()
		add_child(heap)
		_heaps[who.index] = heap
		var white := Puff.ball(Color("#f4faff"), 0.09)
		var spray := _foam(white, 26, 1.3, 0.5)
		spray.emission_sphere_radius = 0.45
		spray.initial_velocity_min = 1.5
		spray.initial_velocity_max = 3.5
		spray.gravity = Vector3(0, -7, 0)
		_sprays[who.index] = spray
	if who.species == "krzychu":
		var tree := MeshInstance3D.new()
		tree.mesh = _tree_mesh()
		tree.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		tree.hide()
		add_child(tree)
		var leaves := _foam(BattleMeshes.put_together([[BattleMeshes._ball(0.09), Vector3.ZERO, Vector3(1.0, 0.35, 1.7), Color("#c9f4ff")]] as Array[Array], true), 26, 1.0, 1.8)
		leaves.reparent(tree)
		leaves.position.y = 2.0
		leaves.emission_sphere_radius = 1.3
		leaves.gravity = Vector3(0, -1.2, 0)
		leaves.initial_velocity_max = 0.9
		_trees[who.index] = tree
		_tree_left[who.index] = 0.0
	if who.species == "unicorn":
		var bow := MeshInstance3D.new()
		bow.mesh = _arch_mesh()
		var look := ShaderMaterial.new()
		look.shader = load("res://assets/shaders/battle_rainbow.gdshader")
		bow.material_override = look
		bow.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		bow.custom_aabb = AABB(Vector3(-1, 0, 0), Vector3(2, 3, 1))
		bow.hide()
		add_child(bow)
		_arches[who.index] = bow
		_arch_age[who.index] = 9.0


## A trunk of ice with a crown of light, about 2.6 m high.
static func _tree_mesh() -> ArrayMesh:
	var parts: Array[Array] = [[BattleMeshes._round(0.13, 1.3), Vector3(0, 0.65, 0), Vector3.ONE, Color("#bfeaf2")], [BattleMeshes._ball(0.26), Vector3(0, 0.06, 0), Vector3(1.3, 0.6, 1.3), Color("#d9f4fa")]]
	for one: Array in [[0.0, 2.05, 0.0, 0.62, "#6cc9f0"], [-0.50, 1.60, 0.10, 0.46, "#4eaee2"], [0.52, 1.66, 0.05, 0.48, "#5dbdec"], [0.05, 1.55, 0.42, 0.44, "#8bdcf8"], [0.0, 1.62, -0.42, 0.46, "#45a2da"], [0.12, 2.48, 0.05, 0.36, "#b4eeff"]]:
		parts.append([BattleMeshes._ball(one[3]), Vector3(one[0], one[1], one[2]), Vector3(1, 0.86, 1), Color(one[4] as String)])
	for i in 16:  # lights in the crown
		var way := Vector2.from_angle(i * 2.4)
		var high := 1.35 + 0.085 * i
		var wide := 0.98 - absf(high - 1.75) * 0.75
		parts.append([BattleMeshes._ball(0.075), Vector3(way.x * wide, high, way.y * wide), Vector3.ONE, [Color("#fff6a8"), Color("#ffffff"), Color("#aef3ff")][i % 3]])
	return BattleMeshes.put_together(parts, true)


## One metre long (+Z), one wide; UV: along, across.
static func _arch_mesh() -> ArrayMesh:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in 28:
		for one: Array in [[i, 0.0], [i + 1, 0.0], [i + 1, 1.0], [i, 0.0], [i + 1, 1.0], [i, 1.0]]:
			var t := float(one[0]) / 28.0
			tool.set_uv(Vector2(t, one[1]))
			tool.set_normal(Vector3.UP)
			tool.add_vertex(Vector3(float(one[1]) - 0.5, arch(t) - 0.06, t))
	return tool.commit()


## A zone of light: the tree grows in its middle.
func grow_tree(who: BattleFighter, at: Vector2, seconds: float) -> void:
	if _trees.has(who.index):
		_trees[who.index].position = Vector3(at.x, 0, at.y)
		_tree_left[who.index] = seconds
		_trees[who.index].set_meta("long", seconds)


func lay_rainbow(who: BattleFighter) -> void:
	if not _arches.has(who.index):
		return
	var bow := _arches[who.index]
	var way := who.leap_to - who.leap_from
	bow.position = Vector3(who.leap_from.x, 0, who.leap_from.y)
	bow.basis = Basis(Vector3.UP, atan2(way.x, way.y)) * Basis.from_scale(Vector3(1.25, 1, maxf(0.1, way.length())))
	_arch_age[who.index] = 0.0
	bow.set_meta("long", who.leap_long)
	bow.show()


func _forest_move(delta: float, fighters: Array[BattleFighter]) -> void:
	for who in fighters:
		var i := who.index
		if _heaps.has(i):
			var on := who.dash > 0.0 and who.playing()
			_heaps[i].visible = on
			_sprays[i].emitting = on
			if on:
				var t := 1.0 - who.dash / float(who.dash_block.get("seconds", 1.0))
				var at := who.at + who.dash_way * 0.85
				_heaps[i].position = Vector3(at.x, 0, at.y)
				_heaps[i].rotation.y = atan2(who.dash_way.x, who.dash_way.y)
				_heaps[i].scale = Vector3.ONE * lerpf(0.5, 1.35, t)
				_sprays[i].position = Vector3(at.x, 0.25, at.y)
		if _trees.has(i):
			var left := maxf(0.0, _tree_left[i] - delta)
			_tree_left[i] = left
			_trees[i].visible = left > 0.0
			(_trees[i].get_child(0) as CPUParticles3D).emitting = left > 0.6
			if left > 0.0:
				var age := float(_trees[i].get_meta("long")) - left
				var t := minf(1.0, age / 0.9)
				var grown := (1.0 - pow(2.0, -8.0 * t) * cos(t * TAU * 1.4)) * minf(1.0, left * 4.0)
				_trees[i].scale = Vector3(lerpf(0.4, 1.0, grown) * grown, maxf(0.01, grown), lerpf(0.4, 1.0, grown) * grown) * 1.25 + Vector3.ONE * 0.01
				_trees[i].rotation.y = 0.25 * sin(age * 1.4)
		if _arches.has(i) and _arches[i].visible:
			_arch_age[i] += delta
			var long: float = _arches[i].get_meta("long")
			var t := _arch_age[i] / long
			var look := _arches[i].material_override as ShaderMaterial
			look.set_shader_parameter("grown", minf(1.0, t + 0.06 + 0.25 * minf(1.0, t * 4.0)))
			look.set_shader_parameter("gone", clampf((t - 1.25) * 1.6, 0.0, 1.0))
			_arches[i].visible = t < 1.9
