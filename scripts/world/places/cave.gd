extends Place
## The crystals are a xylophone: a tap plays a melody, penguins hop from one to another and ring them with the belly.
## Somebody digs in the snow, finds a small gem and shows it to everybody.

const COLORS: Array[Color] = [Color("#f39cf0"), Color("#ab8cff"), Color("#74d8ff"), Color("#f39cf0"), Color("#74d8ff"), Color("#74d8ff"), Color("#ab8cff")]
## Half tones above the lowest crystal, from the left to the right.
const NOTES: Array[int] = [0, 2, 4, 5, 7, 9, 12]
## Two cheerful songs: number of the crystal and how many beats it lasts.
const SONGS: Array[Array] = [
	[[0, 1], [2, 1], [4, 1], [2, 1], [5, 1], [5, 1], [4, 2], [3, 1], [5, 1], [2, 1], [4, 1], [6, 3]],
	[[4, 1], [4, 1], [2, 1], [4, 1], [6, 2], [5, 2], [3, 1], [1, 1], [2, 1], [3, 1], [0, 1], [0, 2]],
]
const BEAT := 0.21

var _gems: Array[Node3D] = []
var _looks: Array[ShaderMaterial] = []
var _halos: Array[StandardMaterial3D] = []
var _light: Array[float] = [0, 0, 0, 0, 0, 0, 0]
var _song: Array = []
var _next := 0.0
var _songs := 0
## Which crystal each musician stands at.
var _claims: Dictionary[Resident, int] = {}


func _build() -> void:
	seats = 3
	guests = 3
	tall = 4.2
	var fade := Gradient.new()
	fade.set_color(0, Color(1, 1, 1, 1))
	fade.set_color(1, Color(1, 1, 1, 0))
	var picture := GradientTexture2D.new()
	picture.gradient = fade
	picture.width = 32
	picture.height = 32
	picture.fill = GradientTexture2D.FILL_RADIAL
	picture.fill_from = Vector2(0.5, 0.5)
	picture.fill_to = Vector2(0.5, 0.02)
	for k in NOTES.size():
		var gem := node("Gem%d" % k) as MeshInstance3D
		var look := ShaderMaterial.new()
		look.shader = preload("res://assets/shaders/crystal.gdshader")
		gem.material_override = look
		_gems.append(gem)
		_looks.append(look)
		# a soft shine round it
		var halo := StandardMaterial3D.new()
		halo.albedo_texture = picture
		halo.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		halo.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		halo.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
		halo.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED
		var quad := QuadMesh.new()
		quad.size = Vector2.ONE * (2.6 if k in [2, 3] else 1.7)
		quad.material = halo
		var shine := MeshInstance3D.new()
		shine.mesh = quad
		shine.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		shine.position = point("gem%d" % k) - position + Vector3(0, 0, 0.35)
		add_child(shine)
		_halos.append(halo)


func _live(delta: float) -> void:
	if not _song.is_empty():
		_next -= delta
		if _next <= 0.0:
			var note: Array = _song.pop_front()
			_next += float(note[1]) * BEAT
			ring(note[0])
	for k in _gems.size():
		_light[k] = move_toward(_light[k], 0.0, delta * 1.3)
		var on := _light[k]
		_looks[k].set_shader_parameter("power", 0.34 + 0.14 * sin(_time * 1.7 + k * 1.1) + 1.0 * on)
		_halos[k].albedo_color = Color(COLORS[k], 0.13 + 0.05 * sin(_time * 1.7 + k * 1.1) + 0.55 * on)
		var jelly := sin(on * 22.0) * on
		_gems[k].scale = Vector3(1.0 - 0.07 * jelly, 1.0 + 0.13 * jelly, 1.0 - 0.07 * jelly)


## One crystal sings and shines.
func ring(k: int, volume_db := -7.0) -> void:
	_light[k] = 1.0
	sound("crystal", volume_db, 0.75 * pow(2.0, NOTES[k] / 12.0))
	puff(point("gem%d" % k) + Vector3(0, 0.4, 0.25), 7, 70.0, 2.2, COLORS[k].lightened(0.45), 0.045, 0.8, Vector3.UP, -2.5)


func _tapped() -> void:
	_song = SONGS[_songs % SONGS.size()].duplicate()
	_songs += 1
	_next = 0.0


## The crystals somebody stands at now.
func _taken() -> Array:
	for who: Resident in _claims.keys():
		if not is_instance_valid(who) or who.toy != id:
			_claims.erase(who)
	return _claims.values()


## A free crystal not far from the last one.
func _choose(who: Resident) -> int:
	_claims.erase(who)
	var taken := _taken()
	var free: Array = range(NOTES.size()).filter(func(k: int) -> bool: return k not in taken)
	free.sort_custom(func(a: int, b: int) -> bool:
		return who.position.distance_squared_to(point("stand%d" % a)) < who.position.distance_squared_to(point("stand%d" % b)))
	# not the one right here, it has just been played
	var near := free.filter(func(k: int) -> bool: return who.position.distance_to(point("stand%d" % k)) > 0.4)
	var k: int = near[0 if randf() < 0.6 else 1]
	_claims[who] = k
	return k


