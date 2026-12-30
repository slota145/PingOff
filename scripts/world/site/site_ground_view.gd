class_name SiteGroundView
extends Node3D
## Draws the ground of SiteGround: nets of points that the shader lifts, and flat snow all round.

const PARTS := Vector2i(4, 4)

var ground: SiteGround
var look := ShaderMaterial.new()
var _high: Image
var _high_picture: ImageTexture
var _look_picture: ImageTexture


func build(ground_: SiteGround) -> void:
	ground = ground_
	look.shader = load("res://assets/shaders/site_ground.gdshader")
	_high = Image.create_from_data(SiteGround.NX, SiteGround.NZ, false, Image.FORMAT_RF, ground.high.to_byte_array())
	_high_picture = ImageTexture.create_from_image(_high)
	_look_picture = ImageTexture.create_from_image(Image.create_from_data(SiteGround.NX, SiteGround.NZ, false, Image.FORMAT_RGBA8, ground.look))
	look.set_shader_parameter("high", _high_picture)
	look.set_shader_parameter("look", _look_picture)
	ground.changed = false
	var size := SiteGround.HALF * 2.0 / Vector2(PARTS)
	var net := PlaneMesh.new()
	net.size = size
	net.subdivide_width = int(size.x / SiteGround.STEP) - 1
	net.subdivide_depth = int(size.y / SiteGround.STEP) - 1
	net.material = look
	net.custom_aabb = AABB(Vector3(-size.x / 2.0, SiteGround.DEEP, -size.y / 2.0), Vector3(size.x, SiteGround.HIGH - SiteGround.DEEP, size.y))
	for x in PARTS.x:
		for z in PARTS.y:
			_add(net, Vector3((x + 0.5) * size.x - SiteGround.HALF.x, 0, (z + 0.5) * size.y - SiteGround.HALF.y))
	for one: Rect2 in [Rect2(-170, -170, 340, 170 - SiteGround.HALF.y), Rect2(-170, SiteGround.HALF.y, 340, 60), Rect2(-170, -SiteGround.HALF.y, 170 - SiteGround.HALF.x, SiteGround.HALF.y * 2),
			Rect2(SiteGround.HALF.x, -SiteGround.HALF.y, 170 - SiteGround.HALF.x, SiteGround.HALF.y * 2)]:
		var far := PlaneMesh.new()
		far.size = one.size
		far.material = look
		_add(far, Vector3(one.get_center().x, 0, one.get_center().y))


func _add(mesh: Mesh, at: Vector3) -> void:
	var part := MeshInstance3D.new()
	part.mesh = mesh
	part.position = at
	part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(part)


## The heights as a picture: the water looks into it, too.
func picture() -> Texture2D:
	return _high_picture


func frame() -> void:
	if not ground.changed:
		return
	ground.changed = false
	_high_picture.update(Image.create_from_data(SiteGround.NX, SiteGround.NZ, false, Image.FORMAT_RF, ground.high.to_byte_array()))
	_look_picture.update(Image.create_from_data(SiteGround.NX, SiteGround.NZ, false, Image.FORMAT_RGBA8, ground.look))
