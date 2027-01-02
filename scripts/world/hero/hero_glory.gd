class_name HeroGlory
extends Node3D
## The city is proud of its hero (Catalog.HERO_GLORY): posters on the houses, a statue in the park that grows with every medal, fans with flags, fireworks and a
## great balloon. All of it looks like the hero one is right now.

const STATUE := Vector3(0, HeroCity.KERB, -28)
const BALLOON := Vector3(27, 44, -24)
const POSTER := Vector2(7.0, 9.6)
const POSTERS := 46
## The statue is of this from that medal on: dark and light side, how much it shines.
const STUFF: Array[Array] = [[5, Color("#8fa9d6"), Color("#ffffff"), 0.15], [10, Color("#7a3416"), Color("#eb9a58"), 0.8], [15, Color("#566480"), Color("#dde5f0"), 0.9], [20, Color("#b56a08"), Color("#ffdb52"), 1.0],
	[25, Color("#2f86d8"), Color("#aef4ff"), 1.3], [30, Color("#a03ab0"), Color("#ff9ae0"), 0.9]]
const TALL := 7.0

var view: HeroView
var city: HeroCity
var _rank := 1
var _hero := ""
var _species := ""
var _posters: MultiMeshInstance3D
var _paper: StandardMaterial3D
## Where posters hang; looking for the places takes a while, so one block is searched in every picture.
static var _spots: Array[Transform3D] = []
static var _searched := 0
static var _lumps: Dictionary[String, Mesh] = {}
var _statue: MeshInstance3D
var _column: MeshInstance3D
var _stone: ShaderMaterial
var _high := 0.0
var _balloon: Node3D
var _tied := false
var _flags: MultiMesh
var _time := 0.0
var _rockets: Array[Array] = []
var _heart := 0.0


static func has(what: String, rank: int) -> bool:
	return rank >= int(Catalog.HERO_GLORY[what])


## How tall the column under the statue is: it never stops growing, only slower and slower.
static func column(rank: int) -> float:
	var more := float(rank - int(Catalog.HERO_GLORY["statue"]))
	return 2.4 + 46.0 * more / (more + 45.0)


func build(from: HeroView, where: HeroCity) -> void:
	view = from
	city = where


func refresh(rank: int, hero: String, species: String) -> void:
	var same := hero == _hero and species == _species
	if same and rank == _rank:
		return
	_rank = rank
	_hero = hero
	_species = species
	if has("posters", rank):
		_hang()
	if has("statue", rank):
		_raise(same)
	if has("balloon", rank):
		_blow_up(same)
	if has("fans", rank) and _flags == null:
		_sew()


# --- posters ---

func _hang() -> void:
	if _paper == null:
		_paper = StandardMaterial3D.new()
		_paper.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		_paper.albedo_color = Color(0.93, 0.95, 1.0)
		var many := MultiMesh.new()
		many.transform_format = MultiMesh.TRANSFORM_3D
		var quad := QuadMesh.new()
		quad.size = POSTER
		many.mesh = quad
		many.instance_count = POSTERS
		for k in _spots.size():  # found in an earlier game
			many.set_instance_transform(k, _spots[k])
		many.visible_instance_count = _spots.size()
		_posters = MultiMeshInstance3D.new()
		_posters.multimesh = many
		_posters.material_override = _paper
		_posters.custom_aabb = AABB(Vector3(-320, 0, -320), Vector3(640, 60, 640))
		_posters.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(_posters)
	_paper.albedo_texture = load("res://assets/ui/hero_poster_%s.png" % _hero)


## A flat piece of wall towards the street in that block where a poster fits; nothing = null.
static func spot(where: HeroCity, block: int) -> Variant:
	var i := block % HeroCity.SIDE
	var j := block / HeroCity.SIDE
	if HeroCity.letter(i, j) in ["P", "q"]:
		return null
	var middle := HeroCity.middle(i, j)
	for side in 4:
		var out := Vector3(0, 0, 1).rotated(Vector3.UP, PI / 2.0 * ((side + i + j) % 4)).round()
		var along := Vector3(out.z, 0, -out.x)
		for shift: float in [0.0, -9.0, 9.0]:
			for high: float in [27.0, 20.0, 15.0]:
				var at := _wall(where, middle + along * shift, out, along, high)
				if at != Vector3.INF:
					return Transform3D(Basis.looking_at(-out, Vector3.UP), at + out * 0.35)
	return null


static func _wall(where: HeroCity, middle: Vector3, out_: Vector3, along: Vector3, high: float) -> Vector3:
	var far := -1.0
	for x: float in [0.0, -1.0, 1.0]:
		for y: float in [0.0, -1.0, 1.0]:
			var from := middle + out_ * 27.0 + along * x * POSTER.x * 0.5 + Vector3.UP * (high + y * POSTER.y * 0.5)
			var hit := where.ray(from, from - out_ * 24.0)
			if hit.is_empty() or far >= 0.0 and absf(float(hit[0]) - far) > 0.004:
				return Vector3.INF
			far = float(hit[0])
	return middle + out_ * (27.0 - 24.0 * far) + Vector3.UP * high


