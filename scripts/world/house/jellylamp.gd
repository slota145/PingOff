extends Furniture
## The jellyfish lamp breathes like a real one and changes its colour. Every now and then it takes a swim round its stand.

const COLORS: Array[Color] = [Color.WHITE, Color("#9fd4ff"), Color("#b4ffc0"), Color("#ffb3b8"), Color(0.50, 0.50, 0.60)]
const LAMP: Array[Color] = [Color("#ffc9b0"), Color("#7fc4ff"), Color("#92f0a4"), Color("#ff8fa0"), Color.BLACK]
const LONG := 4.2

var _bell: Node3D
var _bell_at: Vector3
var _arms: Array[Node3D] = []
var _paint: StandardMaterial3D
var _light: OmniLight3D
var _glow: MeshInstance3D
var _halo: StandardMaterial3D
var _color := 0
var _trip := 0.0
var _bright := 1.0


func setup() -> void:
	stay = Vector2(5.0, 8.0)
	_bell = node("Bell")
	_bell_at = _bell.position
	for i in 8:
		_arms.append(node("Arm%d" % i))
	_paint = (_bell as MeshInstance3D).mesh.surface_get_material(0).duplicate() as StandardMaterial3D
	(_bell as MeshInstance3D).material_override = _paint
	for arm in _arms:
		(arm as MeshInstance3D).material_override = _paint
	_light = OmniLight3D.new()
	_light.omni_range = 3.2
	_light.position = Vector3(0, 0.1, 0.5)
	_bell.add_child(_light)
	_glow = halo(Vector3(0, 0.15, 0), 2.6, Color(1.0, 0.86, 0.72, 0.34), _bell)
	_halo = (_glow.mesh as QuadMesh).material as StandardMaterial3D


func live(delta: float) -> void:
	var quick := 1.0 - exp(-5.0 * delta)
	_paint.albedo_color = _paint.albedo_color.lerp(COLORS[_color], quick)
	_light.light_color = _light.light_color.lerp(LAMP[_color], quick)
	_bright = lerpf(_bright, 0.0 if _color == COLORS.size() - 1 else 1.0, quick)
	_light.light_energy = 0.9 * _bright
	_halo.albedo_color = Color(_light.light_color.lerp(Color.WHITE, 0.35), 0.34 * _bright)
	_trip = maxf(0.0, _trip - delta)
	var away := smoothstep(0.0, 1.0, minf(_trip, LONG - _trip)) if _trip > 0.0 else 0.0
	var stroke := sin(time * (1.6 + 2.8 * away))
	_bell.scale = Vector3(1.0 - (0.03 + 0.07 * away) * stroke, 1.0 + (0.04 + 0.09 * away) * stroke, 1.0 - (0.03 + 0.07 * away) * stroke)
	var a := (LONG - _trip) * TAU / LONG * 1.5
	_bell.position = _bell_at + Vector3(sin(a) * 0.75, 0.55 + 0.12 * stroke, 0.45 * cos(a)) * away
	_bell.rotation = Vector3(0.10 * cos(a), 0, -0.16 * cos(a)) * away
	for i in 8:
		var out := TAU * (i + 0.5) / 8.0
		var wave := 0.10 * sin(time * 1.5 + i * 0.9) + (0.05 + 0.30 * away) * (0.6 - stroke)
		_arms[i].rotation = Vector3(sin(out) * wave, 0, cos(out) * wave)


func arrive(who: Resident, _slot: Node3D) -> void:
	who.eyes = "happy"
	if _color == COLORS.size() - 1:
		_next()


## A quiet dance with the light, the eyes up.
func at_work(who: Resident, _slot: Node3D, t: float, _delta: float) -> void:
	who.rotate_object_local(Vector3.UP, -0.6)  # so that we see its face
	who.watch = Vector2(0.35 + 0.4 * sin(t * 1.5) if _trip > 0.0 else 0.35, 0.45)
	who.lean = Vector2(-0.06, 0.10 * sin(t * 1.6))
	who.wings = 0.35 + 0.30 * sin(t * 1.6)


func leave(who: Resident, _slot: Node3D) -> void:
	who.watch = Vector2.INF
	who.lean = Vector2.ZERO
	who.wings = 0.0


func _next() -> void:
	_color = (_color + 1) % COLORS.size()
	if _color < COLORS.size() - 1:
		for i in 4:
			twinkle(Vector3(randf_range(-0.7, 0.7), randf_range(1.3, 2.2), 0.4), 0.16)


func play() -> void:
	_next()
	Sounds.play(self, "beep", -16.0, 1.2 if _color < COLORS.size() - 1 else 0.8)
	if _color % 2 == 1 and _trip <= 0.0:
		_trip = LONG
		Sounds.play(self, "pet_jellyfish", -9.0)
		puff(Vector3(0, 1.4, 0), 14, Color("#dff8ff"), 0.05, 1.4, 1.0)
	super()
