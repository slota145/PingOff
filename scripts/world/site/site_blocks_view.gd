class_name SiteBlocksView
extends Node3D
## Draws all blocks (one MultiMesh for every kind), the crumbs that fly from them and the soft clouds of dust.

const ROOM := 80
## The bricks in the middle are the same in all new houses.
const BRICKS := 240
## So many blocks of the same place in the same new house.
const SAME := 6
const CRUMBS := 90
const CLOUDS := 60

var blocks: SiteBlocks
var _many: Dictionary[String, MultiMeshInstance3D] = {}
var _place: Dictionary[int, int] = {}
var _all := -1
var _crumbs: Array[Dictionary] = []
var _crumb_many: Array[MultiMeshInstance3D] = []
var _clouds: Array[Dictionary] = []
var _cloud_many: MultiMeshInstance3D
var _cloud_look: StandardMaterial3D
var _time := 0.0


func build(blocks_: SiteBlocks) -> void:
	blocks = blocks_
	for piece in SitePlans.models():
		var one := SiteModel.many(SiteModel.mesh(piece), BRICKS if piece == SitePlans.STUFF else ROOM, true)
		one.custom_aabb = AABB(Vector3(-34, -5, -28), Vector3(68, 40, 56))
		_many[piece] = one
		add_child(one)
	for mesh: Mesh in SiteModel.meshes("rubble").values():
		var one := SiteModel.many(mesh, CRUMBS, true)
		one.custom_aabb = AABB(Vector3(-34, -5, -28), Vector3(68, 40, 56))
		one.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		_crumb_many.append(one)
		add_child(one)
	var quad := QuadMesh.new()
	quad.size = Vector2(2, 2)
	var soft := GradientTexture2D.new()
	soft.fill = GradientTexture2D.FILL_RADIAL
	soft.fill_from = Vector2(0.5, 0.5)
	soft.fill_to = Vector2(1.0, 0.5)
	soft.width = 64
	soft.height = 64
	soft.gradient = Gradient.new()
	soft.gradient.offsets = PackedFloat32Array([0.0, 0.55, 1.0])
	soft.gradient.colors = PackedColorArray([Color(1, 1, 1, 0.9), Color(1, 1, 1, 0.6), Color(1, 1, 1, 0)])
	var look := StandardMaterial3D.new()
	look.albedo_texture = soft
	look.vertex_color_use_as_albedo = true
	look.vertex_color_is_srgb = true
	look.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	look.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	look.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED
	look.billboard_keep_scale = true
	quad.material = look
	_cloud_look = look
	_cloud_many = SiteModel.many(quad, CLOUDS, true)
	_cloud_many.custom_aabb = AABB(Vector3(-40, -5, -34), Vector3(80, 40, 68))
	_cloud_many.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_cloud_many)


## White dust would shine at night.
func dim(dark: float) -> void:
	_cloud_look.albedo_color = Color.WHITE.lerp(Color("#8f9bd0"), dark)


## The blocks of a new house are got ready before anybody knocks at it.
func prepare(id: String) -> void:
	var short := id.trim_prefix("t_")
	var some := SiteModel.meshes("c_" + short)
	for node in some:
		var piece := "c_%s/%s" % [short, node.trim_prefix("C_")]
		if not _many.has(piece):
			var one := SiteModel.many(some[node], SAME, true)
			one.custom_aabb = AABB(Vector3(-34, -5, -28), Vector3(68, 40, 56))
			_many[piece] = one
			add_child(one)


func frame(delta: float) -> void:
	_time += delta
	var sum := 0
	for block in blocks.all:
		if block.state != SiteBlocks.GONE and (block.state != SiteBlocks.STAND or not block.house.whole):
			sum += block.number * 7 + 1
	if sum != _all:
		_all = sum
		_sort()
	for block in blocks.all:
		if block.state == SiteBlocks.FALL or block.state == SiteBlocks.HELD or block.shiver > 0.0 or block.house == null:
			_put(block)
	_fly(delta)


## A house nobody has touched is drawn by SiteView.
static func _shown(block: SiteBlocks.Block) -> bool:
	return block.state != SiteBlocks.GONE and not (block.state == SiteBlocks.STAND and block.house.whole)


## Every block gets its place in the net of its kind.
func _sort() -> void:
	var count: Dictionary[String, int] = {}
	_place.clear()
	for block in blocks.all:
		if not _shown(block) or not _many.has(block.piece):
			continue
		var i: int = count.get(block.piece, 0)
		if i >= _many[block.piece].multimesh.instance_count:
			continue
		count[block.piece] = i + 1
		_place[block.number] = i
		_paint(block)
		_put(block)
	for piece in _many:
		_many[piece].multimesh.visible_instance_count = count.get(piece, 0)
		_many[piece].visible = count.has(piece)


## What has felt a knock looks battered.
func _paint(block: SiteBlocks.Block) -> void:
	if _place.has(block.number):
		_many[block.piece].multimesh.set_instance_color(_place[block.number], block.tint.darkened(minf(0.17 * block.hurt, 0.34)))


func knocked(block: SiteBlocks.Block) -> void:
	_paint(block)


