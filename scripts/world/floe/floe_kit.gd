class_name FloeKit
extends RefCounted
## Models of the round: launchers, things to find, gliders (assets/models/floe/<name>.glb), the bubble, the ice cube.

static var _bubble: Array[SphereMesh] = [null, null]
static var _cube: BoxMesh
static var _disc: Array[Mesh] = []


static func mesh(name: String) -> Mesh:
	return FloeScenery.mesh(name)


## mine = one looks through it all the time, so it is nearly clear.
static func bubble(mine := false) -> Mesh:
	var i := int(mine)
	if not _bubble[i]:
		var ball := SphereMesh.new()
		ball.radius = 0.86
		ball.height = 1.72
		ball.radial_segments = 20
		ball.rings = 10
		var look := _glass(Color(0.45, 0.88, 1.0, 0.07 if mine else 0.18))
		look.rim = 0.35 if mine else 1.0
		ball.material = look
		_bubble[i] = ball
	return _bubble[i]


static func cube() -> Mesh:
	if not _cube:
		_cube = BoxMesh.new()
		_cube.size = Vector3(1.25, 1.5, 1.15)
		_cube.material = _glass(Color(0.60, 0.90, 1.0, 0.45))
	return _cube


static func _glass(color: Color) -> StandardMaterial3D:
	var look := StandardMaterial3D.new()
	look.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	look.albedo_color = color
	look.roughness = 0.05
	look.rim_enabled = true
	look.rim = 1.0
	look.rim_tint = 0.2
	return look


## A glowing plate in the colour of the rarity under a thing on the snow; 4 = drinks and baskets.
static func disc(rarity: int) -> Mesh:
	if _disc.is_empty():
		for i in 5:
			var plate := CylinderMesh.new()
			plate.top_radius = 0.62
			plate.bottom_radius = 0.72
			plate.height = 0.07
			plate.radial_segments = 20
			plate.rings = 0
			var look := StandardMaterial3D.new()
			look.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
			look.albedo_color = Catalog.COLORS[i] if i < 4 else Color("#8ff0c0")
			plate.material = look
			_disc.append(plate)
	return _disc[rarity]
