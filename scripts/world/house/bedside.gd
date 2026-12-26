extends Furniture
## The bedside table: the fish lamp goes on and off, and something is moving in the drawers.

var on := true
var _lamp: Node3D
var _light: OmniLight3D
var _glow: MeshInstance3D
var _paint: StandardMaterial3D
var _bright := 1.0
var _drawer := 0


func setup() -> void:
	_lamp = node("Lamp")
	_glow = halo(Vector3(0, 0.22, 0), 1.7, Color(1.0, 0.78, 0.36, 0.42), _lamp)
	_light = OmniLight3D.new()
	_light.light_color = Color("#ffc46b")
	_light.omni_range = 2.8
	_light.position = Vector3(0, 0.35, 0.45)
	_lamp.add_child(_light)
	for mesh: MeshInstance3D in _lamp.find_children("*", "MeshInstance3D") + [_lamp]:
		if mesh is MeshInstance3D and mesh != _glow:
			_paint = mesh.mesh.surface_get_material(0) as StandardMaterial3D


func live(delta: float) -> void:
	_bright = lerpf(_bright, 1.0 if on else 0.0, 1.0 - exp(-10.0 * delta))
	_lamp.rotation.y = 0.22 * sin(time * 0.9)  # it swims a little
	_light.light_energy = _bright * 0.8
	_glow.visible = _bright > 0.02
	_glow.scale = Vector3.ONE * (0.3 + 0.7 * _bright + 0.03 * sin(time * 2.0))
	if _paint:
		_paint.albedo_color = Color(0.62, 0.55, 0.60).lerp(Color.WHITE, _bright)


func play() -> void:
	on = not on
	Sounds.play(self, "beep", -14.0, 1.5 if on else 1.0)
	hop(_lamp, 0.16)
	if on:
		for i in 3:
			twinkle(Vector3(randf_range(-0.4, 0.4), 1.2 + randf_range(-0.2, 0.3), 0.3))
	var drawer := node(["Drawer", "DrawerLow"][_drawer])
	_drawer = 1 - _drawer
	if not drawer.has_meta("shut"):
		drawer.set_meta("shut", drawer.position)
	var shut: Vector3 = drawer.get_meta("shut")
	var pull := drawer.create_tween()
	pull.tween_property(drawer, "position", shut + Vector3(0, 0, 0.22), 0.25).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	pull.tween_interval(0.6)
	pull.tween_property(drawer, "position", shut, 0.2)
	super()