func _put(block: SiteBlocks.Block) -> void:
	if not _place.has(block.number):
		return
	var basis := Basis(block.turn)
	var at := block.at
	if block.shiver > 0.0:
		at += Vector3(sin(_time * 70.0), 0, cos(_time * 61.0)) * 0.07 * block.shiver / 0.35
	if block.flat > 0.0:
		var out := 1.0 + 0.5 * block.flat
		var gone := clampf(5.0 - block.age, 0.0, 1.0)
		basis = Basis.from_scale(Vector3(out, 1.0 - 0.86 * block.flat, out) * gone) * basis
	_many[block.piece].multimesh.set_instance_transform(_place[block.number], Transform3D(basis, at))


# --- crumbs and dust ---

func crumbs(at: Vector3, many: int, color: Color, speed := 5.0, way := Vector3.ZERO) -> void:
	for i in many:
		if _crumbs.size() >= CRUMBS:
			_crumbs.pop_front()
		_crumbs.append({"at": at + Vector3(randf_range(-0.5, 0.5), randf_range(-0.4, 0.4), randf_range(-0.5, 0.5)), "move": way + Vector3(randf_range(-1, 1), randf_range(0.3, 1.4), randf_range(-1, 1)) * speed,
			"turn": Basis(Vector3(randf(), randf(), randf()).normalized(), randf() * TAU), "axis": Vector3(randf_range(-1, 1), randf_range(-1, 1), 0.3).normalized(), "life": randf_range(0.9, 1.7),
			"size": randf_range(0.6, 1.3), "color": color, "kind": randi() % _crumb_many.size()})


func dust(at: Vector3, many: int, size := 1.3, color := Color("#efe3d3"), spread := 1.4) -> void:
	for i in many:
		if _clouds.size() >= CLOUDS:
			_clouds.pop_front()
		var off := Vector3(randf_range(-1, 1), randf_range(0.0, 0.7), randf_range(-1, 1))
		_clouds.append({"at": at + off * spread, "move": off * 1.6 + Vector3(0, 0.7, 0), "size": size * randf_range(0.7, 1.3), "age": -randf() * 0.12, "time": randf_range(0.7, 1.3), "color": color})


## A wisp that is pulled from one place to another.
func whiff(from: Vector3, to: Vector3, color: Color) -> void:
	if _clouds.size() < CLOUDS - 12:
		_clouds.append({"at": from, "move": (to - from) * 3.0, "size": 0.32, "age": 0.0, "time": 0.45, "color": color})


## A wave of dust that runs over the ground.
func wave(at: Vector3, speed: float, many := 22) -> void:
	for i in many:
		if _clouds.size() >= CLOUDS:
			_clouds.pop_front()
		var out := Vector3(sin(i * TAU / many), 0.0, cos(i * TAU / many))
		_clouds.append({"at": at + out * 2.2, "move": out * speed * randf_range(0.85, 1.15) + Vector3(0, 0.5, 0), "size": randf_range(1.3, 1.9), "age": 0.0, "time": randf_range(0.8, 1.1), "color": Color("#f3e9dc")})


func _fly(delta: float) -> void:
	var count: Array[int] = []
	count.resize(_crumb_many.size())
	for i in range(_crumbs.size() - 1, -1, -1):
		var one := _crumbs[i]
		one.life -= delta
		if one.life <= 0.0:
			_crumbs.remove_at(i)
			continue
		one.move.y -= 17.0 * delta
		one.at += one.move * delta
		var floor_ := blocks.ground.height(Vector2(one.at.x, one.at.z)) + 0.1
		if one.at.y < floor_:
			one.at.y = floor_
			one.move = Vector3(one.move.x * 0.5, -one.move.y * 0.35, one.move.z * 0.5)
		else:
			one.turn = Basis(one.axis, 9.0 * delta) * (one.turn as Basis)
		var net := _crumb_many[one.kind].multimesh
		net.set_instance_transform(count[one.kind], Transform3D((one.turn as Basis).orthonormalized().scaled(Vector3.ONE * float(one.size) * minf(1.0, float(one.life) * 3.0)), one.at))
		net.set_instance_color(count[one.kind], one.color)
		count[one.kind] += 1
	for k in count.size():
		_crumb_many[k].multimesh.visible_instance_count = count[k]
	var n := 0
	for i in range(_clouds.size() - 1, -1, -1):
		var one := _clouds[i]
		one.age += delta
		if one.age > one.time:
			_clouds.remove_at(i)
			continue
		if one.age < 0.0:
			continue
		var t: float = one.age / one.time
		one.at += one.move * delta
		one.move *= exp(-2.0 * delta)
		_cloud_many.multimesh.set_instance_transform(n, Transform3D(Basis.from_scale(Vector3.ONE * float(one.size) * (0.5 + 0.9 * sqrt(t))), one.at))
		var color: Color = one.color
		color.a = minf(1.0, t * 8.0) * (1.0 - t) * 0.85
		_cloud_many.multimesh.set_instance_color(n, color)
		n += 1
	_cloud_many.multimesh.visible_instance_count = n
