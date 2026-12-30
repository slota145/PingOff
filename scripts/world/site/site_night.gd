class_name SiteNight
extends Node3D
## Night on the building site: the sun goes down, stars and the moon come out, windows (site_paint.gdshader), street lamps, fires and the lamps of the machine
## light up. Only the nearest lamps are real lights, all of them have a soft halo.

const HOURS := 2.8  # seconds from day to night
const SKIES: Array[Dictionary] = [
	{"top": Color("#63b7ee"), "horizon": Color("#d9effb"), "ambient": Color("#cfe2ff"), "soft": 0.52, "sun": Color("#fff3dc"), "power": 0.95, "pitch": -0.95, "turn": 0.55},
	{"top": Color("#6a5bc0"), "horizon": Color("#ffb583"), "ambient": Color("#dcb8dc"), "soft": 0.50, "sun": Color("#ff9d5c"), "power": 0.75, "pitch": -0.30, "turn": 0.95},
	{"top": Color("#0d1548"), "horizon": Color("#3b4fae"), "ambient": Color("#7488e4"), "soft": 0.46, "sun": Color("#a9c0ff"), "power": 0.30, "pitch": -0.80, "turn": -0.60}]
## Street lamps behind the fence: where and which way they lean.
const STREET: Array[Vector3] = [Vector3(-21, -27.0, 0), Vector3(0, -27.0, 0), Vector3(21, -27.0, 0), Vector3(33.0, -9, -PI / 2.0), Vector3(33.0, 12, -PI / 2.0), Vector3(-33.0, -9, PI / 2.0),
	Vector3(-33.0, 12, PI / 2.0), Vector3(-22, 27.0, PI), Vector3(2, 27.0, PI), Vector3(22, 27.0, PI)]
const TALL := 1.35
const HEAD := Vector3(0, 2.86, 1.0)
const WARM := Color("#ffcf7a")
const HALOS := 40


## Something that shines.
class Lamp:
	var key := ""
	var at := Vector3.ZERO
	var color := WARM
	var far := 13.0
	var power := 3.0
	var halo := 2.6
	var flicker := false


var on := false
## 0 = day, 1 = night.
var dark := 0.0
var _view: SiteView
var _toys: SiteToys
var _machine: SiteMachine
var _blocks: SiteBlocksView
var _stars: MeshInstance3D
var _halos: MultiMeshInstance3D
var _beam: SpotLight3D
var _flash: OmniLight3D
## The machine never drowns in the dark.
var _own: OmniLight3D
var _lights: Dictionary[String, OmniLight3D] = {}
var _spare: Array[OmniLight3D] = []
var _lamps: Array[Lamp] = []
var _count := 0
var _time := 0.0
var _owl := 12.0
var _shown := -1.0


func build(view: SiteView, toys: SiteToys, machine: SiteMachine, blocks: SiteBlocksView, night: bool) -> void:
	_view = view
	_toys = toys
	_machine = machine
	_blocks = blocks
	on = night
	dark = 1.0 if night else 0.0
	_stars = NightSky.make(Vector3(0.30, 0.31, -0.90), 380.0, 1.15)
	add_child(_stars)
	var model := SiteModel.make("d_lamp")
	for part: MeshInstance3D in model.find_children("*", "MeshInstance3D"):
		var all := SiteModel.many(part.mesh, STREET.size())
		all.multimesh.visible_instance_count = STREET.size()
		var rest := part.position if part.get_parent() == model else HEAD
		for i in STREET.size():
			all.multimesh.set_instance_transform(i, _post(i) * Transform3D(Basis.IDENTITY, rest))
		all.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(all)
	model.free()
	var quad := QuadMesh.new()
	quad.size = Vector2(2, 2)
	var soft := GradientTexture2D.new()
	soft.fill = GradientTexture2D.FILL_RADIAL
	soft.fill_from = Vector2(0.5, 0.5)
	soft.fill_to = Vector2(1.0, 0.5)
	soft.width = 64
	soft.height = 64
	soft.gradient = Gradient.new()
	soft.gradient.offsets = PackedFloat32Array([0.0, 0.25, 1.0])
	soft.gradient.colors = PackedColorArray([Color(1, 1, 1, 0.75), Color(1, 1, 1, 0.32), Color(1, 1, 1, 0)])
	var look := StandardMaterial3D.new()  # the same kind as the dust of SiteBlocksView
	look.albedo_texture = soft
	look.vertex_color_use_as_albedo = true
	look.vertex_color_is_srgb = true
	look.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	look.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	look.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED
	look.billboard_keep_scale = true
	quad.material = look
	_halos = SiteModel.many(quad, HALOS, true)
	_halos.custom_aabb = AABB(Vector3(-40, -5, -34), Vector3(80, 40, 68))
	_halos.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_halos)
	_beam = SpotLight3D.new()
	_beam.light_color = Color("#ffdf9e")
	_beam.spot_range = 30.0
	_beam.spot_angle = 40.0
	_beam.spot_attenuation = 0.6
	add_child(_beam)
	_flash = _lamp()
	_own = _lamp()
	_own.light_color = Color("#ffe6bf")
	_own.omni_range = 9.0
	_find()
	_paint()


