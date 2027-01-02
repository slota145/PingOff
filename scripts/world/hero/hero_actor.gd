class_name HeroActor
extends Node3D
## The picture of the hero: a penguin in its suit that runs, flies on its belly, swings, surfs on ice, runs up walls; with its rope and the bright ribbon behind it.

const SIZE := 1.15
const RIBBON := 17

var body: HeroBody
var penguin: Penguin
var hero := ""
var species := "kaniek"
var beetle: HeroBeetle
## A sound the robot makes by itself.
signal noise(clip: String)
## A foot of the mech has come down.
signal trod(at: Vector3)

## The robot one sits in or that is falling down, and those that fly home again: [robot, seconds, its speed].
var robot: HeroRobot
var _home: Array[Array] = []
var _fall := 0.0
var _pivot: Node3D
var _rope: MeshInstance3D
var _hook: MeshInstance3D
var _out := 0.0
var _trail: MeshInstance3D
var _trail_mesh := ImmediateMesh.new()
var _marks: Array[Array] = []
## Whose shadow is on (+) or off (-).
var _shaded := 0
var _strong := 0.0
var _shadow: MeshInstance3D
var _spin := 0.0
var _squash := 0.0
var _up := Vector3.UP
## Somersaults of the ball of fur, the spread feathers [near half, far half] on both sides, the fire of the jets.
var _flip := 0.0
var _feathers: Array[Node3D] = []
var _beat := 0.0
var _flames: Array[Node3D] = []
var _time := 0.0


func build(from: HeroBody, who: String) -> void:
	body = from
	species = who
	_pivot = Node3D.new()
	add_child(_pivot)
	_rope = MeshInstance3D.new()
	var cord := CylinderMesh.new()
	cord.top_radius = 0.055
	cord.bottom_radius = 0.055
	cord.height = 1.0
	cord.radial_segments = 6
	cord.rings = 0
	cord.cap_top = false
	cord.cap_bottom = false
	_rope.mesh = cord
	_rope.material_override = HeroSuit.look(Color("#e0aa68"))
	_rope.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_rope.top_level = true
	_rope.hide()
	add_child(_rope)
	_hook = MeshInstance3D.new()
	_hook.mesh = Puff.ball(Color("#8b95a5"), 0.24)
	_hook.top_level = true
	_hook.hide()
	add_child(_hook)
	_trail = MeshInstance3D.new()
	_trail.mesh = _trail_mesh
	_trail.top_level = true
	_trail.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var light := StandardMaterial3D.new()
	light.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	light.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	light.vertex_color_use_as_albedo = true
	light.cull_mode = BaseMaterial3D.CULL_DISABLED
	_trail.material_override = light
	add_child(_trail)
	_shadow = MeshInstance3D.new()
	_shadow.mesh = SlideTrack._shadow_mesh(0.62)
	_shadow.top_level = true
	_shadow.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_shadow)
	dress(body.hero)


## Puts on the suit of another hero; a fresh penguin, because clothes are sewn on once.
func dress(as_hero: String, who := "") -> void:
	if who != "":
		species = who
	if as_hero == hero and who == "":
		return
	hero = as_hero
	var old := penguin
	penguin = Penguin.new()
	penguin.species = species
	penguin.playful = false
	penguin.pitch = Catalog.PITCH.get(species, 1.0)
	penguin.snow = 0
	penguin.scale = Vector3.ONE * SIZE
	_pivot.add_child(penguin)
	HeroSuit.wear(penguin, hero)
	if is_instance_valid(old):
		penguin.transform = old.transform
		penguin.walked = old.walked
		old.queue_free()
	_marks.clear()
	if is_instance_valid(beetle):
		beetle.queue_free()
		beetle = null
	for side in _feathers:
		side.queue_free()
	_feathers.clear()
	_flames.clear()
	_flip = 0.0
	if hero == "night":
		for side: float in [-1.0, 1.0]:
			var wing := CityKit.make("x_capewing")
			wing.scale = Vector3(side, 1, 1)
			wing.hide()
			_pivot.add_child(wing)
			_feathers.append(wing)
	elif hero == "robo":
		for flame: Node3D in penguin.find_children("Flame*", "Node3D", true, false):
			if flame.get_parent() and flame.get_parent().name == "Jetpack" or "Jetpack" in str(penguin.get_path_to(flame)):
				_flames.append(flame)
	if hero == "bugs":
		beetle = HeroBeetle.new()
		_pivot.add_child(beetle)


# --- robots ---

