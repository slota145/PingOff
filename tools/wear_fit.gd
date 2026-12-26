extends SceneTree
## Measures the bodies of all penguins for clothes on necks and backs (scripts/world/wear_body.gd) -> assets/models/wear/body_fit.json.
## Again after a change of a penguin's body or of WearBody.OWN: godot --headless --path . -s res://tools/wear_fit.gd
## For every species: "neck" = millimetres r, y for AROUND angles: the line in the fold under the head; "neck_skin", "back_skin" and "cape_skin" =
## how far the skin is from the axis (AROUND x ROWS, between the heights "low" and "high"), without what the penguin takes off for it.

var _wear: GDScript = load("res://scripts/world/wear_body.gd")


func _initialize() -> void:
	var shapes: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://assets/models/penguins.json"))
	var out := {}
	var around: int = _wear.AROUND
	var rows: int = _wear.ROWS
	for species: String in shapes:
		var model: Node3D = (load("res://assets/models/penguin_%s.glb" % species) as PackedScene).instantiate()
		var body := model.find_child("Body", true, false) as MeshInstance3D
		var head := model.find_child("Head", true, false) as MeshInstance3D
		var to_head := head.position - body.position
		var hr := float(shapes[species].head)
		var tall := float(shapes[species].body[1])
		var skull := _solid(head.mesh if species in _wear.HOODS else _wear.skin_only(head.mesh), to_head)
		var data := {"low": -0.80 * tall}
		for slot: String in ["neck", "back", "cape"]:
			if slot == "cape" and _wear.own(species, slot).is_empty():
				continue
			var own: Dictionary = _wear.own(species, slot)
			var skin := _solid(_wear.without(body.mesh, own.get("cloth", []) + (_wear.own(species, "neck").get("cloth", []) if own.get("behind", 0.0) == 0.0 else []) + _wear.LOOSE.get(species, []), own.get("behind", 0.0)), Vector3.ZERO,
				own.get("still", []).map(func(what: String) -> Node: return body.find_child(what, true, false)))
			if slot != "back":
				var line := PackedFloat32Array()
				var plain := _solid(_wear.skin_only(body.mesh), Vector3.ZERO)
				for i in around:  # where the head comes out of the body
					var y := to_head.y - hr * 0.95
					while y < to_head.y and _reach(skull, i, y) < _reach(plain, i, y):
						y += 0.005
					line.append(y)
				line = _soft(_soft(line))
				var ring := []
				var side := (line[around / 4] + line[around * 3 / 4]) / 2.0
				for i in around:
					# loose under the chin, or it would lie deep in the shadow of the beak
					var y := lerpf(line[i], side, 0.55 * maxf(0.0, cos(i * TAU / around)))
					ring.append_array([maxf(_reach(skin, i, y), _reach(skull, i, y)), y])
				data["high"] = to_head.y - hr * 0.1
				data[slot] = ring.map(func(x: float) -> int: return roundi(x * 1000.0))
			var bytes := PackedByteArray()
			for row in rows:
				var y := lerpf(data.low, data.high, row / (rows - 1.0))
				for i in around:
					bytes.resize(bytes.size() + 2)
					bytes.encode_u16(bytes.size() - 2, roundi(maxf(_reach(skin, i, y), _reach(skull, i, y)) * 1000.0))
			data[slot + "_skin"] = Marshalls.raw_to_base64(bytes)
		if data.neck_skin == data.back_skin:
			data.erase("back_skin")
		out[species] = data
		print("%-11s front %s side %s back %s high %.2f" % [species, data.neck.slice(0, 2), data.neck.slice(12, 14), data.neck.slice(24, 26), data.high * 1000])
		model.free()
	var file := FileAccess.open(_wear.FIT, FileAccess.WRITE)
	file.store_string(JSON.stringify(out, " ").replace("\n   ", " "))
	quit()


func _solid(mesh: Mesh, move: Vector3, more: Array = []) -> TriangleMesh:
	var faces := mesh.get_faces()
	for i in faces.size():
		faces[i] += move
	for part: MeshInstance3D in more:
		faces.append_array(part.transform * part.mesh.get_faces())
	var solid := TriangleMesh.new()
	solid.create_from_faces(faces)
	return solid


## How far the surface is from the axis; several rays, because one may slip through a seam.
func _reach(mesh: TriangleMesh, i: int, y: float) -> float:
	var best := 0.0
	for shake: float in [-0.013, 0.002, 0.014]:
		var a: float = i * TAU / _wear.AROUND + shake
		var way := Vector3(sin(a), 0, cos(a))
		var hit := mesh.intersect_ray(Vector3(0, y + shake * 0.1, 0) + way * 1.5, -way)
		if hit:
			best = maxf(best, Vector2(hit.position.x, hit.position.z).length())
	return best


func _soft(line: PackedFloat32Array) -> PackedFloat32Array:
	var out := line.duplicate()
	for i in line.size():
		out[i] = line[i] * 0.5 + (line[i - 1] + line[(i + 1) % line.size()]) * 0.25
	return out
