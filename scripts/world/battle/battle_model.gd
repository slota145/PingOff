class_name BattleModel
extends RefCounted
## The models of the snowball battle (assets/models/battle/, tools/blender/arena.py and battle_props.py) ready to use, and the team clothes.

const FILE := "res://assets/models/battle/%s.glb"
## Team colours: main, dark, light.
const COLORS: Dictionary[String, Array] = {
	"blue": [Color("#2f7fd0"), Color("#1f5fa8"), Color("#9ccbf5")],
	"orange": [Color("#f0782a"), Color("#c4561a"), Color("#ffd0a0")],
	"red": [Color("#e03434"), Color("#a81f2a"), Color("#ffb3ab")],
}
static var _dyed: Dictionary[String, ArrayMesh] = {}


static func make(id: String) -> Node3D:
	return painted((load(FILE % id if not "/" in id else "res://assets/models/%s.glb" % id) as PackedScene).instantiate())


## Turns on the painted points of a model. The materials are shared, so this costs nothing the second time.
static func painted(model: Node3D) -> Node3D:
	for part: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
		for i in part.mesh.get_surface_count():
			var look := part.mesh.surface_get_material(i) as StandardMaterial3D
			if look and not look.vertex_color_use_as_albedo:
				look.vertex_color_use_as_albedo = true
			if look and look.resource_name.begins_with("paint_glow"):
				look.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	return model


## The scarf of the penguins' wardrobe (and the bobble hat, if hat) in the colours of a team, on any penguin; its other clothes stay on.
## The penguin must be in the scene already. Wear.dress(who, ids) without them takes them off.
static func dress(who: Penguin, team: String, hat := false) -> void:
	var ids: Array = who.clothes.keys().filter(func(id: String) -> bool:
		var slot: String = Catalog.THINGS[id].slot
		return slot != "neck" and not (hat and slot == "head"))
	Wear.dress(who, ids + (["scarf", "bobble"] if hat else ["scarf"]))
	for id: String in ["scarf", "bobble"]:
		if who.clothes.has(id) and (id == "scarf" or hat):
			_dye(who.clothes[id], who.species, team)


static func _dye(cloth: Node3D, species: String, team: String) -> void:
	for part: MeshInstance3D in cloth.find_children("*", "MeshInstance3D", true, false):
		var key := "%s/%s/%s/%s" % [team, species, cloth.name, part.name]
		if not _dyed.has(key):
			_dyed[key] = _in_colors(part.mesh, COLORS[team], part.name.begins_with("SwayPompom"))
		part.mesh = _dyed[key]


## Red becomes the main colour of the team, yellow the light one, blue the dark one; white stays.
static func _in_colors(mesh: Mesh, colors: Array, pompom: bool) -> ArrayMesh:
	var out := ArrayMesh.new()
	for i in mesh.get_surface_count():
		var arrays := mesh.surface_get_arrays(i)
		if arrays[Mesh.ARRAY_COLOR] != null:
			var srgb := (mesh.surface_get_material(i) as StandardMaterial3D).vertex_color_is_srgb
			var points: PackedColorArray = arrays[Mesh.ARRAY_COLOR]
			for k in points.size():
				var c := points[k]
				if pompom:
					points[k] = _as(Color("#fff4e4"), srgb) * (0.7 + 0.3 * c.r)
				elif c.s > 0.25:
					var to: Color = colors[0]
					if c.h > 0.08 and c.h < 0.25:
						to = colors[2]
					elif c.h > 0.45 and c.h < 0.75:
						to = colors[1]
					points[k] = _as(to, srgb) * clampf(c.v / 0.75, 0.6, 1.1)
				points[k].a = 1.0
			arrays[Mesh.ARRAY_COLOR] = points
		out.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
		out.surface_set_material(i, mesh.surface_get_material(i))
	return out


static func _as(color: Color, srgb: bool) -> Color:
	return color if srgb else color.srgb_to_linear()
