class_name WearBody
extends RefCounted
## Clothes from eggs on necks, backs and bellies, on any penguin. The models (tools/blender/wear_body.py, wear_body_2.py) are made for a round penguin: parts called
## Fold... lie as a ring in the fold between head and body, parts called Skin... lie flat on the skin. Both are bent once onto the real body
## (measured by tools/wear_fit.gd) and kept; all other parts only find their place. More kinds of parts: wear_body_2.py.

const FIT := "res://assets/models/wear/body_fit.json"
## Measured places: angles all round (0 = front, + = to its left, +X) and rows from the lowest to the highest one.
const AROUND := 24
const ROWS := 20
## What a penguin wears itself and has to take off for a new thing: nodes, and surfaces of its body (names of the materials).
## still = hangs in the way, so it does not swing;
## "cape" = in the way of a cape only.
## behind = everything of these surfaces that sticks out farther back than this (metres).
const OWN: Dictionary[String, Dictionary] = {
	"kaniek": {"neck": {"nodes": ["SwayScarf"], "cloth": ["scarf", "fold"]}},
	"hawaii": {"neck": {"cloth": ["string", "pink", "pink_throat", "button", "yellow", "yellow_throat", "orange", "orange_throat"]}},
	"chef": {"neck": {"nodes": ["SwayKerchief"], "cloth": ["kerchief", "kerchief_fold"]}, "back": {"nodes": ["SwayBow"]}, "belly": {"nodes": ["SwayBow"]}},
	"diver": {"belly": {"cloth": ["ring", "ring_white"]}},
	"husky": {"neck": {"nodes": ["SwayKnot"], "cloth": ["cloth", "cloth_dark"]}},
	"propeller": {"neck": {"cloth": ["bow", "bow_fold"]}},
	"rich": {"neck": {"nodes": ["SwayMedallion"], "cloth": ["gold"]}},
	"hero": {"back": {"nodes": ["SwayCape"]}},
	"wizard": {"back": {"nodes": ["SwayCape"]}, "cape": {"cloth": ["cape", "gold", "gold_dark"]}},
	"king": {"neck": {"cloth": ["rim", "gold"]}, "back": {"nodes": ["SwayCape"]}, "cape": {"cloth": ["cape", "ermine", "rim", "gold"]}},
	"robot": {"back": {"nodes": ["KeyMount"], "cloth": ["brass_dark"]}},
	"astronaut": {"back": {"cloth": ["orange", "grey", "shell", "back", "dark", "ear"], "behind": 0.30}},
	"ola": {"back": {"still": ["SwayCapeHair"], "nodes": ["SwayBowL", "SwayBowR"]}},
	"dragon": {"back": {"nodes": ["FlameWingL", "FlameWingR"]}},
	"krzychu": {"neck": {"cloth": ["clasp", "clasp_dark"]}, "back": {"nodes": ["SwayCape"], "still": ["SwayCapeHair"]}, "cape": {"cloth": ["cape", "clasp", "clasp_dark"]}},
	"angel": {"neck": {"nodes": ["SwayHeart"], "cloth": ["gold"]}, "back": {"nodes": ["FlapWingL", "FlapWingR"]}},
	"devil": {"back": {"nodes": ["FlapWingL", "FlapWingR"]}},
	"knight": {"back": {"nodes": ["SwayCape"]}, "cape": {"cloth": ["cape", "gold"]}},
	"vampire": {"neck": {"cloth": ["bow", "bow_fold"]}, "back": {"nodes": ["SwayCape"]}, "cape": {"cloth": ["cape", "cape_inside", "collar_red", "collar_edge"]}},
	"viking": {"belly": {"cloth": ["belt", "belt_edge", "gold"]}, "cape": {"cloth": ["fur", "fur_dark", "fur_light"]}},
	"bee": {"back": {"nodes": ["FlameBuzzL", "FlameBuzzR"]}},
	"waldek": {"belly": {"cloth": ["belt", "belt_dark", "gold", "stitch", "hole"]}},
	"tofina": {"neck": {"nodes": ["SwayTag"], "cloth": ["collar", "collar_dark", "gold"]}, "belly": {"nodes": ["FlapWingTail"]}, "cape": {"nodes": ["FlapWingTail"]}},
	"pug": {"neck": {"nodes": ["SwayTag"], "cloth": ["collar", "collar_dark", "gold"]}, "cape": {"nodes": ["FlapWingTail"]}},
	"domka": {"neck": {"cloth": ["pearl"]}},
	"gocha": {"neck": {"nodes": ["SwayMoon"], "cloth": ["silver"]}, "back": {"still": ["SwayCapeHair"]}, "cape": {"still": ["SwayCapeHair"], "cloth": ["boa", "boa_light", "boa_violet", "silver"]}},
	"kacha": {"back": {"nodes": ["SwayBow"]}, "belly": {"nodes": ["SwayBow"]}},
	"fijap": {"back": {"nodes": ["SwayHose"]}},
	"banana": {"neck": {"nodes": ["SwayPeelFrontL", "SwayPeelFrontR"]}, "back": {"nodes": ["SwayPeelBackL", "SwayPeelBackR"]}, "cape": {"nodes": ["SwayPeelSideL", "SwayPeelSideR"]}},
	"catfish": {"neck": {"nodes": ["SwayBell"], "cloth": ["collar"]}, "back": {"nodes": ["SwayTail"]}, "cape": {"nodes": ["SwayFin"]}},
}
## What does not count as the skin, because things go under it.
const LOOSE: Dictionary[String, Array] = {"diver": ["ring", "ring_white"]}
## Small corrections by eye: "size", and "up", "out" in metres; for a slot or for one thing.
const FIX: Dictionary[String, Dictionary] = {
	"diver": {"back": {"size": 0.76, "up": 0.02}, "wings": {"size": 1.0, "up": 0.07}},
	"husky": {"back": {"size": 0.82, "up": 0.01}, "wings": {"size": 1.0, "up": 0.08}, "fin": {"size": 0.95, "up": 0.07}},
	"firefighter": {"wings": {"up": -0.05, "out": 0.05}},
	"wizard": {"wings": {"up": -0.02, "out": 0.05}},
	"astronaut": {"wings": {"size": 1.25, "up": 0.08}},
	"dino": {"wings": {"size": 1.2, "up": 0.05}},
	"tofina": {"jetpack": {"size": 0.92, "up": 0.05}},
	"pug": {"back": {"size": 0.92, "up": 0.03}, "jetpack": {"size": 0.88, "up": 0.06}, "wings": {"size": 1.0, "up": 0.03}},
	"gocha": {"wings": {"size": 1.12}},
}
## How the models are made (tools/blender/wear_body.py).
const POLE := 0.35
const HIGH := 0.42
## The middle of a thing on the back, below the fold under the head.
const BELOW: Dictionary[String, float] = {"backpack": 0.315, "jetpack": 0.29, "wings": 0.17, "shell": 0.315, "basket": 0.29, "ladybug": 0.24, "fin": 0.30}
const SIZE: Dictionary[String, float] = {"backpack": 1.15, "jetpack": 1.2, "wings": 1.4, "bowtie": 1.15, "shell": 1.15, "basket": 1.2, "ladybug": 1.2, "fin": 1.25}
## The length of the cape, and half the thickness of the swimming ring (outwards, up).
const HEM := 0.60
const TUBE := Vector2(0.120, 0.120)

