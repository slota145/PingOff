extends BattleKit
## The diver: a slow big bubble with a goldfish in it. Whoever it touches floats up in the bubble for a moment, until it pops.
## His star: a friendly whale jumps out of the snow, splashes everybody and dives again.

const THROW := {"snow": 8.0, "speed": 4.3, "load": 1.75, "pause": 0.40, "range": 8.4, "aim": "line",
	"throw": [{"do": "shots", "shot": {"look": "fishbubble", "fly": 7.6, "size": 0.50, "damage": 1.35, "push": 0.0, "wave": 0.12, "turn": 1.2}}]}
const STAR := {"need": 10.0, "aim": "spot", "reach": 7.0, "long": 0.6, "blocks": [{"do": "own"}]}
const LOOKS := {"fishbubble": ["", 0.5, "face", ["#ffffff"]]}
const SPLATS := {"fishbubble": [Color("#a5e4ff"), "bubble_pop", -13.0, 1.0]}
const CLIPS: Array[String] = ["bubble_blow", "bubble_pop", "whale_call", "whale_splash", "splash"]
const THROW_SOUND: Array = ["bubble_blow", -10.0, 1.0]
const STAR_SOUND: Array = ["whale_call", -3.0, 1.0]
const THROW_MOVE := "blow"
const STAR_MOVE := "call"
## Seconds in the bubble, and seconds nobody gets into the next one.
const LIFT := 0.85
const REST := 3.5
## The whale comes out and dives again at these seconds, so far to both sides of the place; its splash.
const OUT := 0.40
const DIVE := 1.45
const HALF := 1.7
const SPLASH := 2.4

var _up := PackedFloat32Array([0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0])
var _cool := PackedFloat32Array([0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0])
var _age := 9.0
var _spot := Vector2.ZERO
var _side := 1.0
var _bubbles: Array[MeshInstance3D] = []
var _fishes: Array[Node3D] = []
var _was := PackedByteArray([0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0])
var _whale: Node3D
var _tail: Node3D
var _fins: Array[Node3D] = []
var _holes: Array[MeshInstance3D] = []
var _spout: CPUParticles3D
var _shown := 9.0
var _time := 0.0


# --- the rules ---

func touched(shot: BattleShot, who: BattleFighter) -> void:
	if shot.look == "fishbubble" and who.playing() and who.safe <= 0.0 and _cool[who.index] <= 0.0:
		who.frozen = LIFT
		_up[who.index] = LIFT
		_cool[who.index] = REST


func act(_block: Dictionary, _turn: int) -> void:
	_side = 1.0 if me.show_way.x >= 0.0 else -1.0  # always from the side: one sees the whole whale
	_spot = battle.arena.keep_in(me.at + me.show_way * me.show_far, 0.5)
	_age = 0.0


func fallen() -> void:
	_age = 9.0


func step(delta: float) -> void:
	for i in battle.fighters.size():
		_up[i] = maxf(0.0, _up[i] - delta) if battle.fighters[i].playing() and battle.fighters[i].frozen > 0.0 else 0.0
		_cool[i] = maxf(0.0, _cool[i] - delta)
	if _age > DIVE + 1.0:
		return
	var before := _age
	_age += delta
	for one: Array in [[OUT, -HALF], [DIVE, HALF]]:
		if before < float(one[0]) and _age >= float(one[0]):
			var at := _spot + Vector2(_side * float(one[1]), 0)
			for who in enemies():
				if who.at.distance_to(at) < SPLASH * me.star_more:
					battle._touch_with(who, {"slow": 1.0})
					battle._strike(who, 2.0 * me.star_more, who.at - at, 7.0, me, false)


# --- the pictures ---

func ready() -> void:
	for i in battle.fighters.size():
		_bubbles.append(piece(_thin("soapbubble")))
		var fish := prop("fish")
		_fishes.append(fish)
	_whale = prop("whale")
	_tail = _whale.find_child("Tail") as Node3D
	_fins.assign([_whale.find_child("FinL"), _whale.find_child("FinR")])
	for i in 2:
		_holes.append(piece(BattleMeshes.disc(0.0, 0.18, 28), BattleMeshes.film(Color("#4fb4ee"))))
	_spout = CPUParticles3D.new()
	_spout.mesh = Puff.ball(Color("#8fdcff"), 0.10)
	_spout.amount = 40
	_spout.lifetime = 0.7
	_spout.emitting = false
	_spout.direction = Vector3.UP
	_spout.spread = 24.0
	_spout.initial_velocity_min = 3.0
	_spout.initial_velocity_max = 5.5
	_spout.gravity = Vector3(0, -10, 0)
	_spout.scale_amount_min = 0.6
	_spout.scale_amount_max = 1.5
	_spout.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	field.add_child(_spout)


