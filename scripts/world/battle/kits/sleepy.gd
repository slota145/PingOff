extends BattleKitchen
## Sleepy: a pillow flies high over the walls; feathers everywhere, and whoever is near yawns and gets slow. His star: a cloud with the moon
## floats from enemy to enemy, and under it everybody falls asleep for a moment.

const THROW := {"snow": 8.5, "speed": 4.0, "load": 1.68, "pause": 0.42, "range": 8.0, "aim": "spot",
	"throw": [{"do": "shots", "shot": {"way": "lob", "look": "sleepy_pillow", "fly": 9.0, "size": 0.50, "damage": 1.6, "splash": 1.15, "slow": 1.5, "push": 2.0}}]}
const STAR := {"need": 10.0, "aim": "spot", "reach": 7.0, "long": 0.6, "blocks": [{"do": "own"}]}
const LOOKS := {"sleepy_pillow": ["softpillow", 0.36, "spin", ["#ffd3e6", "#cfe0ff", "#fff1c0"]]}
const SPLATS := {"sleepy_pillow": [Color("#ffffff"), "pillow_puff", -10.0, 1.0]}
const CLIPS: Array[String] = ["pillow_puff", "dream_cloud"]
const THROW_SOUND: Array = ["throw", -13.0, 0.75]
const STAR_SOUND: Array = ["dream_cloud", -3.0, 1.0]
const STAR_MOVE := "raise"
const LONG := 3.4
const WIDE := 1.75

var _at: Vector2
var _left := 0.0
var _slept := 0
var _under := PackedFloat32Array([0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0])
var _yawns := PackedFloat32Array([0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0])
## Where the last pillow has burst, for the feathers.
var _burst_at := Vector2.INF
var _cloud: Node3D
var _shade: MeshInstance3D
var _letters: Array[Node3D] = []
var _feathers: CPUParticles3D
var _dust: CPUParticles3D
var _time := 0.0


func act(_block: Dictionary, _turn: int) -> void:
	_at = aimed()
	_left = LONG
	_slept = 0
	_under.fill(0.0)


func fallen() -> void:
	_left = 0.0


func burst(shot: BattleShot) -> void:
	_burst_at = shot.at
	for who in enemies():
		if who.at.distance_to(shot.at) < shot.splash and who.slow > 0.0:
			_yawns[who.index] = who.slow


func step(delta: float) -> void:
	for i in battle.fighters.size():
		_yawns[i] = maxf(0.0, _yawns[i] - delta) if battle.fighters[i].playing() else 0.0
	if _left <= 0.0:
		return
	_left -= delta
	if LONG - _left < 0.35:
		return
	var next: BattleFighter = null
	var least := 8.0
	for who in enemies():
		if _slept & (1 << who.index):
			continue
		var far := who.at.distance_to(_at)
		if far < least:
			least = far
			next = who
		if far < WIDE * me.star_more and _left > 0.2:
			_under[who.index] += delta
			if _under[who.index] > 0.28 and who.safe <= 0.0:
				_slept |= 1 << who.index
				battle._touch_with(who, {"sleep": 1.2, "slow": 2.0})
				battle._strike(who, 1.8 * me.star_more, Vector2.ZERO, 0.0, me, false)
	if next:
		_at = _at.move_toward(next.at, 2.6 * delta)


func ready() -> void:
	_cloud = prop("dreamcloud")
	_shade = piece(BattleMeshes.disc(0.0, 0.5, 26), BattleMeshes.film(Color(0.45, 0.35, 0.85, 0.42)))
	for i in battle.fighters.size() * 2:
		_letters.append(prop("zzz"))
	_feathers = spray(bead(Color("#ffffff"), 0.10, Vector3(0.55, 0.25, 1.5)), 22, 1.5, 1.2, 3.4, 80.0, -2.2, 0.3)
	_feathers.one_shot = true
	_feathers.explosiveness = 1.0
	_feathers.damping_min = 2.0
	_feathers.damping_max = 3.0
	_dust = spray(BattleMeshes.star_shape(0.13, 0.03), 14, 1.1, 1.0, 0.8, 180.0, -1.2, 1.2)
	_dust.color = Color("#ffe27a")


func show(delta: float) -> void:
	_time += delta
	if _burst_at != Vector2.INF:
		_feathers.position = spot3(_burst_at, 0.5)
		_feathers.restart()
		_burst_at = Vector2.INF
	var on_ := _left > 0.0 and going()
	_cloud.visible = on_
	_shade.visible = on_
	_dust.emitting = on_ and _left > 0.5
	if on_:
		var size := grown(LONG - _left, LONG, 0.35, 0.35)
		_cloud.position = spot3(_at, 2.35 + 0.10 * sin(_time * 3.0))
		_cloud.scale = Vector3.ONE * size * 0.95
		_cloud.rotation = Vector3(-0.18, 0.12 * sin(_time * 2.0), 0.05 * sin(_time * 2.6))
		_shade.position = spot3(_at, 0.06)
		_shade.scale = Vector3(WIDE, 1, WIDE) * size
		_dust.position = spot3(_at, 2.0)
	for i in battle.fighters.size():
		var who := battle.fighters[i]
		var tired := (_yawns[i] > 0.0 or who.asleep > 0.0 and who.team != me.team and _slept & (1 << i)) and who.playing() and who.visible
		for k in 2:
			var letter := _letters[i * 2 + k]
			letter.visible = tired
			if tired:
				var t := fposmod(_time * 0.9 + k * 0.5 + i * 0.3, 1.0)
				letter.position = spot3(who.at + Vector2(0.25 + 0.35 * t, 0.0), 1.45 + 0.95 * t)
				letter.scale = Vector3.ONE * (0.45 + 0.85 * t) * minf(1.0, (1.0 - t) * 5.0)
				letter.rotation = Vector3(-0.5, 0, 0.25 * sin(_time * 4.0 + k))


static func move(what: String) -> PenguinMove:
	return gesture(what)