## The first letters of the parts that are bent, and how far from the pole the middles of the parts of Each... are.
const KINDS: Array[String] = ["Fold", "Lean", "Skin", "Strap", "SwayEnd", "SwayHang", "Hang", "Each", "Ring", "SwayCape"]
const EACH := 0.034

static var _fits: Dictionary = {}
static var _measured: Dictionary[String, Body] = {}
## species/id -> name of the part -> [mesh, place]
static var _bent: Dictionary[String, Dictionary] = {}
static var _bare: Dictionary[String, Mesh] = {}


## The measured body of one species.
class Body:
	var ring: PackedFloat32Array
	var skin: PackedFloat32Array
	var low: float
	var high: float
	## How much bigger than Kaniek: necks, the length of hanging things, backs.
	var neck: float
	var long: float
	var back: float
	## The middle of a swimming ring: how high it is, how far from the axis it lies on the skin (AROUND angles), its size.
	var waist: float
	var girth: PackedFloat32Array
	var round: float

	func _init(data: Dictionary, slot: String, tall: float) -> void:
		for x: float in data.get(slot, data.neck):
			ring.append(x / 1000.0)
		var bytes := Marshalls.base64_to_raw(data.get(slot + "_skin", data.get("back_skin", data.neck_skin) if slot == "cape" else data.neck_skin))
		for i in range(0, bytes.size(), 2):
			skin.append(bytes.decode_u16(i) / 1000.0)
		low = data.low
		high = data.high
		var wide := 0.0
		for i in AROUND:
			wide += ring[i * 2] / AROUND
		neck = clampf(0.35 + 0.65 * wide / 0.34, 0.7, 1.3)
		long = clampf(0.5 * neck + 0.5 * tall / 0.49, 0.7, 1.4)
		var top := fold(PI)
		back = clampf(minf((top.y + 0.42 * tall) / 0.645, reach(PI, top.y - 0.3) / 0.42), 0.6, 1.25)
		_measure_waist(-0.22 * tall)

	func _measure_waist(y: float) -> void:
		waist = y
		var skin_at := PackedFloat32Array()
		for i in AROUND:
			var a := i * TAU / AROUND
			skin_at.append(maxf(reach(a, y), maxf(reach(a, y - 0.05), reach(a, y + 0.05))))
		girth = skin_at.duplicate()
		for turn in 6:  # an even ring, whatever sticks out
			var last := girth.duplicate()
			for i in AROUND:
				girth[i] = last[i] * 0.5 + (last[i - 1] + last[(i + 1) % AROUND]) * 0.25
		var more := 0.0
		var mean := 0.0
		for i in AROUND:
			more = maxf(more, skin_at[i] - girth[i])
			mean += girth[i] / AROUND
		for i in AROUND:
			girth[i] += more * 0.5
		round = clampf(mean / 0.43, 0.7, 1.25)

	## How far the swimming ring lies on the skin at an angle.
	func belt(a: float) -> float:
		var at := fposmod(a / TAU, 1.0) * AROUND
		return lerpf(girth[int(at) % AROUND], girth[(int(at) + 1) % AROUND], at - floorf(at))

	## Hanging cloth at the height y: never closer than anything above it, and over a swimming ring (ring = the body as the ring sees it).
	func drape(a: float, y: float, ring: Body) -> float:
		var top := fold(a)
		var out := top.x
		for shake: float in [-0.2, 0.0, 0.2]:
			for i in range(1, 6):
				out = maxf(out, reach(a + shake, lerpf(top.y, y, i / 5.0)) - absf(shake) * 0.05)
		if ring:
			var high := ring.waist + TUBE.y * ring.round
			out = maxf(out, lerpf(out, ring.belt(a) + 2.0 * TUBE.x * ring.round + 0.03, smoothstep(high + 0.24, high - 0.06 * ring.round, y)))
		return out

	## The fold under the head at an angle: how far from the axis, and the height.
	func fold(a: float) -> Vector2:
		var at := fposmod(a / TAU, 1.0) * AROUND
		var i := int(at) % AROUND
		var k := (i + 1) % AROUND
		return Vector2(ring[i * 2], ring[i * 2 + 1]).lerp(Vector2(ring[k * 2], ring[k * 2 + 1]), at - floorf(at))

	func reach(a: float, y: float) -> float:
		var at := fposmod(a / TAU, 1.0) * AROUND
		var i := int(at) % AROUND
		var k := (i + 1) % AROUND
		var row := clampf((y - low) / (high - low), 0.0, 1.0) * (ROWS - 1)
		var j := mini(int(row), ROWS - 2) * AROUND
		at -= floorf(at)
		row -= j / float(AROUND)
		return lerpf(lerpf(skin[j + i], skin[j + k], at), lerpf(skin[j + AROUND + i], skin[j + AROUND + k], at), row)

	## How much the chest comes forward for every metre down from the fold.
	func lean(a: float) -> float:
		var at := fold(a)
		return clampf((reach(a, at.y - 0.13) - at.x) / 0.13, 0.0, 1.0)