func show(delta: float) -> void:
	_time += delta
	var on := not battle.over
	for i in battle.fighters.size():
		_float(i, on and _up[i] > 0.0, delta)
	var age := _age if on else 9.0
	for i in 2:
		var from := 0.0 if i == 0 else DIVE - 0.35
		var wide := smoothstep(from, from + 0.35, age) * (1.0 - smoothstep(from + 0.8, from + 1.3, age))
		_holes[i].visible = wide > 0.02
		_holes[i].position = Vector3(_spot.x + _side * HALF * (i * 2 - 1), 0.055, _spot.y)
		_holes[i].scale = Vector3(1.5, 1, 1.1) * maxf(0.02, wide)
	for one: float in [OUT, DIVE]:
		if _shown < one and age >= one and age < 5.0:
			_splash(_spot + Vector2(_side * (-HALF if one == OUT else HALF), 0), one == OUT)
	_shown = age
	var t := (age - OUT + 0.12) / (DIVE - OUT + 0.24)
	_whale.visible = t > 0.0 and t < 1.0
	_spout.emitting = t > 0.12 and t < 0.75
	if not _whale.visible:
		return
	var high := -1.7 + 4.0 * sin(t * PI)
	var climb := 4.0 * PI * cos(t * PI) / (HALF * 2.6)
	_whale.position = Vector3(_spot.x + _side * HALF * 1.3 * (t * 2.0 - 1.0), high, _spot.y)
	_whale.rotation = Vector3(0, _side * (PI / 2.0 - 0.45), 0)  # a little towards the player
	_whale.rotate_object_local(Vector3.RIGHT, -clampf(atan(climb) * 0.8, -0.75, 1.0))
	_whale.rotate_object_local(Vector3.BACK, -_side * 0.5)  # its face to the player
	_whale.scale = Vector3.ONE * 1.05
	_tail.rotation.x = 0.45 * sin(_time * 13.0)
	_fins[0].rotation.z = 0.5 * sin(_time * 11.0)
	_fins[1].rotation.z = -_fins[0].rotation.z
	_spout.position = _whale.to_global(Vector3(0, 0.95, 0.65)) if _whale.is_inside_tree() else Vector3.ZERO


## Up and down in the bubble, the fish swims round the guest.
func _float(i: int, on: bool, _delta: float) -> void:
	var who := battle.fighters[i]
	var bubble := _bubbles[i]
	var fish := _fishes[i]
	if not on:
		if _was[i] == 1:
			_was[i] = 0
			bubble.hide()
			fish.hide()
			if who.playing():
				effects.puff(Vector3(who.at.x, 1.0, who.at.y), Color("#a5e4ff"), 0.08, 3.6, 0.5, true, 180.0)
				sound("bubble_pop", -9.0, 0.9, 45, who.at)
		return
	_was[i] = 1
	var t := 1.0 - _up[i] / LIFT
	var high := 0.95 * sin(minf(1.0, t * 1.15) * PI * 0.5) * (1.0 - smoothstep(0.88, 1.0, t))
	actors[i]._ice.hide()
	actors[i].penguin.position.y = high
	actors[i].penguin.lean.y = 0.3 * sin(_time * 7.0)
	bubble.visible = actors[i].visible
	fish.visible = actors[i].visible
	bubble.position = Vector3(who.at.x, high + 0.78, who.at.y)
	bubble.scale = Vector3(1.0 + 0.05 * sin(_time * 15.0), 1.0 - 0.05 * sin(_time * 15.0), 1.0) * 2.05 * minf(1.0, 0.4 + t * 6.0)
	var turn := _time * 7.0 + i
	fish.position = Vector3(who.at.x + cos(turn) * 0.72, high + 0.8 + 0.2 * sin(_time * 5.0), who.at.y + sin(turn) * 0.72)
	fish.rotation = Vector3(-PI / 2.0, 0, -turn - PI / 2.0)
	fish.scale = Vector3.ONE * 0.6


func _splash(at: Vector2, first: bool) -> void:
	effects.puff(Vector3(at.x, 0.2, at.y), Color("#6fcaf7"), 0.17, 8.5, 0.95, true, 50.0)
	effects.puff(Vector3(at.x, 0.2, at.y), Color("#e8f8ff"), 0.15, 6.5, 0.8, true, 78.0)
	effects.ring(at, SPLASH, Color("#7fd2ff"), 0.6)
	effects.ring(at, SPLASH * 0.6, Color.WHITE, 0.45)
	sound("splash" if first else "whale_splash", -9.0 if first else -4.0, 0.8 if first else 1.0, 100, at)


## One mesh; its bubble is so thin that one sees well what is in it.
static func _thin(model: String) -> ArrayMesh:
	var out := BattleMeshes._merge(BattleModel.make(model))
	for i in out.get_surface_count():
		var look := out.surface_get_material(i) as StandardMaterial3D
		if look and look.resource_name == "bubble":
			look.albedo_color.a = 0.30
			look.rim_enabled = true
			look.rim = 1.0
			look.render_priority = 1
	return out


static func mesh(_look: String) -> Mesh:
	return _thin("bubblefish")


static func move(what: String) -> PenguinMove:
	var m := PenguinMove.new()
	match what:
		"blow":  # a deep breath, and pfff
			m.to(0.05, {"bend": 0.22, "reach": 0.12, "jaw": 0.9, "fwd": 1.1, "lift": 0.5}, PenguinMove.OUT)
			m.wait(0.22)
			m.rest(0.22, PenguinMove.BACK)
		"call":  # both wings at the beak: come, whale! And he claps
			m.to(0.12, {"fwd": 2.0, "lift": 1.0, "nod": -0.35, "bend": -0.15, "jaw": 1.0}, PenguinMove.OUT)
			m.wait(0.35)
			m.to(0.14, {"fwd": 0.2, "lift": 1.8, "nod": -0.1, "bend": 0.0, "joy": 1.0}, PenguinMove.BACK)
			for i in 4:
				m.to(0.10, {"y": 0.16}, PenguinMove.OUT)
				m.to(0.10, {"y": 0.0}, PenguinMove.IN)
			m.rest(0.25)
		_:
			return null
	return m
