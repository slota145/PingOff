class_name BattleMeshes
extends RefCounted
## One mesh for every look of a flying thing: made from the models of the battle, or put together here from balls and boxes with painted points.

## look: [model, radius of the model, how it turns (roll, fly = nose first, spin = like a plate, face = to the camera, flap = with wings, tumble), colours].
const LOOKS: Dictionary[String, Array] = {
	"snow": ["snowball", 0.155, "roll", ["#e4f1ff"]],
	"cannonball": ["bigball", 0.5, "roll", ["#d2e4fa"]],
	"rubber": ["bouncyball", 0.22, "roll", ["#ffffff"]],
	"party": ["bouncyball", 0.22, "roll", ["#ffb3c7", "#b8e986", "#9fd8ff", "#ffe08a", "#d9b8ff"]],
	"boomerang": ["boomerang", 0.36, "spin", ["#d8f3ff"]],
	"bottle": ["potion", 0.26, "tumble", ["#ffffff"]],
	"rocket": ["rocketball", 0.24, "fly", ["#ffffff"]],
	"rainbow": ["rainbowball", 0.21, "roll", ["#ffffff"]],
	"arc": ["", 0.3, "roll", ["#ff5d5d", "#ffa040", "#ffe14d", "#6fdc6f", "#4db8ff", "#6f7bff", "#c77dff"]],
	"melon": ["melonball", 0.19, "roll", ["#ffffff"]],
	"seed": ["", 0.2, "tumble", ["#ffffff"]],
	"gold": ["goldball", 0.195, "roll", ["#ffffff"]],
	"cursor": ["drone", 0.26, "face", ["#ffffff"]],
	"pixel": ["pixelblock", 0.32, "square", ["#7fe3ff", "#ff9ecb", "#ffe27a", "#a5f08c", "#c9a8ff"]],
	"icefish": ["icefish", 0.30, "fly", ["#ffffff"]],
	"frost": ["frost", 0.36, "fly", ["#ffffff"]],
	"suds": ["soapbubble", 0.5, "face", ["#ffffff"]],
	"bubble": ["soapbubble", 0.5, "face", ["#ffffff"]],
	"star": ["star", 0.27, "face", ["#ffffff"]],
	"heart": ["heart", 0.235, "face", ["#ffffff", "#ffd0dc"]],
	"flake": ["icicle", 0.3, "fly", ["#ffffff"]],
	"note": ["", 0.3, "face", ["#ff6fa8", "#5b8dff", "#ffb52e"]],
	"bone": ["", 0.3, "spin", ["#ffffff"]],
	"pancake": ["", 0.34, "spin", ["#ffffff"]],
	"pillow": ["", 0.34, "tumble", ["#ffffff", "#cfe4ff", "#ffd9ec"]],
	"fire": ["", 0.3, "fly", ["#ffffff"]],
	"water": ["", 0.3, "fly", ["#5fc4ff"]],
	"gear": ["", 0.32, "spin", ["#ffffff", "#ffd27a"]],
	"flower": ["", 0.32, "spin", ["#ff8fb8", "#ffd34d", "#ff9d5c"]],
	"chick": ["", 0.3, "stand", ["#ffffff"]],
	"moon": ["", 0.3, "tumble", ["#ffffff"]],
	"coin": ["", 0.3, "tumble", ["#ffffff"]],
	"bat": ["snowbat", 0.27, "flap", ["#ffffff", "#ffe3f0", "#dff0ff"]],
	"disc": ["snowshield", 0.48, "spin", ["#ffffff"]],
	"honey": ["honeyball", 0.21, "roll", ["#ffffff"]],
	"bee": ["beelet", 0.2, "stand", ["#ffffff"]],
}
static var _made: Dictionary[String, Mesh] = {}


static func of(look: String) -> Mesh:
	if not _made.has(look):
		_made[look] = _merge(BattleModel.make(LOOKS[look][0])) if LOOKS[look][0] != "" else _own(look)
	return _made[look]


