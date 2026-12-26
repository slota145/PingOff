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
	"viking": ["longship", 0.0, 0.92, 0.0],
}

## The game on the big phone is won.
signal phone_won

var _props: Dictionary[String, Node3D] = {}
var _age: Dictionary[String, float] = {}
var _screens: Dictionary[String, ShaderMaterial] = {}
var _waltz: Dictionary[int, CPUParticles3D] = {}
var _stars: Dictionary[int, CPUParticles3D] = {}

var _swirls: Dictionary[int, MeshInstance3D] = {}
## The cloud a vampire turns into, the boats of the vikings, the stars round dizzy heads.
const CLOUD := 18
var _bats: Dictionary[int, MultiMesh] = {}
var _bats_age: Dictionary[int, float] = {}
var _boats: Dictionary[int, Node3D] = {}
var _spray: Dictionary[int, CPUParticles3D] = {}
var _dizzy: MultiMesh
var _time := 0.0


func ready_for(fighters: Array[BattleFighter]) -> void:
	for who in fighters:
		if PROPS.has(who.species) and PROPS[who.species][1] > 0.0:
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
				tool.add_vertex(Vector3(cos(way), 0.12, sin(way)) * (1.0 - (0.0 if one[1] else 0.42) * (1.0 - t * 0.8)))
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
		var wide := sqrt(1.0 - tall * tall) * (0.72 + 0.15 * sin(_time * 6.0 + i)) * (0.3 + 0.7 * smoothstep(0.0, 0.25, age)) + apart * 2.4
		var at := Vector3(who.at.x + cos(turn) * wide, 0.8 + up * 1.5 + tall * 0.55 + apart * 1.3 + 0.1 * sin(_time * 9.0 + i * 1.7), who.at.y + sin(turn) * wide * 0.8)
		many.set_instance_transform(i, Transform3D(BattleFlying.flap(_time + i * 0.19, way).scaled(Vector3.ONE * (1.0 + 0.25 * sin(i * 5.0)) * 1.05 * (1.0 - apart)), at))


func _sail(who: BattleFighter, delta: float) -> void:
	var boat := _boats[who.index]
	var on := who.playing() and who.dash > 0.0 and who.dash_block.has("ride")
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
	if not _props.has(who.species):
		return
	var prop := _props[who.species]
	var back: float = PROPS[who.species][3]
	var out := who.show_way
	if who.species == "olek":  # always behind him and turned to the player's eyes
		prop.position = Vector3(who.at.x, 1.3, who.at.y - back)
		prop.rotation = Vector3(-0.45, 0, 0)
	else:
		prop.position = Vector3(who.at.x - out.x * back, 0, who.at.y - out.y * back)
		prop.rotation = Vector3(0, atan2(out.x, out.y), 0)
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
			if _screens.has(species):
				_screens[species].set_shader_parameter("age", age)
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
