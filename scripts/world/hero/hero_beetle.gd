class_name HeroBeetle
extends Node3D
## The giant beetle the lord of insects rides: six running legs, a shell that opens, wings that hum. It hangs on the node that turns the hero.

const SADDLE := Vector3(0, 1.30, 0.20)

static var _glass: StandardMaterial3D

var _parts: Dictionary[String, Node3D] = {}
var _rest: Dictionary[String, Transform3D] = {}
var _run := 0.0
var _open := 0.0
var _time := 0.0
var _fans: MeshInstance3D


static func glass() -> StandardMaterial3D:
	if _glass == null:
		_glass = StandardMaterial3D.new()
		_glass.vertex_color_use_as_albedo = true
		_glass.albedo_color = Color(1, 1, 1, 0.62)
		_glass.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		_glass.cull_mode = BaseMaterial3D.CULL_DISABLED
		_glass.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	return _glass


func _init() -> void:
	var model := CityKit.make("f_beetle")
	add_child(model)
	for part: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
		_parts[str(part.name)] = part
		_rest[str(part.name)] = part.transform
		if part.name.begins_with("Fan"):
			part.material_override = glass()
			part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	scale = Vector3.ONE * 0.94


func show_at(delta: float, body: HeroBody) -> void:
	_time += delta
	var air := body.state in ["fly", "air"]
	_open = move_toward(_open, 1.0 if air else 0.0, delta * 5.0)
	_run += body.fast() * delta * 2.1
	var busy := clampf(body.fast() / 6.0, 0.0, 1.0)
	for n in 6:
		var leg := "Leg%d" % n
		if not _parts.has(leg):
			continue
		var side := -1.0 if n % 2 == 0 else 1.0
		var t := _run + (PI if (n / 2 + n % 2) % 2 else 0.0)
		var swing := sin(t) * 0.5 * busy * (1.0 - _open)
		var lift := maxf(0.0, cos(t)) * 0.45 * busy * (1.0 - _open)
		# in the air the legs hang back and wobble
		var turn := Basis(Vector3.UP, swing + _open * side * (0.35 - 0.3 * (n / 2)) * -1.0) * Basis(Vector3.BACK, side * (lift + _open * (-0.55 + 0.08 * sin(_time * 9.0 + n))))
		_parts[leg].transform = Transform3D(turn * _rest[leg].basis, _rest[leg].origin)
	var flap := sin(_time * 62.0) * 0.55
	for side: float in [-1.0, 1.0]:
		var name := "L" if side < 0.0 else "R"
		var shell := _parts.get("Shell" + name) as Node3D
		if shell:
			shell.transform = Transform3D(Basis(Vector3.UP, side * 0.72 * _open) * Basis(Vector3.RIGHT, 0.50 * _open) * Basis(Vector3.BACK, side * 0.5 * _open), _rest["Shell" + name].origin)
		var fan := _parts.get("Fan" + name) as Node3D
		if fan:
			fan.visible = _open > 0.25
			fan.transform = Transform3D(Basis(Vector3.UP, side * (0.9 - 0.75 * _open)) * Basis(Vector3.BACK, side * (0.28 + flap)) * Basis.from_scale(Vector3.ONE * maxf(0.05, _open)), _rest["Fan" + name].origin)
