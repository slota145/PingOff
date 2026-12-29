class_name FloeDye
extends RefCounted
## Launchers and gliders from the later laps of the snowy trail: the same models painted in other colours when they are needed, so an update stays small.

## of: the model; rules: [hue from, hue to, new colour, how bright]: every strong colour between the hues becomes this one, light stays light and dark
## dark; grey: the same for white, grey and black (without it they stay), light: they become at least so bright; dark: what is darker counts as black.
const DYES: Dictionary[String, Dictionary] = {
	"gun_frost": {"of": "gun_croc", "rules": [[0.10, 0.235, "#f2fbff", 1.3], [0.235, 0.55, "#5cc4ff", 1.75]]},
	"gun_orange": {"of": "gun_melon", "rules": [[0.15, 0.5, "#ff9a2a", 1.95], [0.0, 0.08, "#ffc93c", 1.25], [0.9, 1.0, "#ffc93c", 1.25]]},
	"gun_glacier": {"of": "gun_volcano", "rules": [[0.0, 0.2, "#35e0ff", 1.1]], "grey": "#d8eeff", "light": 0.86, "dark": 0.45},
	"gun_ghost": {"of": "gun_pirate", "rules": [[0.095, 0.2, "#e4fff2", 1.15], [0.0, 0.095, "#4fdca6", 1.7]], "grey": "#6a4fc0", "light": 0.45},
	"gun_mint": {"of": "gun_candy", "rules": [[0.0, 0.08, "#33cfa6", 1.1], [0.9, 1.0, "#33cfa6", 1.1], [0.25, 0.5, "#ff7fbd", 1.8]]},
	"gun_ruby": {"of": "gun_gold", "rules": [[0.05, 0.2, "#f0264f", 1.05], [0.5, 0.75, "#ffe066", 1.4]]},
	"gun_aurora": {"of": "gun_night", "rules": [[0.55, 0.9, "#17b8a0", 1.55], [0.05, 0.2, "#ff9ae6", 1.1]]},
	"glider_nightowl": {"of": "glider_owl", "rules": [[0.5, 0.75, "#7a55e8", 0.95]], "grey": "#b9a4ff", "light": 0.0},
	"glider_sunset": {"of": "glider_carpet", "rules": [[0.5, 0.75, "#ff4f8b", 1.05]]},
	"glider_icebird": {"of": "glider_phoenix", "rules": [[0.0, 0.085, "#2f9dff", 1.05], [0.085, 0.2, "#c4f3ff", 1.1], [0.9, 1.0, "#2f9dff", 1.05]]},
	"glider_candysaucer": {"of": "glider_saucer", "rules": [[0.42, 0.56, "#ff4fa0", 1.25]], "grey": "#ffd3e8", "light": 0.0},
	"glider_golddragon": {"of": "glider_dragon", "rules": [[0.2, 0.5, "#ffc21f", 1.55], [0.06, 0.2, "#f0453c", 1.0]]},
}


static func mesh(id: String) -> Mesh:
	return dyed(FloeScenery.mesh(DYES[id].of) as ArrayMesh, DYES[id])


## A copy of any model painted with the colours of its points.
static func dyed(old: ArrayMesh, dye: Dictionary) -> Mesh:
	var made := ArrayMesh.new()
	for i in old.get_surface_count():
		var parts := old.surface_get_arrays(i)
		if parts[Mesh.ARRAY_COLOR] == null:
			made.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, parts)
			made.surface_set_material(i, old.surface_get_material(i))
			continue
		var colors: PackedColorArray = parts[Mesh.ARRAY_COLOR]
		var known: Dictionary[Color, Color] = {}
		for k in colors.size():
			if not known.has(colors[k]):
				known[colors[k]] = _paint(colors[k], dye)
			colors[k] = known[colors[k]]
		parts[Mesh.ARRAY_COLOR] = colors
		made.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, parts)
		made.surface_set_material(i, old.surface_get_material(i))
	return made


static func _paint(color: Color, dye: Dictionary) -> Color:
	var seen := color.linear_to_srgb()
	var now := seen
	if seen.s < 0.16 or seen.v < float(dye.get("dark", 0.12)):
		if dye.has("grey"):
			var to := Color(dye.grey as String)
			now = Color.from_hsv(to.h, to.s, minf(1.0, maxf(seen.v, float(dye.light) + 0.6 * seen.v)) * to.v)
	else:
		for rule: Array in dye.rules:
			if seen.h >= rule[0] and seen.h <= rule[1]:
				var to := Color(rule[2] as String)
				now = Color.from_hsv(to.h, to.s * lerpf(0.75, 1.0, seen.s), minf(1.0, seen.v * float(rule[3])) * to.v)
				break
	now = now.srgb_to_linear()
	now.a = color.a
	return now
