class_name SitePlanner
extends Node3D
## The building site as a plan, seen from above: where houses stand already (red), and the new one that follows the finger (green = here it fits).

const GOOD := Color(0.31, 0.88, 0.42, 0.62)
const BAD := Color(1.0, 0.35, 0.29, 0.62)
const TAKEN := Color(1.0, 0.45, 0.35, 0.30)
## How far a house jumps to a place with room by itself.
const HELP := 4.5

var id := ""
var at := Vector2.ZERO
var good := false
var _rules: SiteGame
var _house: Node3D
var _plate: MeshInstance3D
var _look: StandardMaterial3D
var _time := 0.0


func build(rules: SiteGame, id_: String, at_: Vector2) -> void:
	_rules = rules
	id = id_
	for area in rules.taken():
		var one := _flat(area.size, _paint(TAKEN))
		one.position = Vector3(area.get_center().x, 0.14, area.get_center().y)
	_look = _paint(GOOD)
	_plate = _flat(SiteGame.LOT, _look)
	_house = SiteModel.ruin(id) if SitePlans.HOUSES.has(id) else SiteModel.make(id)
	add_child(_house)
	move(at_)


func _paint(color: Color) -> StandardMaterial3D:
	var look := StandardMaterial3D.new()
	look.albedo_color = color
	look.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	look.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	return look


func _flat(size: Vector2, look: Material) -> MeshInstance3D:
	var box := BoxMesh.new()
	box.size = Vector3(size.x, 0.02, size.y)
	box.material = look
	var one := MeshInstance3D.new()
	one.mesh = box
	one.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(one)
	return one


## The finger wants it there; a place with room close by takes it.
func move(to: Vector2) -> void:
	var edge := SiteGround.HALF - SiteGame.LOT / 2.0 - Vector2.ONE * 0.8
	to = to.clamp(-edge, edge)
	var spot := _rules.room_near(to, HELP)
	good = spot != Vector2.INF
	at = spot if good else to
	_look.albedo_color = GOOD if good else BAD


func frame(delta: float) -> void:
	_time += delta
	var here := Vector3(at.x, 0.0, at.y)
	var high := 0.0
	for x: float in [-1.0, 0.0, 1.0]:
		for z: float in [-1.0, 0.0, 1.0]:
			high = maxf(high, _rules.ground.height(at + SiteGame.LOT * 0.5 * Vector2(x, z)))
	here.y = high
	var soon := 1.0 - exp(-18.0 * delta) if delta > 0.0 else 1.0
	_house.position = _house.position.lerp(here + Vector3(0, 0.7 + 0.2 * sin(_time * 4.0), 0), soon)
	_plate.position = Vector3(_house.position.x, high + 0.2, _house.position.z)


func middle() -> Vector3:
	return _plate.position
