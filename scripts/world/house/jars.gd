extends FurnitureStory
## Fish in jars. Tapped: the lids hop, and all the fish leap over into the next jar.

const LONG := 2.4

var _lids: Array[Node3D] = []
var _fish: Array[Node3D] = []
var _middle: Array[Vector3] = []
## Which jar a fish lives in now.
var _home: Array[int] = [0, 1, 2, 3, 4, 5]
var _glad := 0.0
var _swim := 0.0


func setup() -> void:
	stay = Vector2(4.5, 7.0)
	for i in 6:
		_lids.append(part("Lid%d" % i))
		_fish.append(part("Fish%d" % i))
		_middle.append(_lids[i].position + Vector3(0, -0.16, 0.03))


func live(delta: float) -> void:
	_glad = move_toward(_glad, 1.0 if used() else 0.0, delta)
	_swim += delta * (0.8 + 1.4 * _glad)
	for i in 6:
		var from := _home[i]
		var goal := (from + 1) % 6
		var go := way(0.35 + 0.16 * from, 1.25 + 0.16 * from) if telling(LONG) else 0.0
		var angle := _swim * (1.0 + 0.13 * i) + i * 1.9
		var round_ := Vector3(0.028 * sin(angle), 0.028 * sin(_swim * 1.7 + i), 0.035 * cos(angle))
		if go > 0.0:  # up, out in front of the shelf, and down into the next jar
			var bow := 4.0 * go * (1.0 - go)
			_fish[i].position = _middle[from].lerp(_middle[goal], smoothstep(0.15, 0.85, go)) + Vector3(0, 0.30 * bow, 0.62 * smoothstep(0.0, 0.3, go) * (1.0 - smoothstep(0.7, 1.0, go))) + round_ * (1.0 - bow)
			_fish[i].rotation = Vector3(0, 0, -TAU * go)
		else:
			_fish[i].position = _middle[from] + round_
			_fish[i].rotation = Vector3(0, 0.55 * sin(angle), 0.12 * sin(_swim * 1.7 + i))
	for i in 6:
		var up := 0.0
		if telling(LONG):  # opens for the one that leaves and shuts behind the one that comes
			up = 0.12 * swell(0.2 + 0.16 * i, 0.75 + 0.16 * i, 0.12) + 0.12 * swell(0.9 + 0.16 * posmod(i - 1, 6), 1.35 + 0.16 * posmod(i - 1, 6), 0.12)
		_lids[i].position = rest[_lids[i]] + Vector3(0, up, -0.05 * up / 0.12)
		_lids[i].rotation.x = -4.0 * up
		if past(0.35 + 0.16 * i):
			Sounds.play(self, "splash", -17.0, 1.5 + 0.12 * i)
			puff(_middle[i] + Vector3(0, 0.2, 0.2), 6, Color("#c6ecff"), 0.03, 2.0)
	if past(LONG):  # everybody has a new home
		for i in 6:
			_home[i] = (_home[i] + 1) % 6


func at_work(who: Resident, _slot: Node3D, t: float, delta: float) -> void:
	who.lean.x = 0.10 * minf(1.0, t)
	if beat(t, delta, 2.4, 1.2):
		var i := randi() % 6
		if not telling(LONG):
			puff(_middle[i] + Vector3(0, 0.12, 0.17), 3, Color("#e2f7ff"), 0.022, 0.6, 0.4)
			Sounds.play(self, "bubbles", -19.0, 1.5)
		who.trick("wave" if randf() < 0.5 else "admire")


func play() -> void:
	if not telling(LONG):
		begin()
	super()
	invite(true)
