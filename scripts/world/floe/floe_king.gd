class_name FloeKing
extends Node3D
## The picture of the snowman king: put together from parts (tools/blender/floe_boss.py), moved by what the rules (FloeBoss) say he does.

const HEAD := Vector3(0, 8.05, 0)
const SHOULDER := Vector3(2.75, 5.75, 0.25)

var boss: FloeBoss
var _body: Node3D
var _head: Node3D
var _arms: Array[Node3D] = []
var _cape: Node3D
var _armor: MeshInstance3D
var _furs: Array[MeshInstance3D] = []
var _slush: Array[MeshInstance3D] = []
var _gems: Dictionary[String, Node3D] = {}
var _eyes: Array[Node3D] = []
var _pupils: Array[Node3D] = []
var _brows: Array[Node3D] = []
var _mouths: Dictionary[String, MeshInstance3D] = {}
var _nose: Node3D
var _crown: Node3D
var _ball: MeshInstance3D
var _tiny: Node3D
var _halo: MeshInstance3D
var _stars: Node3D
var _shadow: MeshInstance3D
var _time := 0.0
var _hit := 0.0
var _size := 0.0
var _blink := 3.0
var _lean := 0.0
var _squash := 1.0


func set_up(game: FloeBoss) -> void:
	boss = game
	_size = boss.size()
	_body = Node3D.new()
	add_child(_body)
	_part("king_body", _body)
	_cape = _part("king_cape", _body)
	_armor = _part("king_armor", _body)
	_slush.append(_part("king_slush", _body))
	_head = Node3D.new()
	_head.position = HEAD
	_body.add_child(_head)
	_part("king_head", _head)
	_slush.append(_part("king_cap", _head))
	for one in _slush:
		one.hide()
	for side: float in [-1.0, 1.0]:
		var letter := "l" if side < 0.0 else "r"
		var eye := _part("king_eye", _head)
		eye.position = Vector3(side * 0.74, 0.30, 1.98)
		_eyes.append(eye)
		var pupil := _part("king_pupil", _head)
		pupil.position = eye.position + Vector3(-side * 0.08, 0, 0.19)
		_pupils.append(pupil)
		var brow := _part("king_brow_" + letter, _head)
		_brows.append(brow)
		var arm := Node3D.new()
		arm.position = SHOULDER * Vector3(side, 1, 1)
		_body.add_child(arm)
		_part("king_arm_" + letter, arm)
		var fur := _part("king_fur", arm)
		fur.position = Vector3(side * 1.92, -2.06, 0.08)
		_furs.append(fur)
		_arms.append(arm)
	_nose = _part("king_nose", _head)
	_nose.position = Vector3(0, -0.15, 2.05)
	for kind: String in ["grump", "oh", "smile"]:
		var mouth := _part("king_mouth_" + kind, _head)
		mouth.position = Vector3(0, -0.98 if kind != "oh" else -1.12, 1.97 if kind != "oh" else 1.90)
		mouth.rotation.x = 0.35
		_mouths[kind] = mouth
	_crown = _part("king_crown", _head)
	_crown.position = Vector3(0.62, 1.72, 0)
	_crown.rotation.z = -0.30
	for id: String in ["blue", "gold", "red"]:
		var gem := _part("king_gem_" + id, _body)
		var place := FloeBoss.PLACES[id]
		gem.position = Vector3(0, place.x, place.y)
		gem.rotation.x = -0.45 if id == "blue" else 0.0 if id == "gold" else 0.45
		_gems[id] = gem
	_ball = _part("boss_ball", self)
	_ball.hide()
	_halo = MeshInstance3D.new()
	_halo.mesh = FloeSparks._ring()
	_halo.material_override = film(Color("#ffe23c"))
	_halo.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_halo)
	_stars = Node3D.new()
	add_child(_stars)
	for i in 6:
		var star := MeshInstance3D.new()
		star.mesh = FloeSparks._star()
		star.material_override = film(Color("#ffd21f"))
		star.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		_stars.add_child(star)
	_tiny = Node3D.new()
	add_child(_tiny)
	_part("king_tiny", _tiny)
	var small := _part("king_crown", _tiny)
	small.scale = Vector3.ONE * 0.40
	small.position = Vector3(0.17, 1.90, 0)
	small.rotation.z = -0.28
	_tiny.hide()
	_shadow = MeshInstance3D.new()
	_shadow.mesh = SlideTrack._shadow_mesh(1.0)
	_shadow.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_shadow.top_level = true
	add_child(_shadow)


static func film(color: Color) -> StandardMaterial3D:
	var look := StandardMaterial3D.new()
	look.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	look.vertex_color_use_as_albedo = true
	look.vertex_color_is_srgb = true
	look.albedo_color = color
	look.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	look.cull_mode = BaseMaterial3D.CULL_DISABLED
	look.disable_receive_shadows = true
	return look


func _part(kind: String, to: Node3D) -> MeshInstance3D:
	var node := MeshInstance3D.new()
	node.mesh = FloeKit.mesh(kind)
	to.add_child(node)
	return node


