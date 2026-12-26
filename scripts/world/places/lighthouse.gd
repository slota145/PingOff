extends Place
## Penguins go in through the door, climb up inside, and look at the sea from the gallery. The lamp turns.

const TOP := 1.08  # how far from the middle they walk on the gallery

var _beams: Node3D
var _bright := 0.0


func _build() -> void:
	seats = 3
	guests = 2
	tall = 6.9
	_beams = Node3D.new()
	node("Lamp").add_child(_beams)
	var look := StandardMaterial3D.new()
	look.albedo_color = Color(1.0, 0.93, 0.6, 0.30)
	look.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	look.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	look.cull_mode = BaseMaterial3D.CULL_DISABLED
	var fade := Gradient.new()  # bright at the lamp, nothing at the end
	fade.set_color(0, Color(1, 1, 1, 0))
	fade.set_color(1, Color.WHITE)
	var picture := GradientTexture2D.new()
	picture.gradient = fade
	picture.width = 4
	picture.fill_to = Vector2(0, 0.5)  # the sides of a cylinder use the upper half of the texture
	look.albedo_texture = picture
	for side in 2:
		var cone := CylinderMesh.new()
		cone.top_radius = 0.9
		cone.bottom_radius = 0.18
		cone.height = 5.0
		cone.radial_segments = 14
		cone.cap_top = false
		cone.cap_bottom = false
		cone.material = look
		var beam := MeshInstance3D.new()
		beam.mesh = cone
		beam.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		beam.rotation.z = -PI / 2.0 if side == 0 else PI / 2.0
		beam.position.x = 2.8 if side == 0 else -2.8
		_beams.add_child(beam)


func _live(delta: float) -> void:
	_bright = move_toward(_bright, 0.0, delta * 0.25)
	_beams.rotation.y += delta * (0.7 + 4.0 * _bright)


func _tapped() -> void:
	_bright = 1.0
	sound("power", -8.0, 0.8)


func _play(who: Resident, _hurry: bool) -> void:
	var door := point("door")
	var angle := randf_range(-0.7, 0.7)  # where it looks out, 0 = towards the player
	walk(who, door.x - position.x, door.z - position.z)
	enter(who)
	who.steps.append({"face": PI + 0.35})
	# inside
	who.steps.append({"act": func(time: float, _delta: float) -> bool:
		var t := clampf(time / 0.5, 0.0, 1.0)
		who.position = door.lerp(spot(0.3, -0.9), t)
		who.scale = Vector3.ONE * lerpf(1.0, 0.5, t)
		return t >= 1.0})
	who.steps.append({"act": func(time: float, _delta: float) -> bool:
		who.hide()
		if int(time * 3.0) != int((time - _delta) * 3.0):
			sound("click", -16.0, 0.7 + time * 0.25)  # up the stairs
		return time > 1.6})
	who.steps.append({"call": func() -> void:
		who.position = point("gallery") + Vector3(sin(angle), 0, cos(angle)) * TOP
		who.rotation.y = angle
		who.scale = Vector3.ONE * 0.8
		who.show()
		who.quack()
		_bright = maxf(_bright, 0.5)})
	who.steps.append({"trick": "wave"})
	who.steps.append({"trick": ["admire", "flap", "hop"].pick_random()})
	who.steps.append({"wait": randf_range(1.0, 2.5), "eyes": "happy"})
	# and down in one brave jump
	who.steps.append({"act": func(time: float, _delta: float) -> bool:
		who.scale = Vector3.ONE * lerpf(0.8, 1.0, clampf(time * 3.0, 0.0, 1.0))
		who.wings = 1.0
		return time > 0.35})
	leap(who, map.free_near(spot(sin(angle) * 2.2, 2.0)), 0.9, 1.1)
	who.steps.append({"call": func() -> void: puff(who.position, 24, 80.0, 2.6, Color("#f4faff"), 0.08)})
	leave(who, sin(angle) * 2.4, 2.4, "flop")