## A robot falls out of the sky and lands in so many seconds.
func summon(id: String, seconds: float) -> void:
	send_home()
	robot = HeroRobot.make(id)
	robot.top_level = true
	add_child(robot)
	robot.noise.connect(func(clip: String) -> void: noise.emit(clip))
	robot.trod.connect(func(at: Vector3) -> void: trod.emit(at))
	_fall = seconds
	_show_falling(0.0)


## One sits in it now.
func boarded() -> void:
	_fall = 0.0
	if robot:
		robot.fresh()
	_marks.clear()


## It is not needed any more: it turns into a vehicle and flies away.
func send_home() -> void:
	if robot == null:
		return
	_home.append([robot, 0.0, body.front() * 12.0 if robot.leaves_as() > 0.5 else Vector3(0, 30, 0)])
	robot = null
	_marks.clear()


func _show_falling(delta: float) -> void:
	_fall = maxf(0.0, _fall - delta)
	robot.pose(0.0, true)
	robot.global_transform = Transform3D(Basis(Vector3.UP, body.turn) * Basis(Vector3.RIGHT, minf(_fall * 0.7, 0.5)), body.at + Vector3(0, 1.3 + _fall * 95.0, 0) - body.front() * _fall * 22.0)


func _show_home(delta: float) -> void:
	for one: Array in _home.duplicate():
		var node: HeroRobot = one[0]
		one[1] = float(one[1]) + delta
		node.pose(move_toward(node.shape, node.leaves_as(), delta / HeroRobot.CHANGE), true)
		one[2] = (one[2] as Vector3) * (1.0 + delta * 1.4) + Vector3(0, 34.0 * delta, 0)
		node.global_position += (one[2] as Vector3) * delta
		var way := (one[2] as Vector3).normalized()
		if node.leaves_as() > 0.5 and absf(way.y) < 0.97 and float(one[1]) > 0.3:
			node.global_basis = node.global_basis.orthonormalized().slerp(Basis.looking_at(-way, Vector3.UP), 1.0 - exp(-4.0 * delta))
		if float(one[1]) > 3.2:
			node.queue_free()
			_home.erase(one)


## The hero sits under the glass of the vehicle, or unseen inside the animal.
func _show_pilot(delta: float) -> void:
	robot.show_at(delta, body)
	var sits := robot.pilot()
	penguin.visible = sits != Vector3.INF
	_shade(not penguin.visible)
	if penguin.visible:
		_pivot.global_transform = robot.global_transform * Transform3D(Basis.IDENTITY, sits)
		penguin.stance = "sit"
		penguin.position = Vector3.ZERO
		penguin.scale = Vector3.ONE * SIZE * 0.62
		penguin.waddle = 0.0
		penguin.wings = 0.2
	else:
		_pivot.global_position = robot.global_position
	_rope.hide()
	_hook.hide()
	_strong = move_toward(_strong, smoothstep(40.0, 70.0, body.fast()) if body.machine else smoothstep(28.0, 50.0, body.fast()) if body.in_air() and body.way() == "stomp" or body.charging() or body.biting() or body.pouncing() else 0.0, delta * 3.0)
	if body.way() == "ride":  # an upright ribbon of light
		_strong = move_toward(_strong, 1.55 * smoothstep(20.0, 46.0, body.fast()), delta * 6.0)
		_draw_trail(robot.global_position - robot.global_basis.z * 2.0, robot.global_basis.y, 0.55, Color("#ff9a3c"))
		_show_shadow()
		return
	if body.giant():
		_strong = move_toward(_strong, smoothstep(20.0, 50.0, body.fast()) if body.jets > 0.0 else 0.0, delta * 3.0)
		_draw_trail(robot.to_global(Vector3(0, 14.0, -3.0)), robot.global_basis.x, 2.1, Color("#8ff4ff"))
		_show_shadow()
		return
	_draw_trail(robot.global_position - robot.global_basis.z * 1.6, robot.global_basis.x, 4.2 if body.winged() else 2.6, Color("#9fe8ff") if body.winged() else Color("#ffb35c"))
	_show_shadow()


## The shadow of the vehicle is enough for the one on it.
func _shade(on: bool) -> void:
	var key := penguin.get_instance_id() * (1 if on else -1)
	if _shaded == key:
		return
	_shaded = key
	for node: Node in penguin.find_children("*", "GeometryInstance3D", true, false):
		var part := node as GeometryInstance3D
		if not on and part.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_ON:
			part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			part.set_meta("shade", true)
		elif on and part.has_meta("shade"):
			part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON


