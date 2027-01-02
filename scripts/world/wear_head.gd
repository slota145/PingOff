class_name WearHead
extends RefCounted
## Clothes for faces and heads. The models (tools/blender/wear_head.py) are made for the head of Kaniek. Face things are bent to the eyes and
## the skin of every other head: the UV of a point says what it is fixed to (x: the left eye 0 .. the right eye 1, y: the eyes 0 .. the skin 1).
## Things on the head are placed and scaled. What a penguin wears of its own (a hat, a crown) and is in the way disappears for that time.

const MODEL := "res://assets/models/wear/%s.glb"
const DEPTH := 0.92
const PEAR := 0.08
## Kaniek: radius and fullness of the head, the eye: its place, angle from the front and size.
const HEAD := 0.40
const FULL := 0.92
const EYE := Vector3(0.1848, 0.0525, 0.3112)
const EYE_ANGLE := 0.50
const EYE_SIZE := 0.072
## Where things rest on the head of Kaniek: height, turned to the side, turned forward (round the middle of the head).
const SEATS: Dictionary[String, Vector3] = {
	"partyhat": Vector3(0.305, 0.10, 0.0),
	"tophat": Vector3(0.290, 0.0, -0.08),
	"flowercrown": Vector3(0.0, 0.0, 0.0),
	"headphones": Vector3(0.0, 0.0, 0.0),
	# wear_head_2.py: made round the middle of the head
	"cowboy": Vector3(0.0, 0.05, -0.12), "sunhat": Vector3(0.0, -0.04, -0.14), "sailor": Vector3(0.0, 0.07, -0.08),
	"icecrown": Vector3(0.0, 0.0, -0.06), "bughelmet": Vector3.ZERO, "bubble": Vector3.ZERO,
	"bolthelmet": Vector3.ZERO, "puffhood": Vector3.ZERO, "robohelmet": Vector3.ZERO, "nighthood": Vector3.ZERO, "magiccap": Vector3(0.0, 0.0, -0.06),
	"viking": Vector3.ZERO, "knight": Vector3.ZERO, "hardhat": Vector3(0.0, 0.0, -0.06),
	# wear_head_3.py: too
	"bunny": Vector3.ZERO, "cat": Vector3.ZERO, "antlers": Vector3.ZERO, "unicorn": Vector3.ZERO, "bee": Vector3.ZERO, "earmuffs": Vector3.ZERO,
	"frog": Vector3.ZERO, "bobble": Vector3(0.0, -0.05, -0.04), "icecream": Vector3.ZERO, "umbrella": Vector3(0.0, 0.0, -0.10),
}
## Hats that cover the whole top of a head and what grows there, on every penguin, and more on some of them (COVERED, if even the tuft goes).
const COVERS: Dictionary[String, Array] = {
	"cowboy": ["tuft", "crest", "horn", "groove"], "sunhat": ["tuft", "crest", "horn", "groove"], "sailor": ["tuft", "crest", "horn", "groove"],
	"viking": ["tuft", "crest", "horn", "groove"], "knight": ["tuft", "crest", "horn", "groove"], "hardhat": ["tuft", "crest", "horn", "groove"],
	"frog": ["tuft", "crest", "horn", "groove"], "bobble": ["tuft", "crest", "horn", "groove"], "icecream": ["tuft", "crest", "horn", "groove"],
	# headbands and a ring: only what stands up in their place
	"icecrown": ["tuft", "crest", "horn", "groove"],
	"bughelmet": ["tuft", "crest", "horn", "groove", "ear", "ear_hair"], "bubble": ["crest", "horn", "groove", "ear", "ear_hair"],
	"bolthelmet": ["tuft", "crest", "horn", "groove", "ear", "ear_hair"], "puffhood": ["tuft", "crest", "horn", "groove", "ear", "ear_hair"], "robohelmet": ["tuft", "crest", "horn", "groove", "ear", "ear_hair"],
	"nighthood": ["tuft", "crest", "horn", "groove", "ear", "ear_hair"], "magiccap": ["tuft", "crest", "horn", "groove"],
	"bunny": ["crest", "horn", "groove", "ear", "ear_hair"], "cat": ["crest", "horn", "groove", "ear", "ear_hair"], "antlers": ["crest", "horn", "groove", "ear", "ear_hair"],
	"unicorn": ["crest", "horn", "groove", "ear", "ear_hair"], "bee": ["crest", "horn", "groove"], "earmuffs": ["crest", "horn", "groove"], "umbrella": ["crest", "horn", "groove", "ear", "ear_hair"],
}
## What comes to the antlers of Daniel in his trick.
const ON_ANTLERS: Array[String] = ["Prop1356LampsA", "Prop2356LampsB", "Prop12356Wire", "Prop4Snow", "Prop6Birds"]
const COVERED: Dictionary[String, Array] = {"rockhopper": ["brow", "brow_shade"], "chick": ["cap"], "dino": ["eye", "shine"], "bottle": ["back"], "olek": ["back"], "husky": ["back", "ear", "ear_hair"],
	"daniel": ["leaf"] + ON_ANTLERS, "unicorn": ["mane", "ear", "ear_hair"], "krzychu": ["braid"],
	"waldek": ["tuft_light"],
	"catfish": ["ear", "ear_in", "ear_hair", "fin6"]}
