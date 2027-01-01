class_name SeaLook
extends RefCounted
## What a ship of the player wears from the shipyard: pictures on the sails, a figure at the bow, a flag and paint on the planks
## (docs/references/sea_new_looks.jpg). Works on any model of sea_ships.py: nodes Sail*, Balloon, Flag0, Figure and Planks.

const KINDS: Array[String] = ["sail", "figure", "flag", "paint"]
const PAINTS: Dictionary[String, Color] = {"red": Color("#e2483d"), "orange": Color("#f58a2c"), "yellow": Color("#f7c52e"), "green": Color("#4fae4a"), "teal": Color("#27a8a0"), "blue": Color("#3b7fe0"),
	"purple": Color("#8d54cf"), "pink": Color("#f27db0"), "white": Color("#f3f3f5"), "black": Color("#3c3f4d")}
## How bright the planks are on average: paint keeps every seam and shadow.
const WOOD := 0.72
const CLOTH := "res://assets/models/sea/cloth_%s.jpg"
const FLAG := "res://assets/models/sea/flag_%s.png"


## Can this ship wear such a thing at all?
static func fits(ship: String, kind: String) -> bool:
	return kind != "sail" or not SeaShip.OWN[ship].has("steam")


## look: {sail, figure, flag, paint}, each an id or "" = as it was built. Returns the materials of cloth and flags that need the time.
static func dress(model: Node3D, written: Dictionary, look: Dictionary) -> Dictionary[String, Array]:
	var out: Dictionary[String, Array] = {"cloth": [], "flag": []}
	var sail: String = look.get("sail", "")
	if sail != "":
		var cloth := ShaderMaterial.new()
		cloth.shader = load("res://assets/shaders/sea_sail.gdshader")
		cloth.set_shader_parameter("art", load(CLOTH % sail))
		cloth.set_shader_parameter("printed", 1.0)
		for node in model.find_children("Sail*", "MeshInstance3D", true, false) as Array[Node]:
			var part := node as MeshInstance3D
			part.mesh = _printed(part.mesh, (written.get("cloths", {}) as Dictionary).get(str(part.name), []))
			part.material_override = cloth
		out.cloth.append(cloth)
		var balloon := model.find_child("Balloon", true, false) as MeshInstance3D
		if balloon:
			var skin := cloth.duplicate() as ShaderMaterial
			skin.set_shader_parameter("calm", 1.0)
			balloon.mesh = _wrapped(balloon.mesh)
			balloon.material_override = skin
	var figure: String = look.get("figure", "")
	var old := model.find_child("Figure", true, false) as Node3D
	if figure != "" and old:
		var spot: Array = (written.get("spots", {}).get("figure", [[0, 0, 0, 1.0]]) as Array)[0]
		var new_ := SeaKit.model("figure_" + figure)
		new_.name = "NewFigure"
		old.get_parent().add_child(new_)
		new_.position = old.position
		new_.scale = Vector3.ONE * float(spot[3])
		old.hide()
	var flag: String = look.get("flag", "")
	var cloth_ := model.find_child("Flag0", true, false) as MeshInstance3D
	if flag != "" and cloth_:
		var size := cloth_.get_aabb().size
		var art: Texture2D = load(FLAG % flag)
		cloth_.mesh = _banner(maxf(size.z * 1.15, 1.5), art)
		var wind := ShaderMaterial.new()
		wind.shader = load("res://assets/shaders/sea_flag.gdshader")
		wind.set_shader_parameter("art", art)
		cloth_.material_override = wind
		out.flag.append(wind)
	var paint: String = look.get("paint", "")
	if PAINTS.has(paint):
		for planks: MeshInstance3D in model.find_children("Planks", "MeshInstance3D", true, false):
			planks.mesh = _painted(planks.mesh as ArrayMesh, PAINTS[paint])
	return out


static func _arrays(mesh: Mesh, change: Callable) -> ArrayMesh:
	var made := ArrayMesh.new()
	for i in mesh.get_surface_count():
		var parts := mesh.surface_get_arrays(i)
		change.call(parts)
		made.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, parts)
		made.surface_set_material(i, mesh.surface_get_material(i))
	return made


