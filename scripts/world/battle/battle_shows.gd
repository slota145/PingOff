class_name BattleShows
extends Node3D
## What only one penguin has in its star show: the big phone of the gamer, the foam of the waltz with the mop, a cannon, a wall of ice.

## species: [model, seconds, size, behind the penguin (metres)].
const PROPS: Dictionary[String, Array] = {
	"olek": ["phonescreen", 2.2, 1.0, 1.0],
	"pirate": ["cannon", 1.6, 1.0, -0.7],
	"king": ["iglooshield", 2.6, 0.9, 1.0],
	"robot": ["iglooshield", 0.0, 1.0, 1.0],
	"gold": ["iglooshield", 1.6, 0.9, 1.0],
}

var effects: BattleEffects
var _props: Dictionary[String, Node3D] = {}
var _age: Dictionary[String, float] = {}
var _screens: Dictionary[String, ShaderMaterial] = {}
var _waltz: Dictionary[int, CPUParticles3D] = {}
var _stars: Dictionary[int, CPUParticles3D] = {}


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
		if who.species == "ola":
			_waltz[who.index] = _foam(BattleMeshes.of("bubble"), 26, 0.55, 1.5)
			_stars[who.index] = _foam(BattleMeshes.of("star"), 14, 0.5, 0.9)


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


func begin(who: BattleFighter) -> void:
	if not _props.has(who.species):
		return
	var prop := _props[who.species]
	var back: float = PROPS[who.species][3]
	var out := who.show_way
	if who.species == "olek":  # always behind him and turned to the player's eyes
		prop.position = Vector3(who.at.x, 0.4, who.at.y - back)
		prop.rotation = Vector3(-0.45, 0, 0)
	else:
		prop.position = Vector3(who.at.x - out.x * back, 0, who.at.y - out.y * back)
		prop.rotation = Vector3(0, atan2(out.x, out.y), 0)
	_age[who.species] = 0.0
	prop.show()


func move(delta: float, fighters: Array[BattleFighter]) -> void:
	for species in _props:
		var age := _age[species] + delta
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
	for who in fighters:
		if _waltz.has(who.index):
			var on := who.dash > 0.0 and who.playing()
			_waltz[who.index].emitting = on
			_stars[who.index].emitting = on
			var at := Vector3(who.at.x, 0.6, who.at.y)
			_waltz[who.index].position = at
			_stars[who.index].position = at