## All pieces of a model as one mesh.
static func _merge(model: Node3D) -> ArrayMesh:
	var tools: Dictionary[Material, SurfaceTool] = {}
	for part: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
		var place := part.transform
		var up := part.get_parent() as Node3D
		while up and up != model:
			place = up.transform * place
			up = up.get_parent() as Node3D
		for i in part.mesh.get_surface_count():
			var look := part.mesh.surface_get_material(i)
			if not tools.has(look):
				tools[look] = SurfaceTool.new()
				tools[look].begin(Mesh.PRIMITIVE_TRIANGLES)
			tools[look].append_from(part.mesh, i, place)
	var out := ArrayMesh.new()
	for look in tools:
		tools[look].commit(out)
		var own := look as StandardMaterial3D
		if own and own.resource_name in ["frost", "bubble"]:
			own = own.duplicate()
			own.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
			own.albedo_color.a = 0.72 if own.resource_name == "frost" else 0.5
		out.surface_set_material(out.get_surface_count() - 1, own if own else look)
	model.free()
	return out


static func _own(look: String) -> ArrayMesh:
	var parts: Array[Array] = []
	match look:
		"arc", "water":
			parts = [[_ball(0.3), Vector3.ZERO, Vector3.ONE, Color.WHITE]]
		"seed":
			parts = [[_ball(0.2), Vector3.ZERO, Vector3(1, 1.2, 0.7), Color("#ff5564")], [_ball(0.06), Vector3(0.05, 0.05, 0.14), Vector3.ONE, Color("#3a2525")], [_ball(0.06), Vector3(-0.08, -0.06, 0.13), Vector3.ONE, Color("#3a2525")]]
		"note":
			parts = [[_ball(0.15), Vector3(-0.08, -0.22, 0), Vector3(1.2, 0.9, 0.8), Color.WHITE], [_box(0.07, 0.5, 0.07), Vector3(0.07, 0.04, 0), Vector3.ONE, Color.WHITE], [_box(0.24, 0.12, 0.07), Vector3(0.17, 0.25, 0), Vector3.ONE, Color.WHITE]]
		"bone":
			parts = [[_box(0.46, 0.13, 0.13), Vector3.ZERO, Vector3.ONE, Color("#fff4e0")]]
			for x: float in [-0.25, 0.25]:
				for z: float in [-0.09, 0.09]:
					parts.append([_ball(0.12), Vector3(x, 0, z), Vector3.ONE, Color("#fffaf0")])
		"pancake":
			parts = [[_round(0.34, 0.09), Vector3.ZERO, Vector3.ONE, Color("#d98f3d")], [_round(0.30, 0.1), Vector3(0, 0.01, 0), Vector3.ONE, Color("#f4c474")], [_box(0.16, 0.08, 0.16), Vector3(0, 0.09, 0), Vector3.ONE, Color("#fff2a0")]]
		"pillow":
			parts = [[_ball(0.34), Vector3.ZERO, Vector3(1.1, 0.5, 0.85), Color.WHITE]]
			for x: float in [-0.3, 0.3]:
				for z: float in [-0.22, 0.22]:
					parts.append([_ball(0.09), Vector3(x, 0, z), Vector3.ONE, Color("#e6eefc")])
		"fire":
			parts = [[_ball(0.3), Vector3(0, 0, -0.06), Vector3(0.95, 0.95, 1.3), Color("#ff7a1f")], [_ball(0.24), Vector3(0, 0.05, 0.12), Vector3.ONE, Color("#ffc83a")], [_ball(0.12), Vector3(0, 0.1, 0.26), Vector3.ONE, Color("#fff6c0")]]
		"gear":
			parts = [[_round(0.23, 0.12), Vector3.ZERO, Vector3.ONE, Color("#aab7c4")], [_round(0.09, 0.14), Vector3.ZERO, Vector3.ONE, Color("#5c6b7a")]]
			for i in 6:
				var out := Vector3.RIGHT.rotated(Vector3.UP, i * TAU / 6.0)
				parts.append([_box(0.14, 0.11, 0.14), out * 0.26, Vector3.ONE, Color("#aab7c4")])
		"flower":
			parts = [[_ball(0.11), Vector3(0, 0.03, 0), Vector3.ONE, Color("#fff08a")]]
			for i in 5:
				var out := Vector3.RIGHT.rotated(Vector3.UP, i * TAU / 5.0)
				parts.append([_ball(0.14), out * 0.19, Vector3(1, 0.45, 1), Color.WHITE])
		"chick":
			parts = [[_ball(0.26), Vector3.ZERO, Vector3.ONE, Color("#9b9894")], [_ball(0.19), Vector3(0, -0.02, 0.1), Vector3.ONE, Color("#f0eae2")], [_ball(0.07), Vector3(0, 0.03, 0.29), Vector3(1.1, 0.8, 1.2), Color("#ff9a2e")],
				[_ball(0.045), Vector3(-0.1, 0.1, 0.25), Vector3.ONE, Color("#22252c")], [_ball(0.045), Vector3(0.1, 0.1, 0.25), Vector3.ONE, Color("#22252c")]]
		"moon":
			parts = [[_ball(0.3), Vector3.ZERO, Vector3.ONE, Color("#f3e9bf")]]
			for at: Vector3 in [Vector3(0.12, 0.2, 0.16), Vector3(-0.18, 0.02, 0.2), Vector3(0.05, -0.2, 0.18), Vector3(-0.05, 0.15, -0.22), Vector3(0.22, -0.05, -0.15)]:
				parts.append([_ball(0.075), at, Vector3.ONE, Color("#cdbd84")])
		"coin":
			parts = [[_round(0.3, 0.08), Vector3.ZERO, Vector3.ONE, Color("#f0a21e")], [_round(0.24, 0.1), Vector3.ZERO, Vector3.ONE, Color("#ffd84d")]]
	return put_together(parts, look in ["fire", "arc", "note"], look == "fire")