static func _post(i: int) -> Transform3D:
	return Transform3D(Basis(Vector3.UP, STREET[i].z).scaled(Vector3.ONE * TALL), Vector3(STREET[i].x, 0, STREET[i].y))


func _lamp() -> OmniLight3D:
	var one := OmniLight3D.new()
	one.light_energy = 0.0
	one.omni_attenuation = 1.1
	one.light_specular = 0.2
	one.hide()
	add_child(one)
	return one


func turn(night: bool) -> void:
	on = night
	_owl = randf_range(6.0, 12.0)


## Fireworks light everything round them for a moment.
func flash(at: Vector3, color: Color, far := 22.0) -> void:
	if dark < 0.1:
		return
	_flash.position = at
	_flash.light_color = color
	_flash.omni_range = far
	_flash.light_energy = 12.0 * dark
	_flash.show()


func _add(key: String, at: Vector3, color := WARM, far := 13.0, power := 3.0, halo := 2.6, flicker := false) -> void:
	var one := Lamp.new()
	one.key = key
	one.at = at
	one.color = color
	one.far = far
	one.power = power
	one.halo = halo
	one.flicker = flicker
	_lamps.append(one)


## All that shines now; the nearest get a real light.
func _find() -> void:
	_lamps.clear()
	for i in STREET.size():
		_add("s%d" % i, _post(i) * HEAD, WARM, 19.0, 6.0, 3.4)
	for toy in _toys.all:
		if toy.held or toy.loose:
			continue
		if toy.kind == "lamp":
			_add("t%d" % toy.number, toy.place() + Basis(Vector3.UP, toy.yaw) * HEAD, WARM, 14.0, 5.0)
		elif toy.kind == "fire" and toy.down <= 0.0:
			_add("t%d" % toy.number, toy.place() + Vector3(0, 1.4, 0), Color("#ff9a3c"), 15.0, 6.0, 4.0, true)
	if _view.game.pool:
		_add("pool", Vector3(SiteGame.POOL.x, 0.8, SiteGame.POOL.y), Color("#58e0ff"), 9.0, 4.0, 0.0)
	var near := _lamps.duplicate()
	near.sort_custom(func(a: Lamp, b: Lamp) -> bool: return Vector2(a.at.x, a.at.z).distance_squared_to(_machine.at) < Vector2(b.at.x, b.at.z).distance_squared_to(_machine.at))
	near.resize(mini(near.size(), 7 if Game.shadows() else 4))
	for key: String in _lights.keys():
		if not near.any(func(a: Lamp) -> bool: return a.key == key):
			var gone := _lights[key]
			gone.hide()
			gone.light_energy = 0.0
			_spare.append(gone)
			_lights.erase(key)
	for one: Lamp in near:
		if not _lights.has(one.key):
			_lights[one.key] = _spare.pop_back() if not _spare.is_empty() else _lamp()
		var light := _lights[one.key]
		light.position = one.at
		light.light_color = one.color
		light.omni_range = one.far
		light.set_meta("power", one.power)
		light.set_meta("flicker", one.flicker)