# --- the statue ---

func _raise(same: bool) -> void:
	if not same or _statue == null:
		if is_instance_valid(_statue):
			_statue.queue_free()
		_statue = _likeness()
		_statue.scale = Vector3.ONE * TALL
		_statue.visibility_range_end = 260.0
		add_child(_statue)
	if _stone == null:
		_stone = ShaderMaterial.new()
		_stone.shader = load("res://assets/shaders/hero_statue.gdshader")
	var stuff: Array = STUFF[0]
	for one in STUFF:
		if _rank >= int(one[0]):
			stuff = one
	_stone.set_shader_parameter("dark", stuff[1])
	_stone.set_shader_parameter("light", stuff[2])
	_stone.set_shader_parameter("shine", stuff[3])
	_stone.set_shader_parameter("rainbow", 1.0 if _rank >= 30 else 0.0)
	_statue.material_override = _stone
	var high := column(_rank)
	_statue.position = STATUE + Vector3(0, high, 0)
	if high > _high:
		_high = high
		city.stand(STATUE, 3.0, high)
		city.stand(STATUE + Vector3(0, high, 0), TALL * 0.30, TALL * 0.9)
		if is_instance_valid(_column):
			_column.queue_free()
		_column = MeshInstance3D.new()
		_column.mesh = _drums(high)
		_column.position = STATUE
		add_child(_column)


## White drums with a blue edge, one for every medal, each fifth one of gold.
func _drums(high: float) -> Mesh:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	var n := maxi(1, _rank - int(Catalog.HERO_GLORY["statue"]) + 1)
	var shown := mini(n, 40)
	var each := (high - 1.0) / shown
	_drum(tool, 3.9, 0.0, 0.5, Color("#8fa3bd"))
	_drum(tool, 3.3, 0.5, 1.0, Color("#c4d2e3"))
	for k in shown:
		var gold := (k + 1) % 5 == 0
		_drum(tool, 2.5, 1.0 + each * k, 1.0 + each * (k + 0.86), Color("#ffce4a") if gold else Color("#e6eef8"))
		_drum(tool, 2.66, 1.0 + each * (k + 0.86), 1.0 + each * (k + 1), Color("#e0a023") if gold else Color("#6f8fb8"))
	var mesh := tool.commit()
	var look := StandardMaterial3D.new()
	look.vertex_color_use_as_albedo = true
	look.roughness = 0.7
	mesh.surface_set_material(0, look)
	return mesh


static func _drum(tool: SurfaceTool, r: float, low: float, high: float, color: Color) -> void:
	tool.set_color(color)
	for k in 20:
		var a := Vector3(sin(k * TAU / 20), 0, cos(k * TAU / 20))
		var b := Vector3(sin((k + 1) * TAU / 20), 0, cos((k + 1) * TAU / 20))
		var up := Vector3.UP
		for one: Array in [[a * r + up * low, a], [a * r + up * high, a], [b * r + up * high, b], [a * r + up * low, a], [b * r + up * high, b], [b * r + up * low, b],
				[a * r + up * high, up], [up * high, up], [b * r + up * high, up]]:
			tool.set_normal(one[1])
			tool.add_vertex(one[0])


## The hero in the suit, as one lump for the statue and the balloon; made once for every suit.
func _likeness() -> MeshInstance3D:
	var key := _species + " " + _hero
	var out := MeshInstance3D.new()
	if not _lumps.has(key):
		var who := Penguin.new()
		who.species = _species
		who.playful = false
		who.snow = 0
		add_child(who)
		HeroSuit.wear(who, _hero)
		who.wings = 0.9
		(who.part("WingR") as Node3D).rotation.z += 1.0
		(who.part("WingL") as Node3D).rotation.z -= 0.35
		var lump := HeroStill.bake(who)
		_lumps[key] = lump.mesh
		lump.free()
		who.queue_free()
	out.mesh = _lumps[key]
	return out


# --- the balloon ---