## Where a passenger sits: behind the back, or on it while the hero flies on its belly. low = for somebody bigger.
func seat(low: float) -> Transform3D:
	if robot and body.robot != "":
		return Transform3D(robot.global_basis.orthonormalized(), robot.to_global(robot.passenger()))
	var at := Vector3(0, 1.66 - _pivot.position.y, -0.72) if beetle else Vector3(0, 0.50, -0.20) if penguin.stance == "belly" else Vector3(0, 0.25 - low, -0.72)
	return Transform3D(_pivot.global_basis.orthonormalized().scaled_local(Vector3.ONE * 0.62), _pivot.global_transform * at)


## The costume whirls round once.
func whirl() -> void:
	_spin = TAU


func land(hard: float) -> void:
	_squash = clampf(hard / 40.0, 0.1, 0.42)


## The ball of fur turns head over heels.
func tumble() -> void:
	_flip = TAU


## One strong beat of the feathers.
func flap() -> void:
	_beat = 1.0


func flash(strong := 1.0) -> void:
	_strong = maxf(_strong, strong)


func middle() -> Vector3:
	if body.robot != "":
		return body.at + Vector3(0, 13.0 if body.giant() else 1.3, 0)
	return body.at + Vector3(0, 0.95, 0)


func hand() -> Vector3:
	return _pivot.to_global(Vector3(0.45, 1.3, 0.25) * SIZE - Vector3(0, 0.95, 0))