## The picture once on every square sail (rows: [top, bottom, width at the top, width at the bottom]); a three-cornered one gets the middle of it.
## Every sail has two layers, so that the picture looks right from both sides.
static func _printed(mesh: Mesh, rows: Array) -> ArrayMesh:
	var box := mesh.get_aabb()
	return _arrays(mesh, func(parts: Array) -> void:
		var points: PackedVector3Array = parts[Mesh.ARRAY_VERTEX]
		var ways: PackedVector3Array = parts[Mesh.ARRAY_NORMAL]
		var uv := PackedVector2Array()
		uv.resize(points.size())
		for i in points.size():
			var p := points[i]
			var side := 1.0 if ways[i].z >= 0.0 else -1.0
			if rows.is_empty():
				uv[i] = Vector2(0.5 + side * 0.8 * (p.x - box.get_center().x) / box.size.x, 0.5 - 0.8 * (p.y - box.get_center().y) / box.size.y)
				continue
			var row: Array = rows[0]
			var least := INF
			for one: Array in rows:
				var off := absf(p.y - (float(one[0]) + float(one[1])) * 0.5) / (float(one[0]) - float(one[1]))
				if off < least:
					least = off
					row = one
			var v := clampf((float(row[0]) - p.y) / (float(row[0]) - float(row[1])), 0.0, 1.0)
			uv[i] = Vector2(0.5 + side * p.x / lerpf(row[2], row[3], v), v)
		parts[Mesh.ARRAY_TEX_UV] = uv)


## Round a balloon: the picture is on both sides of it.
static func _wrapped(mesh: Mesh) -> ArrayMesh:
	var box := mesh.get_aabb()
	return _arrays(mesh, func(parts: Array) -> void:
		var points: PackedVector3Array = parts[Mesh.ARRAY_VERTEX]
		var uv := PackedVector2Array()
		uv.resize(points.size())
		for i in points.size():
			var p := points[i] - box.get_center()
			uv[i] = Vector2(0.5 - (1.0 if p.x >= 0.0 else -1.0) * p.z / box.size.z * 1.6, 0.5 - p.y / box.size.y * 1.05)
		parts[Mesh.ARRAY_TEX_UV] = uv)


static func _painted(mesh: ArrayMesh, paint: Color) -> ArrayMesh:
	return _arrays(mesh, func(parts: Array) -> void:
		var colors: PackedColorArray = parts[Mesh.ARRAY_COLOR]
		for i in colors.size():
			var old := colors[i].linear_to_srgb()
			var k := old.v / WOOD
			var now := Color.from_hsv(paint.h, paint.s * clampf(1.25 - 0.25 * k, 0.8, 1.15), clampf(paint.v * lerpf(1.0, k, 0.85), 0.0, 1.0))
			colors[i] = now.srgb_to_linear()
		parts[Mesh.ARRAY_COLOR] = colors)


## Cloth from the pole at the front to the back (-z), as high as its picture says.
static func _banner(long: float, art: Texture2D) -> ArrayMesh:
	var tall := long * float(art.get_height()) / float(art.get_width())
	var points := PackedVector3Array()
	var uv := PackedVector2Array()
	var ways := PackedVector3Array()
	var order := PackedInt32Array()
	var n := 10
	for i in n + 1:
		for k in 2:
			points.append(Vector3(0, -tall * k + 0.05, -long * i / n))
			uv.append(Vector2(float(i) / n, k))
			ways.append(Vector3(0.45, 0.89, 0))
		if i > 0:
			var a := i * 2 - 2
			order.append_array([a, a + 2, a + 1, a + 1, a + 2, a + 3])
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = points
	arrays[Mesh.ARRAY_TEX_UV] = uv
	arrays[Mesh.ARRAY_NORMAL] = ways
	arrays[Mesh.ARRAY_INDEX] = order
	var made := ArrayMesh.new()
	made.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	return made