static func fits(species: String, id: String) -> bool:
	return Penguin.SHAPES.has(species) and not id in NEVER.get(species, []) and ResourceLoader.exists("res://assets/models/wear/%s.glb" % id)


## Puts the model on the penguin: returns the node, already a child of a part of the penguin.
static func put(who: Penguin, id: String) -> Node3D:
	var cloth := Wear.model(id)
	var parts := _bend_all(who.species, id, cloth, id == "cape" and who.clothes.has("donut"))
	for part: MeshInstance3D in cloth.find_children("*", "MeshInstance3D", true, false):
		if parts.has(part.name):
			part.mesh = parts[part.name][0]
			part.transform = parts[part.name][1]
	if parts.has("place"):
		for part: Node3D in cloth.find_children("*", "Node3D", true, false):
			if part.get_parent() == cloth and not parts.has(part.name):
				part.transform = parts.place * part.transform
	var life := WearLife.new()
	life.who = who
	life.id = id
	cloth.add_child(life)
	who.part("Body").add_child(cloth)
	undress(who, who.clothes.keys() + [id])
	return cloth


## Takes off what the penguin wears itself where these things are, and puts the rest back on.
static func undress(who: Penguin, ids: Array) -> void:
	_make_room(who, "donut" in ids)
	if not OWN.has(who.species):
		return
	var body := who.part("Body") as MeshInstance3D
	var off: Array = []
	var still: Array = []
	var bare := ""
	for slot: String in OWN[who.species]:
		var on := ids.any(func(id: String) -> bool: return slot in slots(id))
		var mine := own(who.species, slot)
		off += mine.get("nodes", []) if on else []
		still += mine.get("still", []) if on else []
		if on and mine.has("cloth"):
			bare += slot
	if not body.has_meta("own"):
		body.set_meta("own", body.mesh)
	if bare == "":
		body.mesh = body.get_meta("own")
	else:
		var key := who.species + bare
		if not _bare.has(key):
			var mesh: Mesh = body.get_meta("own")
			for slot: String in OWN[who.species]:
				if bare.contains(slot):
					mesh = without(mesh, own(who.species, slot).cloth, own(who.species, slot).get("behind", 0.0))
			_bare[key] = mesh
		body.mesh = _bare[key]
	for slot: String in OWN[who.species]:
		for what: String in own(who.species, slot).get("nodes", []):
			(body.find_child(what, true, false) as Node3D).visible = not what in off
		for what: String in own(who.species, slot).get("still", []):
			_swing(who, body.find_child(what, true, false) as Node3D, not what in still)