func show_at(delta: float) -> void:
	_time += delta
	position = body.at
	_show_home(delta)
	if robot and body.robot == "":
		_show_falling(delta)
	elif robot:
		_show_pilot(delta)
		return
	elif not penguin.visible:
		penguin.show()
	_shade(true)
	var fast := body.fast()
	var flat := Vector2(body.speed.x, body.speed.z).length()
	var front := body.front()
	var ahead := front
	var up := Vector3.UP
	var stance := "stand"
	var roll := body.lean
	var waddle := 0.0
	var wings := 0.0
	var carry := 0.0
	match body.state:
		"ground":
			waddle = 1.0 if flat > 0.6 else 0.0
			penguin.walked += flat * delta
			roll *= 0.22
			if flat > 9.0:
				up = (Vector3.UP + front * (0.22 if hero != "bolt" else lerpf(0.22, 0.62, smoothstep(20.0, 55.0, flat)))).normalized()
			if hero == "bolt" and flat > 20.0:  # its wings stretch back, its feet are only a blur
				wings = 0.95
				roll = body.lean * 0.55
			elif hero == "magic":  # it floats along
				waddle = 0.0
				wings = 0.35 + 0.12 * sin(_time * 3.0)
				up = (Vector3.UP + front * 0.02 * flat).normalized()
		"air":
			wings = 0.75 + 0.35 * sin(_time * 22.0) if body.speed.y < -2.0 else 0.9
			roll *= 0.3
			up = (Vector3.UP + front * clampf(body.speed.y * 0.02, -0.3, 0.3)).normalized()
			if hero == "puff" and body.pound:
				stance = "belly"
				wings = 1.2
				roll = 0.0
			elif hero == "magic":
				wings = 0.8 + 0.1 * sin(_time * 6.0)
		"soar", "blink":
			stance = "belly"
			ahead = body.speed.normalized() if fast > 1.0 else front
			roll *= 1.05
			wings = 1.0
		"fly":
			if hero == "robo" and fast < 32.0:  # stands on its jets
				wings = 0.5
				roll *= 0.4
				up = (Vector3.UP + Vector3(body.speed.x, 0, body.speed.z) * 0.022).normalized()
			elif fast > 9.0:
				stance = "belly"
				ahead = body.speed.normalized()
				roll *= 0.95
			else:
				wings = 0.45 + 0.12 * sin(_time * 5.0)
				roll *= 0.3
		"dash", "zip":
			stance = "belly"
			carry = 1.0
			ahead = body.speed.normalized()
		"slide":
			roll *= 0.7
			wings = 0.75
			ahead = body.speed.normalized() if fast > 3.0 else front
			up = Vector3.UP if absf(ahead.y) > 0.9 else Vector3.UP.slide(ahead).normalized()
		"surf":
			roll *= 0.7
			wings = 0.85 + 0.1 * sin(_time * 4.0)
			up = (Vector3.UP + front * clampf(body.speed.y * 0.012, -0.3, 0.3)).normalized()
		"swing":
			wings = 1.15
			var to := (body.anchor - middle()).normalized()
			up = Vector3.UP.lerp(to, 0.55).normalized()
			ahead = body.speed.normalized()
			roll *= 0.4
		"wall":
			waddle = 1.0 if fast > 1.0 else 0.0
			penguin.walked += fast * delta
			up = body.wall
			ahead = body.speed.normalized() if fast > 1.0 else Vector3.UP
			roll = 0.0
		"swim":
			stance = "belly" if flat > 3.0 else "float"
			roll *= 0.3
	if beetle:  # it rides, whatever the beetle does
		stance = "sit"
		waddle = 0.0
		carry = 0.0
		wings = 0.35
		if body.state in ["fly", "air"]:
			ahead = (front * 16.0 + Vector3(0, body.speed.y, 0)).normalized()
			up = Vector3.UP
			roll = body.lean * 0.7
	penguin.stance = stance
	penguin.waddle = waddle
	penguin.wings = lerpf(penguin.wings, wings, 1.0 - exp(-12.0 * delta))
	penguin.carry = lerpf(penguin.carry, carry, 1.0 - exp(-16.0 * delta))
	if absf(ahead.dot(up)) > 0.97:
		up = -front if ahead.y > 0.0 else front
	var side := up.cross(ahead).normalized()
	var turned := Basis(side, ahead.cross(side).normalized(), ahead) if stance != "stand" or body.state == "slide" else Basis(side, up, side.cross(up).normalized())
	if stance != "stand":
		turned.y = ahead.cross(side).normalized()
	turned = turned.orthonormalized() * Basis(Vector3.BACK, roll)
	if _flip > 0.0:
		_flip = maxf(0.0, _flip - delta * 11.0)
		turned = turned * Basis(Vector3.RIGHT, -_flip)
	if _spin > 0.0:
		_spin = maxf(0.0, _spin - delta * 16.0)
		turned = turned * Basis(Vector3.UP, _spin)
	_pivot.quaternion = _pivot.quaternion.slerp(turned.get_rotation_quaternion(), 1.0 - exp(-15.0 * delta)) if _spin <= 0.0 and _flip <= 0.0 else turned.get_rotation_quaternion()
	# standing it turns round its middle, lying round its heart
	var low := 0.95 if stance == "stand" else 0.52
	_pivot.position.y = lerpf(_pivot.position.y, low if body.state != "wall" else 0.95, 1.0 - exp(-12.0 * delta))
	if beetle:
		low = 0.95
		_pivot.position.y = low
		beetle.position.y = -low
		penguin.position = HeroBeetle.SADDLE - Vector3(0, low, 0) + Vector3(0, 0.03 * sin(_time * 20.0) * clampf(fast / 15.0, 0.0, 1.0), 0)
		beetle.show_at(delta, body)
	else:
		penguin.position = Vector3(0, -_pivot.position.y, 0)
	if hero == "magic" and body.state == "ground":
		penguin.position.y += 0.22 + 0.06 * sin(_time * 2.6)
	_pivot.visible = body.state != "blink"
	_show_feathers(delta)
	for k in _flames.size():
		if is_instance_valid(_flames[k]):
			_flames[k].visible = body.state == "fly"
			var hot := 1.9 if body.hold else 0.85
			_flames[k].scale = Vector3(1.15, hot * (1.0 + 0.16 * sin(_time * 41.0 + k * 2.0)), 1.15)
	_squash = maxf(0.0, _squash - delta * 1.6)
	var flatter := 1.0 - _squash * absf(cos(_squash * 9.0))
	penguin.scale = Vector3(2.0 - flatter, flatter, 2.0 - flatter) * SIZE if _squash > 0.0 else Vector3.ONE * SIZE
	_show_rope(delta)
	_show_trail(delta)
	_show_shadow()


## Spread they carry, in a dive they fold back, with a beat they go up and down.
func _show_feathers(delta: float) -> void:
	if _feathers.is_empty():
		return
	_beat = maxf(0.0, _beat - delta * 2.1)
	var on := body.state == "soar"
	var cape: Node3D = penguin.clothes.get("cape")
	if is_instance_valid(cape):
		cape.visible = not on
	var folded := clampf(-body.speed.y / maxf(body.fast(), 1.0) * 1.1 - 0.25, 0.0, 0.75)
	var up := 0.16 + 0.04 * sin(_time * 3.1) + 0.85 * sin(_beat * TAU) * _beat
	for k in 2:
		var side := -1.0 if k == 0 else 1.0
		var wing := _feathers[k]
		wing.visible = on
		wing.position = Vector3(side * 0.20, 0.36, 0.28)
		wing.rotation = Vector3(0, side * folded, side * up)
		var far := wing.find_child("WingB", true, false) as Node3D
		if far:
			far.rotation = Vector3(0, folded * 0.9, up * 0.7)