## parts: [mesh, place, scale, colour].
static func put_together(parts: Array[Array], glow := false, soft := false) -> ArrayMesh:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	for one in parts:
		var arrays: Array = (one[0] as PrimitiveMesh).get_mesh_arrays()
		var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
		var normals: PackedVector3Array = arrays[Mesh.ARRAY_NORMAL]
		var size: Vector3 = one[2]
		var dark: Color = (one[3] as Color).lerp(Color("#4a6fb0"), 0.18)
		for i: int in arrays[Mesh.ARRAY_INDEX]:
			tool.set_color((one[3] as Color).lerp(dark, 0.0 if glow else clampf(0.5 - normals[i].y * 0.5, 0.0, 1.0)))
			tool.set_normal((normals[i] / size).normalized())
			tool.add_vertex(points[i] * size + (one[1] as Vector3))
	var out := tool.commit()
	out.surface_set_material(0, paint(glow))
	if soft:
		(out.surface_get_material(0) as StandardMaterial3D).transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	return out


static func paint(glow := false) -> StandardMaterial3D:
	var look := StandardMaterial3D.new()
	look.vertex_color_use_as_albedo = true
	look.vertex_color_is_srgb = true
	look.roughness = 0.6
	if glow:
		look.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	return look


static func _ball(radius: float) -> SphereMesh:
	var mesh := SphereMesh.new()
	mesh.radius = radius
	mesh.height = radius * 2.0
	mesh.radial_segments = 12
	mesh.rings = 6
	return mesh


static func _box(x: float, y: float, z: float) -> BoxMesh:
	var mesh := BoxMesh.new()
	mesh.size = Vector3(x, y, z)
	return mesh


static func _round(radius: float, high: float) -> CylinderMesh:
	var mesh := CylinderMesh.new()
	mesh.top_radius = radius
	mesh.bottom_radius = radius
	mesh.height = high
	mesh.radial_segments = 16
	mesh.rings = 1
	return mesh


## A flat ring or disc on the ground, white; its edge fades (alpha of the points).
static func disc(inner := 0.0, soft := 0.12, around := 28) -> ArrayMesh:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	var rings: Array = [[inner, 1.0 if inner == 0.0 else 0.0], [minf(1.0, inner + soft) if inner > 0.0 else 0.001, 1.0], [1.0 - soft, 1.0], [1.0, 0.0]]
	for k in 3:
		for i in around:
			var a := i * TAU / around
			var b := (i + 1) * TAU / around
			var corner: Array = []
			for one: Array in [[a, k], [b, k], [b, k + 1], [a, k], [b, k + 1], [a, k + 1]]:
				corner.append([Vector3(cos(one[0]), 0, sin(one[0])) * float(rings[one[1]][0]), float(rings[one[1]][1])])
			for one: Array in corner:
				tool.set_color(Color(1, 1, 1, one[1]))
				tool.set_normal(Vector3.UP)
				tool.add_vertex(one[0])
	return tool.commit()


## Unlit, see-through, seen from both sides.
static func film(color: Color, over := 0) -> StandardMaterial3D:
	var look := StandardMaterial3D.new()
	look.albedo_color = color
	look.vertex_color_use_as_albedo = true
	look.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	look.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	look.cull_mode = BaseMaterial3D.CULL_DISABLED
	look.render_priority = over
	return look