## How far down the beak (0 the root .. 1 the tip), how high over its ridge and how far out.
const BEAK: Dictionary[String, Vector3] = {"clownnose": Vector3(0.22, 0.018, 0.0), "moustache": Vector3(0.55, -0.012, 0.0)}
## The bow lies on the skin: angle from the front, height, turn.
const BOW := Vector3(1.04, 0.318, -0.30)
## The penguin's own things that make room: materials of the head and separate parts, for all things of a slot or for one of them.
const OWN: Dictionary[String, Dictionary] = {
	"rockhopper": {"partyhat": ["crest"], "tophat": ["crest"], "headphones": ["crest"]},
	"adelie": {"partyhat": ["tuft"], "tophat": ["tuft"]},
	"rainbow": {"head": ["hawk"]},
	"ice": {"head": ["band", "ice"]},
	"beanie": {"head": ["hat", "cuff", "SwayPompom"]},
	"hawaii": {"face": ["frame", "glass", "glint"], "head": ["frame", "glass", "glint", "yellow", "bloom", "button"]},
	"pirate": {"face": ["patch"], "head": ["felt", "gold", "bone", "socket"]},
	"astronaut": {"head": ["SwayAntenna"]},
	"king": {"head": ["crown", "inside", "gold", "rim", "ruby", "sparkle", "sapphire", "emerald"]},
	"chef": {"head": ["cotton", "cotton_edge", "FlamePancake"]},
	"sleepy": {"head": ["cuff", "cap_white", "cap_blue", "SwayPompom"]},
	"rich": {"face": ["frame", "glass", "glint"], "head": ["frame", "glass", "glint"]},
	"firefighter": {"head": ["helmet", "helmet_dark", "gold", "gold_light"]},
	"ninja": {"goggles": ["red", "SwayBandL", "SwayBandR"], "mask": ["red", "SwayBandL", "SwayBandR"], "knight": ["red", "SwayBandL", "SwayBandR"]},
	"wizard": {"head": ["felt", "felt_dark", "gold", "SwayTip"]},
	"hero": {"face": ["mask", "opening", "SwayMaskL", "SwayMaskR"]},
	"dino": {"head": ["spikes"]},
	"diver": {"face": ["rubber", "glass", "glint", "strap", "snorkel", "hole", "stripe"], "head": ["rubber", "glass", "glint", "strap", "snorkel", "hole", "stripe"]},
	"husky": {"bunny": ["back"], "cat": ["back"], "antlers": ["back"], "unicorn": ["back"], "umbrella": ["back"]},
	"dragon": {"tophat": ["horn", "groove"], "headphones": ["horn", "groove"]},
	"gold": {"head": ["stem", "laurel"]},
	"lava": {"head": ["Flame"]},
	"robot": {"head": ["SwayAntenna"]},
	"watermelon": {"head": ["SwayStem"]},
	"bottle": {"head": ["cap", "hole", "cap_dark"]},
	"alchemist": {"face": ["leather", "brass_dark", "brass", "dark_glass", "glint"], "head": ["leather", "brass_dark", "brass", "dark_glass", "glint"]},
	"propeller": {"head": ["stripe", "cuff", "rod", "PropellerAxis"]},
	"daniel": {"face": ["frame"], "bunny": ["leaf"] + ON_ANTLERS, "cat": ["leaf"] + ON_ANTLERS, "antlers": ["leaf"] + ON_ANTLERS, "unicorn": ["leaf"] + ON_ANTLERS,
		"bee": ["leaf"] + ON_ANTLERS, "earmuffs": ["leaf"] + ON_ANTLERS, "umbrella": ["leaf"] + ON_ANTLERS, "knight": ["ear", "ear_hair"]},
	"krzychu": {"head": ["circlet", "gem"], "knight": ["ear", "ear_hair"], "headphones": ["ear", "ear_hair"], "earmuffs": ["ear", "ear_hair"]},
	"unicorn": {"tophat": ["horn", "mane"], "partyhat": ["horn", "mane"]},
	"angel": {"head": ["FlameHalo"]},
	"devil": {"partyhat": ["tuft"], "tophat": ["tuft", "horn"], "headphones": ["tuft", "horn"], "umbrella": ["tuft"]},
	"knight": {"head": ["steel", "steel_light", "FlapVisor", "SwayPlume"]},
	"vampire": {"partyhat": ["tuft"], "tophat": ["tuft"], "umbrella": ["tuft"]},
	"viking": {"head": ["steel", "steel_dark", "rivet", "horn", "horn_tip"]},
	"bee": {"head": ["SwayFeelerL", "SwayFeelerR"]},
	"waldek": {"partyhat": ["tuft", "tuft_light"], "tophat": ["tuft", "tuft_light"], "umbrella": ["tuft", "tuft_light"], "head": ["headband", "headband_dark"]},
	"tofina": {"partyhat": ["tuft"], "tophat": ["tuft"], "umbrella": ["tuft"]},
	"domka": {"head": ["bow", "bow_fold"]},
	"gocha": {"head": ["hair_top"]},
	"kacha": {"face": ["frame"], "head": ["hair_top"]},
	"fijap": {"head": ["foam", "foam_shade", "foam_bubble", "SwayBubbles"]},
	"banana": {"head": ["SwayStem"]},
	"catfish": {"bunny": ["ear", "ear_in", "ear_hair"], "cat": ["ear", "ear_in", "ear_hair"], "antlers": ["ear", "ear_in", "ear_hair"], "unicorn": ["ear", "ear_in", "ear_hair"], "umbrella": ["ear", "ear_in", "ear_hair"], "headphones": ["ear", "ear_in", "ear_hair"], "earmuffs": ["ear", "ear_in", "ear_hair"], "tophat": ["ear", "ear_in", "ear_hair"], "moustache": ["whisker"]},
}
## Corrections. For the face: lift, out, skin (metres), size (times), inside (the strap goes under a hood or
## hair, no loose ends). For the head: r (radius of what the hat rests on), up, front (metres), wide, tall, size (times), nod, roll. Inside the name of a thing: only for that one.
const FIT: Dictionary[String, Dictionary] = {
	"knight": {"inside": true},
	"astronaut": {"r": 0.46, "up": 0.03, "inside": true, "headphones": {"front": -0.045}},
	"dino": {"r": 0.37, "up": 0.04, "front": -0.03, "inside": true},
	"ola": {"r": 0.38, "up": 0.02, "skin": -0.03, "inside": true, "knight": {"r": 0.43, "up": 0.0}},
	"ninja": {"r": 0.385, "skin": 0.030},
	"olek": {"r": 0.365, "skin": 0.040},
	"husky": {"knight": {"up": 0.035}, "hardhat": {"size": 1.07}, "tophat": {"size": 0.80, "up": 0.025}, "clownnose": {"along": 0.5, "up": -0.05}, "moustache": {"up": -0.09, "size": 1.2, "along": 0.0}},
	"goofy": {"out": 0.02, "starglasses": {"out": 0.035}, "frog": {"nod": -0.13, "up": 0.012}, "bobble": {"nod": -0.13, "up": 0.012}},
	"firefighter": {"starglasses": {"size": 0.84, "lift": -0.015}, "heartglasses": {"size": 0.86, "lift": -0.015}, "goggles": {"size": 0.92, "lift": -0.006}},
	"wizard": {"starglasses": {"size": 0.88, "lift": -0.008}, "heartglasses": {"size": 0.92, "lift": -0.006}},
	"watermelon": {"knight": {"up": 0.06}},
	"krzychu": {"r": 0.395, "inside": true},
	"bottle": {"partyhat": {"up": 0.13}, "tophat": {"up": 0.13}, "headphones": {"tall": 1.13},
		"bunny": {"tall": 1.24}, "cat": {"tall": 1.24}, "antlers": {"tall": 1.24}, "unicorn": {"tall": 1.24}, "bee": {"tall": 1.24}, "earmuffs": {"tall": 1.20}, "umbrella": {"up": 0.13}},
	"waldek": {"flowercrown": {"size": 1.07}, "unicorn": {"tall": 1.22}, "cat": {"tall": 1.18}, "bunny": {"tall": 1.10}, "antlers": {"tall": 1.12}, "headphones": {"tall": 1.12}, "earmuffs": {"tall": 1.12}},
	"tofina": {"inside": true, "clownnose": {"along": 0.6, "up": -0.045}, "moustache": {"up": -0.055, "size": 1.1, "along": 0.2}},
	"pug": {"clownnose": {"along": 0.6, "up": -0.045}, "moustache": {"up": -0.06, "size": 1.1, "along": 0.2, "out": 0.02}},
	"gocha": {"r": 0.435, "up": 0.015, "inside": true},
	"kacha": {"r": 0.450, "up": 0.015, "inside": true},
	"banana": {"headphones": {"tall": 1.10}, "bunny": {"tall": 1.17}, "cat": {"tall": 1.17}, "antlers": {"tall": 1.17}, "unicorn": {"tall": 1.17}, "bee": {"tall": 1.17}, "earmuffs": {"tall": 1.13}},
}