## near = how far the eye is: pressed against a wall it looks through the hero.
func seen_from(eye: Vector3) -> void:
	_pivot.visible = body.state != "blink" and eye.distance_to(middle()) > (2.0 if body.robot == "" else 8.0 if body.giant() else 3.0)
	if robot and body.robot != "":
		robot.visible = _pivot.visible


func _show_rope(delta: float) -> void:
	var on := body.state in ["swing", "zip"]
	var to := body.anchor if body.state == "swing" else body.target
	if not on or to == Vector3.INF:
		_rope.hide()
		_hook.hide()
		_out = 0.0
		return
	_out = minf(1.0, _out + delta * 9.0)
	var from := hand()
	to = from.lerp(to, _out)
	var way := to - from
	if way.length() < 0.2:
		return
	var up := way.normalized()
	var side := up.cross(Vector3.RIGHT if absf(up.x) < 0.9 else Vector3.UP).normalized()
	_rope.global_transform = Transform3D(Basis(side, way, side.cross(up)), (from + to) / 2.0)
	_rope.show()
	_hook.global_position = to
	_hook.show()


## Two bright ribbons from the tips of the wings (fast) and one wide one (dashing).
func _show_trail(delta: float) -> void:
	var fast := body.fast()
	var want := 0.0
	if body.state in ["fly", "swing", "air", "soar"]:
		want = smoothstep(18.0, 40.0, fast)
	elif hero == "bolt":
		want = 1.5 * smoothstep(22.0, 58.0, fast)
	elif body.state in ["dash", "zip"]:
		want = 1.6
	_strong = move_toward(_strong, want, delta * (6.0 if want > _strong else 2.5))
	_draw_trail(_pivot.global_position, _pivot.global_basis.x, 0.62 if hero != "night" or body.state != "soar" else 1.9, HeroBook.HEROES[hero].trail)


func _draw_trail(from: Vector3, across: Vector3, out: float, color: Color) -> void:
	_marks.push_front([from, across, _strong])
	if _marks.size() > RIBBON:
		_marks.pop_back()
	_trail_mesh.clear_surfaces()
	if _strong < 0.02 or _marks.size() < 3:
		return
	_trail_mesh.surface_begin(Mesh.PRIMITIVE_TRIANGLES)
	for ribbon in 3:
		var off: float = [-out, out, 0.0][ribbon]
		for k in _marks.size() - 1:
			var points: Array[Vector3] = []
			var colors: Array[Color] = []
			for i in 2:
				var mark: Array = _marks[k + i]
				var old := float(k + i) / (RIBBON - 1)
				var wide := (0.10 if ribbon < 2 else 0.5 * clampf(float(mark[2]) - 1.0, 0.0, 0.6) * 1.6) * (1.0 - old * 0.7)
				var at: Vector3 = mark[0] + (mark[1] as Vector3) * off
				points.append(at - (mark[1] as Vector3) * wide)
				points.append(at + (mark[1] as Vector3) * wide)
				var tint := color if ribbon == 2 else color.lerp(Color.WHITE, 0.55)
				tint.a = clampf(float(mark[2]), 0.0, 1.0) * (1.0 - old) * (0.75 if ribbon < 2 else 0.5)
				colors.append(tint)
			for n: int in [0, 1, 3, 0, 3, 2]:
				_trail_mesh.surface_set_color(colors[n / 2])
				_trail_mesh.surface_add_vertex(points[n])
	_trail_mesh.surface_end()


## A soft spot right below: so one sees in the air where one is.
func _show_shadow() -> void:
	var floor_ := body.city.ground(body.at.x, body.at.z, body.at.y + 0.5)
	floor_ = maxf(floor_, HeroCity.SEA)
	var high := body.at.y - floor_
	_shadow.visible = body.state != "wall" and high < 120.0 and not body.rides
	var wide := (1.1 if body.robot == "" else 8.0 if body.giant() else 3.4) + high * 0.03
	_shadow.global_transform = Transform3D(Basis.from_scale(Vector3(wide, 1, wide)), Vector3(body.at.x, floor_ + 0.06, body.at.z))