## Snow has hit him.
func hit(weak: bool) -> void:
	_hit = maxf(_hit, 1.0 if weak else 0.4)


func hand() -> Vector3:
	return _arms[1].to_global(Vector3(2.1, -3.3, 0.1))


func head_at() -> Vector3:
	return _head.global_position if boss.phase < 2 else _tiny.global_position + Vector3(0, 1.6, 0)


## The armour is gone: smaller, surprised, with snow slipping down.
func undress() -> void:
	_armor.hide()
	for fur in _furs:
		fur.hide()
	for one in _slush:
		one.show()


func shrink() -> void:
	_body.hide()
	_halo.hide()
	_stars.hide()
	_ball.hide()
	_tiny.show()
	_tiny.scale = Vector3.ONE * 0.3
	_tiny.create_tween().tween_property(_tiny, "scale", Vector3.ONE, 0.6).set_trans(Tween.TRANS_ELASTIC).set_ease(Tween.EASE_OUT)


func pose(delta: float) -> void:
	_time += delta
	_hit = maxf(0.0, _hit - delta * 4.0)
	position = boss.king.at
	rotation.y = boss.king.yaw
	var ground := boss.land.snow(boss.king.ground_at())
	var wide := boss.king.broad * 1.5 if boss.phase < 2 else 1.0
	_shadow.global_transform = Transform3D(Basis.from_scale(Vector3(wide, 1, wide) * (1.0 - clampf((position.y - ground) * 0.08, 0.0, 0.5))), Vector3(position.x, ground + 0.09, position.z))
	if boss.phase == 2:
		_happy()
		return
	_size = lerpf(_size, boss.size(), 1.0 - exp(-2.5 * delta))
	var t := boss.acting
	var act := boss.act
	# what the arms do: how far up (0 = hanging, 1 = high), how far forward
	var up := [0.10 + 0.05 * sin(_time * 1.8), 0.10 + 0.05 * sin(_time * 1.8 + 1.0)]
	var ahead := [0.0, 0.0]
	var lean := 0.0
	var squash := 1.0 + 0.012 * sin(_time * 2.4)
	var mouth := "grump" if boss.phase == 0 else "oh"
	var look := Vector3(0.10 * sin(_time * 0.8), 0.18 * sin(_time * 0.53), 0.0)
	var brows := 1.0 if boss.phase == 0 else -0.45  # angry .. surprised
	var shut := 0.0
	match act:
		"wake":
			var k := smoothstep(0.7, 1.2, t) * (1.0 - smoothstep(2.6, 3.2, t))
			up = [1.0 * k, 1.0 * k]
			look.x = -0.35 * k
			mouth = "oh" if k > 0.4 else "grump"
		"ball":
			var k := smoothstep(0.0, 0.35, t) * (1.0 - smoothstep(0.55, 0.68, t))
			up[1] = lerpf(up[1], 1.0, k)
			ahead[1] = -0.5 * k + 1.1 * smoothstep(0.55, 0.68, t) * (1.0 - smoothstep(0.75, 1.1, t))
			lean = -0.10 * k + 0.16 * smoothstep(0.55, 0.68, t) * (1.0 - smoothstep(0.75, 1.1, t))
			brows = 1.0
		"wave":
			if t < boss.lasts:
				var k := smoothstep(0.0, boss.lasts, t)
				squash = 1.0 - 0.20 * k
				up = [0.7 * k, 0.7 * k]
				ahead = [-0.4 * k, -0.4 * k]
			elif t < boss.lasts + FloeBoss.HOP:
				squash = 1.08
				up = [1.0, 1.0]
			else:
				var k := t - boss.lasts - FloeBoss.HOP
				squash = 1.0 - 0.22 * exp(-5.0 * k) * cos(k * 14.0)
				up = [0.3, 0.3]
			brows = 1.0
		"carrot":
			var k := smoothstep(0.0, boss.lasts, t)
			if t < boss.lasts:
				lean = -0.18 * k
				look.x = -0.45 * k + 0.05 * k * sin(_time * 24.0)
				shut = 0.8 * k
				mouth = "oh"
			else:
				var after := t - boss.lasts
				lean = 0.22 * exp(-4.0 * after)
				look.x = 0.45 * exp(-3.0 * after)
				shut = exp(-3.0 * after)
				mouth = "oh"
			up = [0.35 * k, 0.35 * k]
			brows = -0.6
		"imps":
			var clap := absf(sin(t * 7.0)) * (1.0 - smoothstep(1.1, 1.4, t))
			up = [0.55, 0.55]
			ahead = [0.4 + 0.7 * clap, 0.4 + 0.7 * clap]
			mouth = "smile"
		"dizzy":
			look = Vector3(0.22 * sin(_time * 4.4), 0.0, 0.30 * cos(_time * 4.4))
			lean = 0.05 * sin(_time * 3.0)
			up = [0.02, 0.02]
			mouth = "oh"
			brows = -0.8
		"change":
			look = Vector3(0.1 * sin(_time * 30.0), 0.12 * sin(_time * 26.0), 0) * (1.0 - smoothstep(1.0, 1.8, t))
			up = [0.8 * (1.0 - smoothstep(1.4, 2.6, t)), 0.8 * (1.0 - smoothstep(1.4, 2.6, t))]
			mouth = "oh"
			brows = -1.0
		"sleep":
			shut = 1.0
			look = Vector3(0.38 + 0.05 * sin(_time * 1.6), 0.0, 0.10)
			squash = 1.0 + 0.035 * sin(_time * 1.6)
			up = [0.0, 0.0]
			brows = -0.2
	_lean = lerpf(_lean, lean, 1.0 - exp(-14.0 * delta))
	_squash = lerpf(_squash, squash, 1.0 - exp(-18.0 * delta))
	_body.rotation.x = _lean + 0.02 * _hit * sin(_time * 40.0)
	_body.scale = Vector3(1.0 / sqrt(_squash), _squash, 1.0 / sqrt(_squash)) * _size * (1.0 + 0.02 * _hit)
	_head.rotation = _head.rotation.lerp(look, 1.0 - exp(-12.0 * delta))
	for i in 2:
		var side := -1.0 if i == 0 else 1.0
		var arm := _arms[i]
		arm.rotation.z = lerpf(arm.rotation.z, side * float(up[i]) * 2.3, 1.0 - exp(-13.0 * delta))
		arm.rotation.x = lerpf(arm.rotation.x, -float(ahead[i]) * 1.3, 1.0 - exp(-13.0 * delta))
		_brows[i].position = Vector3(side * 0.82, 0.98 - 0.12 * brows + 0.14 * maxf(0.0, -brows), 1.98)
		_brows[i].rotation.z = side * 0.42 * brows
		_blinking(i, shut)
		var turn := boss.acting * 9.0 if act == "dizzy" else 0.0
		_pupils[i].position = _eyes[i].position + Vector3(-side * 0.08, 0, 0.19) + (Vector3(cos(turn), sin(turn), 0) * 0.14 if turn > 0.0 else Vector3.ZERO)
	_blink -= delta
	if _blink < -0.13:
		_blink = randf_range(2.0, 5.0)
	for kind in _mouths:
		_mouths[kind].visible = kind == mouth
	_nose.visible = boss.has_nose
	_cape.rotation.x = 0.05 * sin(_time * 2.1) + maxf(0.0, -_lean) * 0.6
	# a ball grows in his mitten
	_ball.visible = act == "ball" and t < 0.60
	if _ball.visible:
		_ball.global_position = hand()
		_ball.scale = Vector3.ONE * (0.2 + 0.7 * smoothstep(0.0, 0.5, t))
	_glow(act)
	_stars.visible = act == "dizzy"
	if _stars.visible:
		_stars.position = _head.position * _size + Vector3(0, 1.9 * _size, 0)
		for i in _stars.get_child_count():
			var a := _time * 3.6 + i * TAU / 6.0
			var star := _stars.get_child(i) as Node3D
			star.position = Vector3(cos(a) * 2.9, 0.4 + 0.25 * sin(a * 2.0), sin(a) * 2.9) * _size
			star.rotation = Vector3(0, -rotation.y, _time * 3.0 + i)
			star.scale = Vector3.ONE * 0.75