## Meshes already bent, and heads without their hats.
static var _bent: Dictionary[String, Mesh] = {}
## The points of the upper beaks.
static var _beaks: Dictionary[String, PackedVector3Array] = {}


static func fits(species: String, id: String) -> bool:
	return not (species == "hero" and id == "mask") and ResourceLoader.exists(MODEL % id)  # he never takes his own off


## Puts the model on the penguin: returns the node, already a child of a part of the penguin.
static func put(who: Penguin, id: String) -> Node3D:
	var cloth := Wear.model(id)
	cloth.name = "Worn" + id.capitalize()
	if Wear.slot(id) == "face":
		_bend(who, id, cloth)
	else:
		cloth.transform = _seat(who.species, id)
	who.part("Head").add_child(cloth)
	settle(who, id)
	# taken off (and not gone together with the penguin): its own hat comes back
	cloth.tree_exiting.connect(func() -> void:
		if cloth.is_queued_for_deletion() and is_instance_valid(who) and not who.is_queued_for_deletion():
			settle(who))
	return cloth


## Hides what is in the way of the clothes it has on (and of one more), shows the rest.
static func settle(who: Penguin, more := "") -> void:
	var own: Dictionary = OWN.get(who.species, {})
	var hidden: Array[String] = []
	for id: String in who.clothes.keys() + ([more] if more else []):
		if COVERS.has(id):
			hidden.append_array(COVERS[id] + (COVERED.get(who.species, []) if "tuft" in COVERS[id] else []))
		hidden.append_array(own.get(id, []))
		if not BEAK.has(id):
			hidden.append_array(own.get(Wear.slot(id), []))
	var head := who.part("Head") as MeshInstance3D
	if not head.has_meta("own"):
		head.set_meta("own", head.mesh)
	head.mesh = _bare(who.species, head.get_meta("own"), hidden)
	for what: Array in own.values():
		for part: String in what:
			var node := head.get_node_or_null(part) as Node3D
			if node:
				if part.begins_with("Prop"):
					node.set_meta("off", part in hidden)  # (the penguin shows and hides it)
				else:
					node.visible = not part in hidden


