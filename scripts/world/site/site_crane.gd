class_name SiteCrane
extends Node3D
## A new house, part by part: the part swings on the hook, a tap lets it go. It always lands well, exactly in the middle is worth a bit more.

signal placed(at: Vector3, good: bool)
signal finished

const WIDE := 3.4
const NEAR := 0.62

var good := 0
var _house: Node3D
var _parts: Array[Node3D] = []
var _rests: Array[Vector3] = []
var _tops: Array[float] = []
var _hook: Node3D
var _rope: MeshInstance3D
var _now := 0
var _time := 0.0
## swing, fall, wait
var _state := "swing"
var _drop_from := Vector3.ZERO
var _fall := 0.0
var _shade: MeshInstance3D


func build(id: String, at: Vector3) -> void:
	position = at
	_house = SiteModel.make(id)
	add_child(_house)
	var inner := SiteModel.make("i_" + id.trim_prefix("t_"))  # thick walls and floors: only the crane shows what is inside
	for i in 6:
		var part := _house.find_child("Part%d" % i, true, false) as Node3D
		if part == null:
			break
		var box := Furniture.box_of(part)
		_parts.append(part)
		_rests.append(part.position)
		_tops.append((part.position.y + box.end.y))
		var fill := inner.find_child("Part%d" % i, true, false) as Node3D
		if fill:
			fill.owner = null
			inner.remove_child(fill)
			part.add_child(fill)
			fill.position = Vector3.ZERO
		part.hide()
	inner.free()
	for part: Node3D in _house.get_children():  # water, swings: with the last part
		if not part in _parts:
			part.hide()
	_hook = SiteModel.make("hook")
	_hook.scale = Vector3.ONE * 2.0
	add_child(_hook)
	var line := CylinderMesh.new()
	line.top_radius = 0.06
	line.bottom_radius = 0.06
	line.height = 30.0
	line.radial_segments = 6
	line.rings = 1
	var look := StandardMaterial3D.new()
	look.albedo_color = Color("#3c4657")
	line.material = look
	_rope = MeshInstance3D.new()
	_rope.mesh = line
	add_child(_rope)
	var disk := CylinderMesh.new()
	disk.top_radius = 1.0
	disk.bottom_radius = 1.0
	disk.height = 0.02
	disk.radial_segments = 24
	disk.rings = 1
	var soft := StandardMaterial3D.new()
	soft.albedo_color = Color(1.0, 0.82, 0.2, 0.55)
	soft.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	soft.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	disk.material = soft
	_shade = MeshInstance3D.new()
	_shade.mesh = disk
	_shade.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_shade)
	_take()


## Where the house ends now.
func top() -> float:
	var out := 2.0
	for i in mini(_now + 1, _tops.size()):
		out = maxf(out, _tops[i])
	return out


func _take() -> void:
	_state = "swing"
	_time = randf() * 2.0
	if _now < _parts.size():
		_parts[_now].show()


func drop() -> void:
	if _state != "swing" or _now >= _parts.size():
		return
	_state = "fall"
	_drop_from = _parts[_now].position
	_fall = 0.0
	Sounds.play(self, "whoosh" if ResourceLoader.exists(Sounds.FOLDER % "whoosh") else "site_arm", -10.0)


func frame(delta: float) -> void:
	_time += delta
	if _now >= _parts.size():
		return
	var part := _parts[_now]
	var rest := _rests[_now]
	var up := (_tops[_now - 1] if _now > 0 else 0.0) * 0.15 + 3.0
	if _state == "swing":
		var x := sin(_time * 1.7) * WIDE
		part.position = rest + Vector3(x, up, 0)
		part.rotation.z = -cos(_time * 1.7) * 0.07
		_hook.position = Vector3(rest.x + x, part.position.y - rest.y + _tops[_now] + 1.7, rest.z)
		_shade.visible = true
		_shade.position = Vector3(rest.x + x, maxf(0.05, (_tops[_now - 1] if _now > 0 else 0.0) + 0.05), 0)
	elif _state == "fall":
		_fall += delta
		var t := minf(1.0, _fall / 0.38)
		part.position = Vector3(lerpf(_drop_from.x, rest.x, smoothstep(0.35, 1.0, t)), lerpf(_drop_from.y, rest.y, t * t), rest.z)
		part.rotation.z = lerpf(part.rotation.z, 0.0, t)
		_hook.position.y += delta * 5.0
		_shade.visible = false
		if t >= 1.0:
			part.position = rest
			part.rotation.z = 0.0
			_state = "wait"
			var exact := absf(_drop_from.x - rest.x) < NEAR
			good += int(exact)
			placed.emit(global_position + Vector3(0, (_tops[_now - 1] if _now > 0 else 0.0) + 0.2, 0), exact)
			var tween := part.create_tween()
			tween.tween_property(part, "scale", Vector3(1.10, 0.84, 1.10), 0.07)
			tween.tween_property(part, "scale", Vector3.ONE, 0.45).set_trans(Tween.TRANS_ELASTIC).set_ease(Tween.EASE_OUT)
			tween.tween_callback(func() -> void:
				_now += 1
				if _now >= _parts.size():
					finished.emit()
				else:
					_take())
	_rope.position = _hook.position + Vector3(0, 14.95, 0)