func _play(who: Resident, hurry: bool) -> void:
	var digs := not users().any(func(other: Resident) -> bool: return other != who and other.has_meta("digs") and other.get_meta("digs"))
	who.set_meta("digs", digs)
	if not hurry:
		var at := point("stand%d" % _choose(who)) - position
		walk(who, at.x, at.z)
	enter(who)
	for i in 3 if digs else randi_range(5, 7):
		_ring_next(who, 1.0 + 0.12 * i)
	if digs:
		_dig(who)
		leave(who, randf_range(-0.8, 0.8), 2.4, "hop")
	else:
		leave(who, randf_range(1.6, 2.4) * (1.0 if randf() < 0.5 else -1.0), 2.3, ["dance", "spin", "wave"].pick_random())


## Hops to the next crystal and rings it with the belly, faster and faster.
func _ring_next(who: Resident, quick: float) -> void:
	var hop := {"jump": Vector3.ZERO, "high": 0.5, "time": 0.55 / quick}
	var turn := {"k": 0, "from": 0.0, "done": false}
	who.steps.append({"call": func() -> void:
		turn.k = _choose(who)
		hop.jump = point("stand%d" % turn.k)
		hop.time = (0.40 + 0.12 * who.position.distance_to(hop.jump)) / quick})
	who.steps.append(hop)
	who.steps.append({"act": func(time: float, delta: float) -> bool:
		if time <= delta * 1.5:
			turn.from = who.rotation.y
		var t := time * quick
		var to := point("gem%d" % turn.k) - who.position
		who.rotation.y = lerp_angle(turn.from, atan2(to.x, to.z), clampf(t / 0.2, 0.0, 1.0))
		who.eyes = "happy"
		# swings back, then the belly goes forward
		var push := smoothstep(0.15, 0.25, t) * -0.18 + smoothstep(0.27, 0.36, t) * 0.55 - smoothstep(0.42, 0.68, t) * 0.37
		who.lean.x = push
		who.wings = 0.75 * smoothstep(0.15, 0.36, t) * (1.0 - smoothstep(0.45, 0.68, t))
		if t >= 0.36 and not turn.done:
			turn.done = true
			ring(turn.k, -9.0)
		return t > 0.72})


## Digs up a small gem, holds it high over the head and turns round, so that everybody can see it.
func _dig(who: Resident) -> void:
	var here := map.free_near(spot(randf_range(-0.9, 0.9), 1.5))
	leap(who, here, 0.8, 0.6)
	who.steps.append({"face": 0.0})
	who.steps.append({"act": func(time: float, delta: float) -> bool:
		who.lean.x = 0.42 + 0.10 * sin(time * 20.0)
		who.wings = 0.35 + 0.3 * sin(time * 20.0)
		if int(time * 2.5) != int((time - delta) * 2.5) or time <= delta * 1.5:
			sound("dig", -10.0, randf_range(1.0, 1.25))
			puff(here + Vector3(0, 0.1, 0.5), 12, 50.0, 3.0, Color("#eef7ff"), 0.07)
		return time > 1.5})
	var color: Color = COLORS.slice(0, 3).pick_random()
	who.steps.append({"call": func() -> void:
		who.lean = Vector2.ZERO
		who.carried = _small_gem(color)
		who.add_child(who.carried)
		who.quack()
		sound("success", -12.0)})
	who.steps.append({"act": func(time: float, delta: float) -> bool:
		if not is_instance_valid(who.carried):
			return true
		var up := ease(clampf(time / 0.45, 0.0, 1.0), 0.4)
		who.carried.position = Vector3(0, lerpf(0.2, who.tall() + 0.42 + 0.04 * sin(time * 6.0), up), lerpf(0.6, 0.05, up))
		who.carried.rotation.y = time * 3.5
		who.wings = 1.0 * up
		who.eyes = "happy"
		who.rotation.y = sin(clampf((time - 0.5) / 1.8, 0.0, 1.0) * TAU) * 0.8
		if int(time * 4.0) != int((time - delta) * 4.0):
			puff(who.carried.global_position, 3, 180.0, 1.4, color.lightened(0.5), 0.035, 0.7, Vector3.UP, 0.0)
		return time > 2.7})
	who.steps.append({"call": func() -> void:
		if is_instance_valid(who.carried):
			puff(who.carried.global_position, 16, 180.0, 2.4, color.lightened(0.4), 0.05)
			sound("crystal", -9.0, 1.9)
			who.carried.queue_free()
			who.carried = null})


func _small_gem(color: Color) -> MeshInstance3D:
	var mesh := CylinderMesh.new()  # a cut stone: a wide top, a point below
	mesh.top_radius = 0.0
	mesh.bottom_radius = 0.24
	mesh.height = 0.36
	mesh.radial_segments = 6
	mesh.rings = 0
	var look := StandardMaterial3D.new()
	look.albedo_color = color
	look.emission_enabled = true
	look.emission = color
	look.emission_energy_multiplier = 0.45
	mesh.material = look
	var gem := MeshInstance3D.new()
	gem.mesh = mesh
	gem.rotation.x = PI
	var crown := CylinderMesh.new()
	crown.bottom_radius = 0.24
	crown.top_radius = 0.14
	crown.height = 0.12
	crown.radial_segments = 6
	crown.rings = 0
	crown.material = look
	var top := MeshInstance3D.new()
	top.mesh = crown
	top.rotation.x = PI
	top.position.y = -0.24
	gem.add_child(top)
	return gem