## The head without the surfaces of these materials.
static func _bare(species: String, whole: ArrayMesh, hidden: Array[String]) -> ArrayMesh:
	var gone: Array[int] = []
	for i in range(whole.get_surface_count() - 1, -1, -1):
		if whole.surface_get_material(i).resource_name.get_slice("#", 0) in hidden:
			gone.append(i)
	if gone.is_empty():
		return whole
	var key := "%s %s" % [species, gone]
	if not _bent.has(key):
		var bare: ArrayMesh = whole.duplicate()
		for i in gone:
			bare.surface_remove(i)
		_bent[key] = bare
	return _bent[key]


# --- hats ---

static func _seat(species: String, id: String) -> Transform3D:
	var fit: Dictionary = FIT.get(species, {})
	var own: Dictionary = fit.get(id, {})
	var shape: Dictionary = Penguin.SHAPES[species]
	var radius: float = own.get("r", fit.get("r", shape["head"]))
	var size := radius / HEAD * float(own.get("size", 1.0))
	if id == "bow":
		var full: float = shape["head_full"]
		var at := func(angle: float, high: float) -> Vector3:
			var out := _radius(high * radius / HEAD, radius, full)
			return Vector3(sin(angle) * out, high * radius / HEAD, cos(angle) * out * DEPTH)
		var place: Vector3 = at.call(BOW.x, BOW.y)
		var out: Vector3 = (at.call(BOW.x, BOW.y + 0.02) - place).cross(place - at.call(BOW.x + 0.05, BOW.y)).normalized()
		var side := Vector3.UP.cross(out).normalized()
		return Transform3D(Basis(side, out.cross(side), out) * Basis(Vector3.BACK, BOW.z + float(own.get("roll", 0.0))) * Basis.from_scale(Vector3.ONE * size),
			place + out * (0.045 * size + float(own.get("up", fit.get("up", 0.0)))))
	var seat: Vector3 = SEATS[id]
	# a head like a barrel is wider where the hat rests
	var high := maxf(seat.x, 0.22)
	var wide := _radius(high * radius / HEAD, radius, shape["head_full"]) / (_radius(high, HEAD, FULL) * radius / HEAD)
	var turn := Basis.from_euler(Vector3(seat.z + float(own.get("nod", 0.0)), 0, seat.y + float(own.get("roll", 0.0))))
	var up := float(own.get("up", fit.get("up", 0.0)))
	return Transform3D(turn * Basis.from_scale(Vector3(size * wide * float(own.get("wide", 1.0)), size * float(own.get("tall", 1.0)), size * wide)),
		turn * Vector3(0, seat.x * radius / HEAD, 0) + Vector3(0, up, float(own.get("front", fit.get("front", 0.0)))))


