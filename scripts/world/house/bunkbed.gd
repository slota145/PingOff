extends Furniture
## The bunk bed: two sleepers under two quilts, a shaky ladder, and pillows that change places in a storm of feathers.

const FEATHER := Color("#fffaf0")
const BETWEEN := 1.16
## Wider ones do not fit under the upper bed.
const WIDE := 0.47

var _ladder: Node3D
var _pillow: Array[Node3D] = []
var _rest: Array[Vector3] = []
var _flat: Array[Node3D] = []
var _full: Array[Node3D] = []
var _low: Array[float] = []
var _shake := 0.0
## 1 -> 0 while the pillows fly to the other bed.
var _fight := 0.0
var _snore := 2.0


func setup() -> void:
	stay = Vector2(9.0, 15.0)
	_ladder = node("Ladder")
	for i in 2:
		_pillow.append(node("Pillow%d" % i))
		_rest.append(_pillow[i].position)
		_flat.append(node("Quilt%d" % i))
		_full.append(node("QuiltUp%d" % i))
		_full[i].hide()
		_low.append(_full[i].position.z)


func use(who: Resident, slot: Node3D, hurry := false) -> void:
	if slot == lies[0] and float(Penguin.SHAPES[who.species]["body"].x) > WIDE:
		if user_of(lies[1]):
			return  # it finds something else to do
		slot = lies[1]
	super(who, slot, hurry)


func live(delta: float) -> void:
	var sleepers := 0
	for i in 2:
		var who := user_of(lies[i])
		var asleep := who != null and who.stance == "lie"
		_flat[i].visible = not asleep
		_full[i].visible = asleep
		if asleep:
			sleepers += 1
			var fat: float = Penguin.SHAPES[who.species]["body"].x
			var up := clampf(fat / 0.43 * 1.12, 1.0, 1.28 if i == 1 else 1.13)
			_full[i].scale = Vector3(1.0, up + 0.03 * sin(time * 1.5 + i * 2.0), 1.0)
			_full[i].position.z = _low[i] + 0.6 * (up - 1.0)  # not over the beak
	_shake = move_toward(_shake, 0.0, delta * 0.9)
	_ladder.rotation = Vector3(0.05 * _shake * sin(time * 27.0), 0, 0.06 * _shake * sin(time * 34.0))
	if _fight > 0.0:
		_fight = maxf(0.0, _fight - delta / 1.5)
		# up and down again: over to the other bed, and home
		var gone := sin((1.0 - _fight) * PI)
		for i in 2:
			var side := 1.0 if i == 0 else -1.0
			_pillow[i].position = _rest[i] + Vector3(side * 1.25 * sin(gone * PI) + side * 0.12 * gone, side * BETWEEN * gone, 0.15 * gone)
			_pillow[i].rotation.z = side * TAU * (1.0 - _fight)
	if sleepers > 0:
		_snore -= delta
		if _snore <= 0.0:
			_snore = 2.6
			puff(Vector3(0.1, 2.35 if user_of(lies[1]) else 1.2, -0.75), 2, Color("#dff1ff"), 0.07, 0.8, 0.8)


func arrive(who: Resident, slot: Node3D) -> void:
	_shake = 0.6
	Sounds.play(self, "coo", -12.0, who.pitch * 0.9)
	puff(to_local(slot.global_position) + Vector3(0, 0.4, -0.7), 10, FEATHER, 0.05, 1.6, -2.5)


func at_work(who: Resident, slot: Node3D, t: float, _delta: float) -> void:
	who.eyes = "happy" if _fight > 0.0 else "sleep"
	if slot == lies[1] and t > 1.0:  # the upper one is a restless sleeper
		who.rotate_object_local(Vector3.FORWARD, 0.10 * sin(t * 0.8))


func play() -> void:
	_shake = 1.0
	if _fight <= 0.0:
		_fight = 1.0
		Sounds.play(self, "boing", -11.0, 0.8)
		Sounds.play(self, "creak", -16.0, 1.5)
		var burst := create_tween()
		burst.tween_interval(0.72)
		burst.tween_callback(func() -> void:
			Sounds.play(self, "shake", -13.0, 0.9)
			puff(Vector3(0.6, 1.5, 0), 22, FEATHER, 0.05, 2.6, -1.6)
			puff(Vector3(-0.6, 1.5, 0), 22, FEATHER, 0.05, 2.6, -1.6))
	super()
	invite(true)  # there is room for two