func _blinking(i: int, shut: float) -> void:
	var open := 1.0 - maxf(shut, 0.92 if _blink < 0.0 else 0.0)
	_eyes[i].scale.y = maxf(0.10, open)
	_pupils[i].scale.y = maxf(0.08, open)
	_pupils[i].visible = open > 0.15


## The place to aim at: a pulsing ring round the button or the nose.
func _glow(act: String) -> void:
	_halo.visible = not act in ["wake", "change", "sleep", "dizzy"]
	var beat := 0.5 + 0.5 * sin(_time * 6.0)
	for id in _gems:
		var gem := _gems[id]
		var here := id == boss.weak and _halo.visible
		gem.visible = not (id == "blue" and boss.phase == 0)
		gem.scale = gem.scale.lerp(Vector3.ONE * ((1.35 + 0.15 * beat) if here else 1.0), 0.2)
		var place := FloeBoss.PLACES[id]
		gem.position.z = place.y + (0.42 if boss.phase == 0 and id == "gold" else 0.0)
	_nose.scale = _nose.scale.lerp(Vector3.ONE * ((1.15 + 0.12 * beat) if boss.weak == "nose" else 1.0), 0.2)
	if _halo.visible:
		var place := FloeBoss.PLACES[boss.weak]
		_halo.position = (_body.transform.basis * Vector3(0, place.x, place.y + (0.75 if boss.weak != "nose" else 0.35)))
		_halo.scale = Vector3.ONE * (1.05 + 0.30 * beat) * (_size / 0.72)
		(_halo.material_override as StandardMaterial3D).albedo_color = Color("#ffe23c").lerp(Color("#ff8a1f"), beat)


func _happy() -> void:
	var hop := absf(sin(_time * 5.0)) * (0.22 if boss.act == "tiny" else 0.45)
	_tiny.position.y = hop
	_tiny.rotation.z = 0.10 * sin(_time * 5.0)