## A swimming ring: the wings rest on it and a cape hangs over it.
static func _make_room(who: Penguin, ring: bool) -> void:
	if who.has_meta("wings") == ring:
		return
	if ring:
		who.set_meta("wings", who._wing_rest.duplicate())
		var body := _body(who.species, "belly")
		for i in 2:
			var side := -1.0 if i == 0 else 1.0
			var rest := who._wing_rest[i]
			var shoulder := rest.origin - who._body_at
			var wing := who._wing[i] as MeshInstance3D
			var tip := rest.basis * (wing.mesh.get_aabb().get_center() if wing else Vector3.DOWN)
			var to := Vector2(body.belt(side * PI / 2) + (TUBE.x - 0.02) * body.round - absf(shoulder.x), shoulder.y - body.waist)
			var free := atan2(to.x, to.y) + asin(clampf(((TUBE.x + TUBE.y) / 2.0 * body.round + 0.03) / to.length(), 0.0, 0.95))
			var turn := clampf(free - atan2(absf(tip.x), -tip.y), 0.0, 0.9)
			who._wing_rest[i] = Transform3D(Basis(Vector3.BACK, side * turn) * rest.basis, rest.origin)
	else:
		who._wing_rest.assign(who.get_meta("wings"))
		who.remove_meta("wings")
	if who.clothes.has("cape"):
		var cape: Node3D = who.clothes["cape"]
		var cloth := cape.find_child("SwayCape", true, false) as MeshInstance3D
		var fresh := Wear.model("cape")
		cloth.mesh = _bend_all(who.species, "cape", fresh, ring)["SwayCape"][0]
		fresh.free()


## A dangling part swings again or hangs still.
static func _swing(who: Penguin, node: Node3D, on: bool) -> void:
	if on and node.has_meta("sway"):
		who._sways.append(node.get_meta("sway"))
		node.remove_meta("sway")
	elif not on and not node.has_meta("sway"):
		for sway in who._sways:
			if sway.node == node:
				node.set_meta("sway", sway)
				node.transform = sway._rest
		who._sways.erase(node.get_meta("sway"))


# --- bending the models onto a body ---

static func _body(species: String, slot: String) -> Body:
	var key := species + slot
	if not _measured.has(key):
		if _fits.is_empty():
			_fits = JSON.parse_string(FileAccess.get_file_as_string(FIT))
		_measured[key] = Body.new(_fits[species], slot, Penguin.SHAPES[species]["body"].y)
	return _measured[key]