func _paint() -> void:
	_shown = dark
	var k := clampf(int(dark * 2.0), 0, 1)
	var a := SKIES[k]
	var b := SKIES[k + 1]
	var t := smoothstep(0.0, 1.0, dark * 2.0 - k)
	var env := _view.env
	var sky := _view.sky
	sky.sky_top_color = (a.top as Color).lerp(b.top, t)
	var low := (a.horizon as Color).lerp(b.horizon, t)
	sky.sky_horizon_color = low
	sky.ground_bottom_color = low
	sky.ground_horizon_color = low
	env.fog_light_color = low
	env.ambient_light_color = (a.ambient as Color).lerp(b.ambient, t)
	env.ambient_light_energy = lerpf(a.soft, b.soft, t)
	_view.sun.light_color = (a.sun as Color).lerp(b.sun, t)
	_view.sun.light_energy = lerpf(a.power, b.power, t)
	_view.sun.rotation = Vector3(lerpf(a.pitch, b.pitch, t), lerpf(a.turn, b.turn, t), 0)
	SiteModel.paint().set_shader_parameter("night", dark)
	_stars.visible = dark > 0.55
	_stars.scale = Vector3.ONE * lerpf(1.25, 1.0, clampf((dark - 0.55) / 0.45, 0.0, 1.0))
	_blocks.dim(dark)


func frame(delta: float) -> void:
	_time += delta
	dark = move_toward(dark, 1.0 if on else 0.0, delta / HOURS)
	if dark != _shown:
		_paint()
	var glow := smoothstep(0.35, 0.8, dark)
	_halos.visible = glow > 0.0
	_beam.visible = glow > 0.0
	_own.visible = glow > 0.0
	if _flash.light_energy > 0.0:
		_flash.light_energy = maxf(0.0, _flash.light_energy - delta * 26.0)
		_flash.visible = _flash.light_energy > 0.0
	if glow <= 0.0:
		for key in _lights:
			_lights[key].visible = false
		return
	_count += 1
	if _count % 8 == 0:
		_find()
	var burn := 0.86 + 0.09 * sin(_time * 11.0) + 0.05 * sin(_time * 23.0)
	for key in _lights:
		var light := _lights[key]
		light.visible = true
		light.light_energy = lerpf(light.light_energy, float(light.get_meta("power")) * glow * (burn if light.get_meta("flicker") else 1.0), 1.0 - exp(-9.0 * delta))
	var n := 0
	for one in _lamps:
		if one.halo <= 0.0 or n >= HALOS:
			continue
		_halos.multimesh.set_instance_transform(n, Transform3D(Basis.from_scale(Vector3.ONE * one.halo * (burn if one.flicker else 1.0)), one.at))
		_halos.multimesh.set_instance_color(n, Color(one.color, 0.8 * glow))
		n += 1
	_halos.multimesh.visible_instance_count = n
	var yaw := _machine.yaw + (_machine.cab if _machine.turns() else 0.0)
	var way := Vector3(sin(yaw), 0, cos(yaw))
	_beam.light_energy = 8.5 * glow
	_beam.position = Vector3(_machine.at.x, _machine.high + 2.4, _machine.at.y) + way * 1.6
	_own.light_energy = 1.9 * glow
	_own.position = Vector3(_machine.at.x, _machine.high + 5.0, _machine.at.y) - way * 2.2
	_beam.basis = Basis.looking_at((way + Vector3(0, -0.24, 0)).normalized())
	if on and dark >= 1.0:
		_owl -= delta
		if _owl < 0.0:
			_owl = randf_range(18.0, 40.0)
			Sounds.play(self, "site_owl", -13.0, randf_range(0.92, 1.08))