func _blow_up(same: bool) -> void:
	if same and is_instance_valid(_balloon):
		return
	if is_instance_valid(_balloon):
		_balloon.queue_free()
	_balloon = Node3D.new()
	_balloon.position = BALLOON
	add_child(_balloon)
	var body := _likeness()
	body.scale = Vector3(14.5, 13.0, 14.5)
	_balloon.add_child(body)
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	for k in 4:
		var turn := TAU * k / 4.0 + 0.4
		var from := Vector3(sin(turn) * 2.6, 1.2, cos(turn) * 2.6)
		var to := Vector3(sin(turn) * 1.0, -BALLOON.y + 0.3, cos(turn) * 1.0)
		for side: Vector3 in [Vector3(0.09, 0, 0), Vector3(0, 0, 0.09)]:
			for p: Vector3 in [from - side, from + side, to + side, from - side, to + side, to - side]:
				tool.set_color(Color("#e2483d"))
				tool.add_vertex(p)
	var ropes := MeshInstance3D.new()
	ropes.mesh = tool.commit()
	ropes.material_override = _flat()
	ropes.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_balloon.add_child(ropes)
	if not _tied:  # soft as a trampoline
		_tied = true
		city.stand(BALLOON, 4.4, 13.0)
		city.trampolines.append(BALLOON + Vector3(0, 13.0, 0))


static func _flat() -> StandardMaterial3D:
	var look := StandardMaterial3D.new()
	look.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	look.vertex_color_use_as_albedo = true
	look.cull_mode = BaseMaterial3D.CULL_DISABLED
	return look


# --- fans ---

func _sew() -> void:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	for one: Array in [[Vector3(-0.025, 0.5, 0), Vector3(0.025, 0.5, 0), Vector3(0.025, 1.95, 0), Color(0.45, 0.36, 0.3)], [Vector3(-0.025, 0.5, 0), Vector3(0.025, 1.95, 0), Vector3(-0.025, 1.95, 0), Color(0.45, 0.36, 0.3)],
			[Vector3(0.02, 1.95, 0), Vector3(0.02, 1.35, 0), Vector3(0.95, 1.65, 0), Color.WHITE]]:
		tool.set_color(one[3])
		for k in 3:
			tool.add_vertex(one[k])
	_flags = MultiMesh.new()
	_flags.transform_format = MultiMesh.TRANSFORM_3D
	_flags.use_colors = true
	_flags.mesh = tool.commit()
	_flags.instance_count = 24
	_flags.visible_instance_count = 0
	var node := MultiMeshInstance3D.new()
	node.multimesh = _flags
	node.material_override = _flat()
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.custom_aabb = AABB(Vector3(-400, -5, -400), Vector3(800, 60, 800))
	add_child(node)


## Passers-by: [place, turn, joy 0..1]. All of them wave a flag, those close by jump and send hearts.
func cheer(delta: float, people: Array[Array]) -> void:
	if _flags == null:
		return
	var n := 0
	_heart = maxf(0.0, _heart - delta)
	var colors: Array[Color] = [HeroBook.HEROES[_hero].color, Color("#ffce3a"), (HeroBook.HEROES[_hero].color as Color).lightened(0.35)]
	for one in people:
		if n >= _flags.instance_count:
			break
		var joy: float = one[2]
		var turn: float = one[1]
		var wag := sin(_time * (5.0 + 5.0 * joy) + n * 1.7) * (0.25 + 0.4 * joy)
		_flags.set_instance_transform(n, Transform3D(Basis(Vector3.UP, turn) * Basis(Vector3.BACK, wag), (one[0] as Vector3) + Vector3(cos(turn), 0, -sin(turn)) * 0.42))
		_flags.set_instance_color(n, colors[n % colors.size()])
		n += 1
		if joy > 0.7 and _heart <= 0.0:
			_heart = randf_range(0.5, 1.0)
			view.folk.heart((one[0] as Vector3) + Vector3(0, 1.3, 0))
	_flags.visible_instance_count = n


# --- fireworks ---

## Over the houses round that place.
func celebrate(at: Vector3, front: Vector3, many := 5) -> void:
	if not has("fireworks", _rank):
		return
	for k in many:
		var side := front.cross(Vector3.UP) * (7.0 + 4.0 * (k % 3)) * (1.0 if k % 2 == 0 else -1.0)
		_rockets.append([0.15 + 0.32 * k, at + front * (20.0 + 5.0 * (k % 3)) + side + Vector3(0, 12.0 + 4.0 * ((k * 2) % 3), 0), k])


## A firework burst here: {at, color}; the scene makes the noise.
signal burst(at: Vector3, color: int)


func step(delta: float) -> void:
	_time += delta
	if _posters and _spots.size() < POSTERS and _searched < HeroCity.SIDE * HeroCity.SIDE:
		var place: Variant = spot(city, (_searched * 37 + 44) % (HeroCity.SIDE * HeroCity.SIDE))
		_searched += 1
		if place != null:
			_posters.multimesh.set_instance_transform(_spots.size(), place)
			_spots.append(place)
			_posters.multimesh.visible_instance_count = _spots.size()
	for one: Array in _rockets.duplicate():
		one[0] -= delta
		if float(one[0]) <= 0.0:
			_rockets.erase(one)
			burst.emit(one[1], one[2])
	if is_instance_valid(_balloon):
		_balloon.rotation = Vector3(0.05 * sin(_time * 0.7), 0.25 * sin(_time * 0.23), 0.06 * sin(_time * 0.9))