## ring = over a swimming ring.
static func _bend_all(species: String, id: String, cloth: Node3D, ring := false) -> Dictionary:
	ring = ring or species in LOOSE  # he has one of his own
	var key := species + "/" + id + ("+" if ring else "")
	if _bent.has(key):
		return _bent[key]
	var slot: String = Catalog.THINGS[id].slot
	var body := _body(species, slots(id)[0])
	var fix: Dictionary = FIX.get(species, {}).get(slot, {}).merged(FIX.get(species, {}).get(id, {}), true)
	var size: float = (body.back if slot == "back" and id != "cape" else body.round if slot == "belly" else body.neck) * float(fix.get("size", 1.0)) * float(SIZE.get(id, 1.0))
	var out: float = fix.get("out", 0.0)
	var up: float = fix.get("up", 0.0)
	var low := 0.0
	var belly := _body(species, "belly") if ring else null
	var parts := {}
	if BELOW.has(id):
		var y: float = body.fold(PI).y - BELOW[id] * size + up
		var above := body.reach(PI, y + 0.15 * size)
		var below := body.reach(PI, y - 0.15 * size)
		var tilt := clampf((below - above) / (0.3 * size), -0.1, 0.45)
		var far := maxf(body.reach(PI, y), (above + below) / 2.0) + out
		parts["place"] = Transform3D(Basis(Vector3.RIGHT, atan(tilt)).scaled(Vector3.ONE * size), Vector3(0, y, -far))
		low = y - 0.17 * size
	for part: MeshInstance3D in cloth.find_children("*", "MeshInstance3D", true, false):
		for i in part.mesh.get_surface_count():
			var look := part.mesh.surface_get_material(i) as StandardMaterial3D
			look.vertex_color_use_as_albedo = look.resource_name in ["paint", "gauze"]
		var kind := ""
		for start: String in KINDS:
			if part.name.begins_with(start):
				kind = start
		if kind == "":
			continue
		var bend := func(p: Vector3) -> Transform3D:
			return _on_body(body, kind, p, size, out, up, low, belly)
		if kind.ends_with("Hang"):
			parts[part.name] = [part.mesh, _hanging(body, bend.call(part.position), part.mesh.get_aabb().position.y * size, size)]
			continue
		var at: Vector3 = bend.call(part.position).origin if part.position != Vector3.ZERO else Vector3.ZERO
		var mesh := ArrayMesh.new()
		for i in part.mesh.get_surface_count():
			var arrays := part.mesh.surface_get_arrays(i)
			var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
			var normals: PackedVector3Array = arrays[Mesh.ARRAY_NORMAL]
			var middles: PackedVector2Array = arrays[Mesh.ARRAY_TEX_UV]
			for k in points.size():
				var there: Transform3D
				if kind == "Each":
					var a := (middles[k].x - 0.5) * TAU
					var middle := Vector3(sin(a) * (POLE + EACH), 0.5 - middles[k].y, cos(a) * (POLE + EACH))
					there = bend.call(middle)
					there.origin += there.basis * (points[k] - middle) * _wide(body)
				else:
					there = bend.call(points[k] + part.position)
				points[k] = there.origin - at
				normals[k] = (there.basis * normals[k]).normalized()
			arrays[Mesh.ARRAY_VERTEX] = points
			arrays[Mesh.ARRAY_NORMAL] = normals
			mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
			mesh.surface_set_material(i, part.mesh.surface_get_material(i))
		parts[part.name] = [mesh, Transform3D(Basis.IDENTITY, at)]
	_bent[key] = parts
	return parts


## A stiff thing on a string: turned like the skin below it, and nowhere deeper than the skin. long = how far down it goes (< 0).
static func _hanging(body: Body, at: Transform3D, long: float, size: float) -> Transform3D:
	var from := at.origin
	var far := Vector2(from.x, from.z).length()
	var gap := far - maxf(body.fold(0.0).x if from.y >= body.fold(0.0).y else 0.0, body.reach(0.0, from.y))
	var slope := clampf((body.reach(0.0, from.y + long) + gap - far) / absf(long), -0.15, 0.8)
	var deep := 0.0
	for i in range(1, 5):
		deep = maxf(deep, body.reach(0.0, from.y + long * i / 4.0) + gap - far - slope * absf(long) * i / 4.0)
	return Transform3D(Basis(Vector3.RIGHT, -atan(slope)).scaled(Vector3.ONE * size), from + Vector3(0, 0, deep))