## Of the head at a height over its middle.
static func _radius(high: float, radius: float, full: float) -> float:
	var t := acos(clampf(-high / (radius * 0.95), -0.999, 0.999))
	return radius * pow(sin(t), full) * (1.0 + PEAR * cos(t))


# --- glasses ---

static func _bend(who: Penguin, id: String, cloth: Node3D) -> void:
	var bend := Bend.new(who, id)
	for node: MeshInstance3D in cloth.find_children("*", "MeshInstance3D", true, false):
		if node.name.begins_with("Beak"):
			node.transform = _on_beak(who, id)
			continue
		if node.name.begins_with("SwayEye"):  # hangs from the frame round the eye
			node.transform = bend.eye(node.position)
			continue
		if node.name.begins_with("Sway"):  # hangs from its own point
			if FIT.get(who.species, {}).get("inside", false):
				node.free()
				continue
			node.transform = Transform3D(Basis.from_scale(Vector3.ONE * bend.size), bend.skin(node.position))
			continue
		var key := "%s %s %s" % [who.species, id, node.name]
		if not _bent.has(key):
			_bent[key] = bend.mesh(node.mesh)
		node.mesh = _bent[key]


## Where a thing lies on the upper beak and how big it is.
static func _on_beak(who: Penguin, id: String) -> Transform3D:
	var species := who.species
	if not _beaks.has(species):
		var whole: Mesh = who.part("Head").get_meta("own", (who.part("Head") as MeshInstance3D).mesh)
		for i in whole.get_surface_count():
			if whole.surface_get_material(i).resource_name.get_slice("#", 0) == ("nose" if species in ["husky", "tofina", "pug"] else "beak"):
				_beaks[species] = whole.surface_get_arrays(i)[Mesh.ARRAY_VERTEX]
	var points := _beaks[species]
	var box := AABB(points[0], Vector3.ZERO)
	for point in points:
		box = box.expand(point)
	var own: Dictionary = FIT.get(species, {}).get(id, {})
	var rest: Vector3 = BEAK[id]
	var far := lerpf(box.position.z + minf(0.06, box.size.z * 0.3), box.end.z, float(own.get("along", rest.x)))
	var top := -INF
	for point in points:  # the ridge of the beak there
		if absf(point.z - far) < 0.05 and absf(point.x) < box.size.x * 0.2:
			top = maxf(top, point.y)
	var eye := who.part("EyeR") as MeshInstance3D
	# as wide as the beak, but between the eyes
	var size := clampf(box.size.x / 0.25, 0.75, 1.15) * 0.95
	if id == "clownnose":
		size = minf(size * 1.2, (eye.position.x - eye.mesh.get_aabb().size.x * 0.40) / 0.078)
	size *= float(own.get("size", 1.0))
	return Transform3D(Basis.from_scale(Vector3.ONE * size), Vector3(0, top + rest.y * size + float(own.get("up", 0.0)), far + rest.z * size + float(own.get("out", 0.0))))


