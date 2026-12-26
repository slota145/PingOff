extends Walker
## A white hare: hops everywhere, washes its long ears, stands up to look round. Tapped: a chain of great zigzag leaps.

const HOP := 0.44

var _beat_of_hop := 0.0
var _dash := 1.0
## The places of the leaps, the first one is where it started.
var _leaps := PackedVector3Array()


func setup() -> void:
	radius = 0.30
	tall = 0.55
	gait = 1.0
	super()


func walk(way: PackedVector3Array, speed: float) -> void:
	super(way, speed)
	_dash = speed


func whim() -> void:
	var roll := randf()
	if roll < 0.28:
		begin("wash", 4.6)
	elif roll < 0.42:
		begin("sit", randf_range(2.5, 4.5))
	elif roll < 0.56 and visit():
		pass
	elif roll < 0.82:
		rest_somewhere("sit", 3.0)
	else:
		rest_somewhere("rest", 11.0)


func trick() -> void:
	var map := enclosure.map
	var ahead := randf() * TAU
	var way := PackedVector3Array([position])
	for i in 5:
		var here := way[-1]
		var best := here
		var most := -INF
		for k in 12:
			var turn := ahead + (0.95 if i % 2 == 0 else -0.95) + randf_range(-0.3, 0.3) + (0.0 if k < 5 else randf_range(-PI, PI))
			var long := randf_range(1.0, 1.7) if k < 8 else randf_range(0.5, 0.9)
			var to := here + Vector3(sin(turn), 0, cos(turn)) * long
			if not map.is_free(to) or not map.is_free(here.lerp(to, 0.35)) or not map.is_free(here.lerp(to, 0.7)):
				continue
			var good := long - (0.0 if k < 5 else 0.8)
			for who in enclosure.residents:
				if who.position.distance_to(to) < 0.8:
					good -= 1.0
			if good > most:
				most = good
				best = to
		best.y = map.height_at(best)
		way.append(best)
	begin("zigzag", HOP * 5.0 + 0.9)
	_leaps = way


func live(delta: float) -> void:
	if going() and doing != "zigzag":
		var before := _beat_of_hop
		_beat_of_hop = fposmod(_beat_of_hop + delta * 2.7, 1.0)
		_speed = _dash * (1.45 if _beat_of_hop < 0.62 else 0.25)
		if _beat_of_hop < before:
			puff(3, Vector3(0, 0, -0.12), 1.0)
	else:
		_beat_of_hop = 0.99
	super(delta)
	if doing != "zigzag" or _leaps.size() < 2:
		return
	if clock >= HOP * (_leaps.size() - 1):
		position = _leaps[-1]
		return
	var i := int(clock / HOP)
	var t := fposmod(clock, HOP) / HOP
	var gap := _leaps[i + 1] - _leaps[i]
	position = _leaps[i].lerp(_leaps[i + 1], t) + Vector3.UP * sin(t * PI) * (0.35 + gap.length() * 0.30)
	if gap.length() > 0.1:
		rotation.y = lerp_angle(rotation.y, atan2(gap.x, gap.z), 1.0 - exp(-22.0 * delta))
	if passed(i * HOP):
		say("jump", -14.0, 1.35 + i * 0.09)
		puff(12)


func pose(delta: float) -> void:
	var breath := sin(time * 5.0)
	body.to_size = Vector3(1.0 + breath * 0.008, 1.0 + breath * 0.014, 1.0)
	# the nose never rests
	head.to_turn = Vector3(_gaze.y + 0.025 * sin(time * 23.0) * clampf(sin(time * 1.1) * 3.0, 0.0, 1.0), _gaze.x, sin(time * 0.9) * 0.05)
	tail.to_turn.x = 0.25 * sin(time * 20.0) * clampf(sin(time * 0.9) * 4.0 - 3.0, 0.0, 1.0)
	for i in 2:
		var s := 1.0 - 2.0 * i
		ears[i].to_turn = Vector3(-0.10 + 0.05 * sin(time * 1.6 + i), 0.5 * maxf(0.0, sin(time * 1.2 + i * 2.4) - 0.8) * 5.0 * s, 0)
	if going():
		_hop(_beat_of_hop / 0.62, 0.085)
	match doing:
		"sit":
			_stand_tall(hump(0.0, 0.4, lasts - 0.4, lasts))
		"wash":
			face_player(delta, 0.4)
			_wash()
		"rest":
			_loaf()
		"zigzag":
			if clock < HOP * 5.0:
				quick = 30.0
				_hop(fposmod(clock, HOP) / HOP, 0.02)
				eyes = "happy"
			else:
				_stand_tall(hump(HOP * 5.0, HOP * 5.0 + 0.2, lasts - 0.2, lasts))
		"leap":
			fly()
			for i in 2:
				ears[i].to_turn.x = -0.9


