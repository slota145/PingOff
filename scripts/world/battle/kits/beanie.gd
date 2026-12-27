extends BattleKitchen
## Beanie: the pompom of her hat on a rubber band. It flies out, comes back and brings the fish that lie on its way. Her star: a huge knitted
## hat blows an ice-cold wind; she turns it by walking, and it blows the snowballs of the others back.

const THROW := {"snow": 8.5, "speed": 4.3, "load": 1.55, "pause": 0.38, "range": 6.6, "aim": "line",
	"throw": [{"do": "shots", "shot": {"way": "boomerang", "look": "beanie_pompom", "fly": 13.0, "size": 0.36, "damage": 1.36, "push": 4.0}}]}
const STAR := {"need": 9.0, "aim": "fan", "reach": 4.8, "long": 1.7, "blocks": [{"do": "own", "times": 8, "every": 0.2}]}
const LOOKS := {"beanie_pompom": ["pompom", 0.30, "roll", ["#ffffff"]]}
const CLIPS: Array[String] = ["hat_wind"]
const THROW_SOUND: Array = ["boing", -15.0, 1.2]
const STAR_SOUND: Array = ["hat_wind", -3.0, 1.0]
const STAR_MOVE := "wind"
const FAR := 5.4
const HALF := 0.55

var _wind := 0.0
var _cold := 0
## Numbers of the fish the pompom is bringing.
var _bag: Array[int] = []
var _hat: Node3D
var _band: MeshInstance3D
var _flakes: CPUParticles3D
var _air: CPUParticles3D
var _age := 9.0
var _end := Vector2.ZERO
var _flying := false


func act(_block: Dictionary, turn: int) -> void:
	if turn == 0:
		_wind = float(STAR.long)
		_cold = 0
	me.sweep = 0.24  # snowballs fly back
	me.sweep_way = me.show_way
	me.sweep_radius = 3.4
	me.sweep_angle = HALF
	for who in enemies():
		var to := who.at - me.at
		if to.length() < FAR * me.star_more and absf(me.show_way.angle_to(to)) < HALF:
			var what := {"slow": 1.2}
			if turn >= 3 and not _cold & (1 << who.index):  # too cold: frozen for a moment
				_cold |= 1 << who.index
				what["freeze"] = 0.8
			battle._touch_with(who, what)
			battle._strike(who, 0.5 * me.star_more, me.show_way, 3.5, me, false)


func fallen() -> void:
	_wind = 0.0
	_bag.clear()


func step(delta: float) -> void:
	if _wind > 0.0:
		_wind -= delta
		if me.want.length_squared() > 0.1 and me.show >= 0.0:
			me.show_way = Vector2.from_angle(rotate_toward(me.show_way.angle(), me.want.angle(), 2.2 * delta))
			me.facing = me.show_way
	_flying = false
	for shot in battle.shots:
		if not shot.alive or shot.owner != me or shot.look != "beanie_pompom":
			continue
		_flying = true
		_end = shot.at
		for one in battle.fishes:
			if one.lying() and not one.number in _bag and one.at.distance_squared_to(shot.at) < 0.8:
				_bag.append(one.number)
	if not _flying:
		_bag.clear()
	for number in _bag:
		var one := battle.fishes[number]
		if one.lying():
			one.at = battle.arena.keep(_end, 0.3)


func ready() -> void:
	_hat = prop("bighat")
	var thread := BattleMeshes._round(0.045, 1.0)
	_band = piece(thread, BattleMeshes.paint())
	(_band.material_override as StandardMaterial3D).vertex_color_use_as_albedo = false
	(_band.material_override as StandardMaterial3D).albedo_color = Color("#e0323c")
	_flakes = spray(snowflake(), 40, 0.62, 1.7, 10.0, 24.0, -0.5, 0.45)
	_air = spray(bead(Color("#e6f8ff"), 0.10, Vector3.ONE), 46, 0.55, 2.2, 11.0, 22.0, 0.5, 0.5)
	_air.particle_flag_align_y = true


func show(delta: float) -> void:
	_age += delta
	_band.visible = _flying and going()
	if _band.visible:
		var from := spot3(me.at + me.facing * 0.35, 0.85)
		var to := spot3(_end, 0.62)
		var way := to - from
		if way.length() > 0.1:
			_band.position = (from + to) * 0.5
			var y := way.normalized()
			var x := y.cross(Vector3.UP).normalized() if absf(y.y) < 0.98 else Vector3.RIGHT
			_band.basis = Basis(x, y * way.length(), x.cross(y)).orthonormalized() * Basis.from_scale(Vector3(1, way.length(), 1))
	var on_ := _wind > 0.0 and going()
	_hat.visible = on_
	_flakes.emitting = on_ and _wind > 0.35
	_air.emitting = _flakes.emitting
	if on_:
		var age := float(STAR.long) - _wind
		var way := me.show_way
		var size := grown(age, STAR.long, 0.3, 0.25)
		_hat.position = spot3(me.at - way * 0.15, 2.05 + 0.06 * sin(_age * 30.0))
		_hat.rotation = Vector3(0.22, atan2(way.x, way.y), 0.04 * sin(_age * 25.0))
		_hat.scale = Vector3.ONE * size * (1.0 + 0.05 * sin(_age * 22.0))
		for drops: CPUParticles3D in [_flakes, _air]:
			drops.position = spot3(me.at + way * 0.5, 1.75)
			drops.direction = Vector3(way.x, -0.2, way.y)


static func move(what: String) -> PenguinMove:
	if what != "wind":
		return null
	var m := PenguinMove.new()  # holds on to the hat above
	m.to(0.12, {"squash": -0.12, "fwd": 0.8}, PenguinMove.OUT)
	m.to(0.14, {"squash": 0.08, "lift": 2.1, "fwd": 0.0, "bend": -0.12, "joy": 1.0, "jaw": 0.7}, PenguinMove.BACK)
	for i in 7:
		m.to(0.09, {"bend": -0.18, "sz": -0.03})
		m.to(0.09, {"bend": -0.10, "sz": 0.0})
	m.rest(0.25)
	return m