## How points on the face of Kaniek move to another face.
class Bend:
	var size: float
	var _radius: float
	var _full: float
	var _eye: Vector3
	var _angle: float
	var _lens: float
	var _out: float
	var _sides: Array[Transform3D] = []

	func _init(who: Penguin, id: String) -> void:
		var shape: Dictionary = Penguin.SHAPES[who.species]
		var fit: Dictionary = FIT.get(who.species, {})
		var own: Dictionary = fit.get(id, {})
		var eye := who.part("EyeR") as MeshInstance3D
		_radius = shape["head"]
		_full = shape["head_full"]
		size = _radius / HEAD
		_eye = eye.position + Vector3(0, own.get("lift", fit.get("lift", 0.0)), 0)
		_angle = atan2(_eye.x, _eye.z / DEPTH)
		_out = own.get("skin", fit.get("skin", 0.0))
		# as big as the eyes, but not lost on a big face
		_lens = maxf(eye.mesh.get_aabb().size.y / 3.2 / EYE_SIZE, sqrt(eye.mesh.get_aabb().size.y / 3.2 / EYE_SIZE * _eye.x / EYE.x)) * float(own.get("size", fit.get("size", 1.0)))
		for side: float in [-1.0, 1.0]:
			var out := Vector3(sin(_angle) * side, 0, cos(_angle)) * float(own.get("out", fit.get("out", 0.0)))
			_sides.append(Transform3D(Basis(Vector3.UP, _angle * side) * Basis.from_scale(Vector3.ONE * _lens), Vector3(_eye.x * side, _eye.y, _eye.z) + out)
				* Transform3D(Basis(Vector3.UP, EYE_ANGLE * side), Vector3(EYE.x * side, EYE.y, EYE.z)).affine_inverse())

	## A point fixed to the left (seen from the front: right) eye.
	func eye(at: Vector3) -> Transform3D:
		return Transform3D(Basis.from_scale(Vector3.ONE * _lens), _sides[1] * at)

	func mesh(what: Mesh) -> ArrayMesh:
		var made := ArrayMesh.new()
		for i in what.get_surface_count():
			var arrays := what.surface_get_arrays(i)
			var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
			var fixed: PackedVector2Array = arrays[Mesh.ARRAY_TEX_UV]
			var left := _sides[0] * points
			var right := _sides[1] * points
			for k in points.size():
				var hold := fixed[k]
				var at := left[k].lerp(right[k], hold.x)
				points[k] = at if hold.y < 0.001 else at.lerp(skin(points[k]), hold.y)
			arrays[Mesh.ARRAY_VERTEX] = points
			arrays[Mesh.ARRAY_TEX_UV] = null
			made.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
			made.surface_set_material(i, what.surface_get_material(i))
		return made

	## A point near the skin keeps its distance to it; near the eyes it moves with them.
	func skin(at: Vector3) -> Vector3:
		var angle := atan2(at.x, at.z / DEPTH)
		var out := Vector2(at.x, at.z / DEPTH).length() - WearHead._radius(at.y, HEAD, FULL)
		var turn := absf(angle)
		var back := smoothstep(0.85, 1.7, turn)
		var spread := _lens / size
		var inner := EYE_ANGLE - 0.32
		var warped := _angle + (turn - EYE_ANGLE) * spread
		if turn < inner:
			warped = turn / inner * maxf(0.02, _angle - 0.32 * spread)
		turn = lerpf(warped, turn, back)
		var high := lerpf(_eye.y + (at.y - EYE.y) * _lens, at.y * size + (_eye.y - EYE.y * size) * 0.7, back)
		var wide := WearHead._radius(high, _radius, _full) + out * size + _out * smoothstep(0.6, 1.2, turn)
		return Vector3(sin(turn) * signf(angle) * wide, high, cos(turn) * wide * DEPTH)