## One hop, t = 0..1 in the air, more = on the snow.
func _hop(t: float, high: float) -> void:
	var up := sin(clampf(t, 0.0, 1.0) * PI)
	var reach := cos(clampf(t, 0.0, 1.0) * PI)
	quick = maxf(quick, 22.0)
	body.to_shift.y = up * high - (0.02 if t > 1.0 else 0.0)
	body.to_turn.x = -0.42 * reach * up - 0.10 * up
	rear.to_turn.x = 0.35 * reach * up
	head.to_turn.x += 0.3 * reach * up
	for i in 2:
		paws[i].to_shift = Vector3(0, up * (high + 0.035), 0.085 * up * (0.6 - reach))
		paws[i + 2].to_shift = Vector3(0, up * (high + 0.02), -0.075 * up * (reach + 0.35))
		paws[i + 2].to_turn.x = 0.9 * up * maxf(0.0, reach + 0.2)
		ears[i].to_turn.x = -0.55 * up - 0.15
	if high < 0.05:  # a great leap: stretched long
		loose.fill(1.0 if up > 0.25 else 0.0)
	if t > 1.0:
		body.to_size = Vector3(1.05, 0.93, 1.03)


## On the hind legs, the front paws on the chest.
func _stand_tall(up: float) -> void:
	body.to_turn.x = -1.0 * up
	body.to_shift = Vector3(0, 0.055, -0.035) * up
	rear.to_turn.x = 0.45 * up
	head.to_turn.x += 0.80 * up
	if up > 0.05:
		loose[0] = 1.0
		loose[1] = 1.0
	for i in 2:
		paws[i].to_shift = Vector3(-0.012 * (1.0 - 2.0 * i), 0.035, 0.030) * up
		paws[i].to_turn.x = 1.1 * up
		ears[i].to_turn.x = 0.05


## Pulls one ear down after the other and strokes it with both paws, then the face.
func _wash() -> void:
	var up := hump(0.0, 0.4, 4.2, 4.6)
	_stand_tall(up)
	var side := 1 if clock > 2.1 else 0
	var s := 1.0 - 2.0 * side
	var on := hump(0.4, 0.7, 1.8, 2.1) + hump(2.2, 2.5, 3.6, 3.9)
	var rub := sin(clock * 15.0)
	ears[side].to_turn = Vector3(2.15 + 0.10 * rub, 0.55 * s, -0.10 * s).lerp(ears[side].to_turn, 1.0 - on)
	head.to_turn += Vector3(0.10, -0.12 * s, -0.22 * s) * on
	for i in 2:
		var p := 1.0 - 2.0 * i
		paws[i].to_shift = paws[i].to_shift.lerp(Vector3(-0.030 * p + 0.055 * s, 0.150 + 0.035 * rub, 0.115), on)
		paws[i].to_turn.x = lerpf(paws[i].to_turn.x, -0.4, on)
	if on > 0.5:
		eyes = "happy"
	quick = 20.0


func _loaf() -> void:
	body.to_shift = Vector3(0, -0.030, 0)
	body.to_size.y += 0.02 * sin(time * 1.8)
	head.to_shift = Vector3(0, -0.040, -0.030)
	head.to_turn = Vector3(0.05, _gaze.x * 0.2, 0.05)
	for i in 2:
		paws[i].to_shift = Vector3(0, -0.004, 0.030)
		ears[i].to_turn = Vector3(-1.25 + 0.04 * sin(time * 1.8), 0.15 * (1.0 - 2.0 * i), 0)
	if clock > 1.0:
		eyes = "shut"