## How much wider than the model the neck really is: beads grow with it, so that they still touch.
static func _wide(body: Body) -> float:
	var out := 0.0
	for i in AROUND:
		out += body.ring[i * 2] / AROUND
	return clampf((out + EACH) / (POLE + EACH), 0.6, 1.35)


## Where a point of the round model goes on this body, and how the skin leans there.
static func _on_body(body: Body, kind: String, p: Vector3, size: float, out: float, up: float, low: float, ring: Body) -> Transform3D:
	var a := atan2(p.x, p.z)
	var thick := (Vector2(p.x, p.z).length() - POLE) * size + out
	var fold := body.fold(a)
	fold.y += up
	var lean := 0.0
	var at := fold
	match kind:
		"Fold":
			at.y += p.y * size
		"Lean":
			lean = body.lean(a)
			at += Vector2(-lean, 1.0).normalized() * p.y * size
		"Ring":
			at = Vector2(body.belt(a), body.waist + up + p.y * size)
		"SwayCape":
			var back := body.fold(PI).y + up
			at.y = lerpf(fold.y, minf(fold.y, back) + p.y / HEM * (back - body.low), smoothstep(0.0, 0.12, -p.y))
			at.x = body.drape(a, at.y, ring)
		"Skin", "SwayEnd", "SwayHang", "Hang", "Each":
			if p.y > 0.0:
				lean = body.lean(a) * 0.5
				at += Vector2(-lean, 1.0).normalized() * p.y * size
			else:
				at.y += p.y * body.long
				at.x = maxf(fold.x, body.reach(a, at.y))
				lean = clampf((maxf(fold.x, body.reach(a, at.y - 0.03)) - maxf(fold.x, body.reach(a, at.y + 0.03))) / 0.06, -0.5, 1.0)
		"Strap":
			at.y = lerpf(low, fold.y, p.y / HIGH)
			at.x = body.reach(a, at.y)
			lean = clampf((body.reach(a, at.y - 0.03) - body.reach(a, at.y + 0.03)) / 0.06, -0.5, 1.0)
	at += Vector2(1.0, lean).normalized() * thick
	return Transform3D(Basis(Vector3(cos(a), 0, -sin(a)), atan(-lean)), Vector3(sin(a) * at.x, at.y, cos(a) * at.x))
## No room at all: a beard over a bow tie, a swimming ring or a furry tail under the flames.
const NEVER: Dictionary[String, Array] = {"wizard": ["bowtie"], "diver": ["jetpack"], "husky": ["jetpack"], "viking": ["bowtie"], "vampire": ["bowtie"]}
## Their hood or helmet hangs over the fold: it counts as the head.
const HOODS: Array[String] = ["dino", "astronaut", "knight"]


## Where a thing needs room, the main place first.
static func slots(id: String) -> Array:
	return ["cape", "back", "neck"] if id == "cape" else [Catalog.THINGS[id].slot]


static func own(species: String, slot: String) -> Dictionary:
	return OWN.get(species, {}).get(slot, {})


## The body without some of its surfaces (only what sticks out behind, if behind is given).
static func without(mesh: Mesh, cloth: Array, behind := 0.0) -> Mesh:
	var out := ArrayMesh.new()
	for i in mesh.get_surface_count():
		var look := mesh.surface_get_material(i)
		var arrays := mesh.surface_get_arrays(i)
		if look.resource_name in cloth:
			if behind == 0.0:
				continue
			var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
			var index: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
			var kept := PackedInt32Array()
			for k in range(0, index.size(), 3):
				if maxf(points[index[k]].z, maxf(points[index[k + 1]].z, points[index[k + 2]].z)) > -behind:
					kept.append_array([index[k], index[k + 1], index[k + 2]])
			if kept.is_empty():
				continue
			arrays[Mesh.ARRAY_INDEX] = kept
		out.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
		out.surface_set_material(out.get_surface_count() - 1, look)
	return out


## Only the painted skin of a body or a head (its first surface), without clothes, hats and beaks.
static func skin_only(mesh: Mesh) -> Mesh:
	var out := ArrayMesh.new()
	out.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, mesh.surface_get_arrays(0))
	return out
