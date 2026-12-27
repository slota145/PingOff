class_name FootballActor
extends Node3D
## The picture of one penguin on the pitch: the penguin with the scarf of its team, a ring under it, ice, stars and snow behind it.

const TALL := 1.55
const TEAM: Array[Color] = [Color("#1677ff"), Color("#ff3b30")]

var who: FootballPlayer
var penguin: Penguin
## Away from the match (choosing, celebrating): stands where it is put.
var free := false
## Turns to the camera (after a goal).
var face := false
var _ring: MeshInstance3D
var _arrow: MeshInstance3D
var _cube: MeshInstance3D
var _shadow: MeshInstance3D
var _snow: CPUParticles3D
var _time := 0.0
var _tilt := 0.0
var _size := 1.0
var _spin := 0.0


func set_up(player: FootballPlayer) -> void:
	who = player
	penguin = Slide._penguin(who.species)
	penguin.adaptive = true
	add_child(penguin)
	var shape: Dictionary = Penguin.SHAPES[who.species]
	_size = clampf(TALL / (float(shape.head_z) + float(shape.head)), 0.75, 1.5)
	penguin.scale = Vector3.ONE * _size
	BattleModel.dress(penguin, "blue" if who.team == 0 else "red")
	_ring = _part(_ring_mesh(0.52, 0.66), TEAM[who.team])
	_ring.position.y = 0.035
	_ring.top_level = true
	_arrow = _part(_arrow_mesh(), Color("#ffd21f"))
	_arrow.position.y = 2.25
	_cube = MeshInstance3D.new()
	_cube.mesh = FloeKit.cube()
	_cube.position.y = 0.8
	_cube.scale = Vector3(1.1, 1.15, 1.1)
	_cube.hide()
	add_child(_cube)
	_shadow = MeshInstance3D.new()
	_shadow.mesh = SlideTrack._shadow_mesh(0.7)
	_shadow.top_level = true
	add_child(_shadow)
	_snow = CPUParticles3D.new()
	_snow.mesh = Puff.ball(Color("#ffffff"), 0.07)
	_snow.amount = 14
	_snow.lifetime = 0.45
	_snow.direction = Vector3(0, 0.9, -1)
	_snow.spread = 30.0
	_snow.gravity = Vector3(0, -8, 0)
	_snow.initial_velocity_min = 1.5
	_snow.initial_velocity_max = 3.6
	_snow.scale_amount_min = 0.5
	_snow.scale_amount_max = 1.4
	_snow.position = Vector3(0, 0.1, -0.3)
	_snow.local_coords = false
	_snow.emitting = false
	add_child(_snow)
	for part: GeometryInstance3D in [_cube, _shadow, _snow, _ring, _arrow]:
		part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF


func _part(mesh: Mesh, color: Color) -> MeshInstance3D:
	var node := MeshInstance3D.new()
	var look := StandardMaterial3D.new()
	look.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	look.albedo_color = color
	look.cull_mode = BaseMaterial3D.CULL_DISABLED
	node.mesh = mesh
	node.material_override = look
	add_child(node)
	return node


static func _ring_mesh(inner: float, outer: float) -> ArrayMesh:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in 28:
		var a := Vector3(cos(i * TAU / 28), 0, sin(i * TAU / 28))
		var b := Vector3(cos((i + 1) * TAU / 28), 0, sin((i + 1) * TAU / 28))
		for p: Vector3 in [a * inner, b * outer, a * outer, a * inner, b * inner, b * outer]:
			tool.add_vertex(p)
	return tool.commit()


static func _arrow_mesh() -> PrismMesh:
	var mesh := PrismMesh.new()
	mesh.size = Vector3(0.52, 0.36, 0.14)
	return mesh


func pose(delta: float, game: FootballRound) -> void:
	_time += delta
	if not free:
		position = Vector3(who.at.x, 0, who.at.y)
		rotation.y = who.yaw if not face else lerp_angle(rotation.y, 0.0, 1.0 - exp(-7.0 * delta))
	var lying := not free and (who.sliding > 0.0 or who.down > 0.0)
	penguin.stance = "belly" if lying else "stand"
	penguin.walked = who.walked
	penguin.waddle = clampf(who.move.length() / 2.6, 0.0, 1.0) if not free and not lying else 0.0
	var having := not free and game.owner == who
	penguin.wings = lerpf(penguin.wings, 0.7 if lying else 0.45 if having or who.quick > 0.0 else 0.0, 1.0 - exp(-9.0 * delta))
	penguin.eyes = "happy" if having or free else "open"
	_spin = _spin + delta * 9.0 if who.down > 0.35 and not free else lerp_angle(_spin, 0.0, 1.0 - exp(-10.0 * delta))
	penguin.rotation.y = _spin
	_tilt = lerpf(_tilt, clampf(who.move.length() * 0.035, 0.0, 0.25) if not lying and not free else 0.0, 1.0 - exp(-8.0 * delta))
	penguin.rotation.x = _tilt
	if _cube.visible != (who.frozen > 0.0 and not free):
		_cube.visible = not _cube.visible
		if _cube.visible:
			_cube.create_tween().tween_property(_cube, "scale", Vector3(1.1, 1.15, 1.1), 0.25).from(Vector3.ONE * 0.2).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	penguin.process_mode = Node.PROCESS_MODE_DISABLED if _cube.visible else Node.PROCESS_MODE_INHERIT
	var mine := who.human and not free
	_ring.visible = not free
	_ring.global_position = Vector3(global_position.x, 0.035, global_position.z)
	_ring.scale = Vector3.ONE * (1.25 + 0.07 * sin(_time * 6.0) if mine else 0.95)
	_arrow.visible = mine and game.phase in ["kickoff", "play"]
	_arrow.position.y = 2.2 + 0.12 * sin(_time * 5.0)
	_arrow.rotation = Vector3(0, -rotation.y, PI)
	_shadow.global_position = Vector3(global_position.x, 0.03, global_position.z)
	_snow.emitting = not free and (who.sliding > 0.0 or who.quick > 0.0 and who.move.length() > 2.0)
