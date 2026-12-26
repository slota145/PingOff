extends Buddy
## A baby seal: shuffles on its belly like a caterpillar, lies on its back, claps, goes for a swim. Tapped: claps and balances a ball on
## its nose.

const BALL := preload("res://assets/models/pets/seal_ball.glb")
## One hump of the caterpillar.
const STRIDE := 0.34
## How deep it lies in the water.
const DEEP := 0.19

var _rear: Limb
var _fins: Array[Limb] = []
var _tails: Array[Limb] = []
var _ball: Node3D
## In the water, or on the way into it.
var _wet := false
var _spin := 9.0


func setup() -> void:
	radius = 0.5
	tall = 0.65
	gait = 0.55
	super()


func parts() -> void:
	super()
	_rear = limb("Rear")
	for side: String in ["L", "R"]:
		_fins.append(limb("Flipper" + side))
		_tails.append(limb("Tail" + side))


func whim() -> void:
	var roll := randf()
	if roll < 0.20 and not enclosure.building:
		_to_the_water()
	elif roll < 0.36:
		begin("back", 5.0)
	elif roll < 0.46:
		begin("clap", 2.0)
	elif roll < 0.60 and visit():
		pass
	else:
		rest_somewhere("rest", 9.0)


func trick() -> void:
	if _wet:
		_spin = 0.0
		enclosure.splash(position)
	else:
		begin("ball", 5.6)


# --- swimming ---

func _to_the_water() -> void:
	var land_number := enclosure.map.land_at(position)
	go_and(enclosure.map.banks[land_number][0], gait * 1.2, "jump in", 0.4)


func live(delta: float) -> void:
	if doing == "jump in" and clock > 0.35:
		if watching() or enclosure.building:
			begin("look", 1.0)
			return
		leap(enclosure.map.banks[enclosure.map.land_at(position)][1] - Vector3(0, DEEP, 0), 0.7)
		_wet = true
	elif _wet and doing == "leap":
		enclosure.splash(position)
		begin("swim", 60.0)
		_again = false
		var map := enclosure.map
		var laps := PackedVector3Array()
		for i in randi_range(3, 5):
			laps.append(Vector3(randf_range(map.laps.position.x, map.laps.end.x), map.water - DEEP, randf_range(map.laps.position.y, map.laps.end.y)))
		laps.append(map.banks.pick_random()[1] - Vector3(0, DEEP, 0))
		walk(laps, 0.95)
	elif _wet and doing == "swim" and not going():
		var map := enclosure.map
		var out := 0
		for i in map.banks.size():
			if map.banks[i][1].distance_to(position) < map.banks[out][1].distance_to(position):
				out = i
		enclosure.splash(position)
		leap(map.banks[out][0], 0.75)
	else:
		if going():  # in jerks, like a caterpillar
			_speed = gait * (0.55 + 1.3 * maxf(0.0, sin(walked / STRIDE * TAU + 0.3)))
		super(delta)


func leap(to: Vector3, seconds := 0.8) -> void:
	_wet = false
	super(to, seconds)


func land() -> void:
	super()
	if doing == "idle":
		begin("shake", 0.9)


func settle_down(delta: float) -> void:
	if not _wet:
		super(delta)


func patient() -> bool:
	return super() and not _wet


# --- poses ---

func pose(delta: float) -> void:
	var breath := sin(time * 2.0)
	body.to_size = Vector3(1.0 + breath * 0.010, 1.0 + breath * 0.014, 1.0)
	head.to_turn = Vector3(_gaze.y, _gaze.x * 0.75, 0.05 * sin(time * 0.9))
	_rear.to_turn.y = 0.10 * sin(time * 1.1)
	for i in 2:
		var s := 1.0 - 2.0 * i
		_fins[i].to_turn.y = 0.10 * s * sin(time * 1.3 + i)
		_tails[i].to_turn = Vector3(0.12 * sin(time * 2.0 + i), 0.10 * s + 0.12 * s * sin(time * 1.5), 0)
	match doing:
		"rest":
			_nap()
		"back":
			_on_the_back()
		"clap":
			_rear_up(hump(0.0, 0.3, 1.7, 2.0))
			_clap(hump(0.2, 0.4, 1.6, 1.8))
		"ball":
			face_player(delta, 0.35)
			_juggle()
		"shake":
			var on := hump(0.0, 0.1, 0.7, 0.9)
			body.to_turn.z = 0.14 * sin(clock * 38.0) * on
			head.to_turn.z = 0.28 * sin(clock * 38.0 - 0.7) * on
			quick = 40.0
			eyes = "happy"
			if passed(0.15):
				say("shake", -15.0, 1.2)
				if not unseen:
					Puff.burst(enclosure, position + Vector3(0, 0.4, 0), 14, 80.0, 2.4)
		"swim":
			_swim(delta)
		"leap":
			body.to_turn.x = lerpf(-0.55, 0.7, clampf(clock / 0.7, 0.0, 1.0))
			_rear.to_turn.x = 0.35
			head.to_turn = Vector3(-0.2, 0, 0)
			for i in 2:
				_fins[i].to_turn = Vector3(0.6, 0, (1.0 - 2.0 * i) * 0.8)
			eyes = "happy"
		_:
			_shuffle()


## The chest goes up and forward, falls, and the behind is drawn after it in a hump.
func _shuffle() -> void:
	if pace < 0.01:
		return
	var p := walked / STRIDE * TAU
	var up := maxf(0.0, sin(p)) * pace
	var hump_ := maxf(0.0, sin(p - 2.0)) * pace
	body.to_turn.x = (-0.26 * up + 0.08 * hump_)
	body.to_shift = Vector3(0, 0.045 * up + 0.035 * hump_, 0.055 * sin(p + 0.4) * pace)
	body.to_size += Vector3(0.05 * hump_, -0.04 * up + 0.05 * hump_, 0.06 * up - 0.07 * hump_)
	_rear.to_turn.x = 0.20 * up - 0.42 * hump_
	head.to_turn.x += 0.20 * up - 0.12 * hump_
	for i in 2:
		_fins[i].to_turn = Vector3(-0.55 * cos(p) * pace, 0, (1.0 - 2.0 * i) * 0.25 * up)
		_tails[i].to_turn.x = -0.35 * hump_ + 0.2


func _nap() -> void:
	var on := span(0.2, 1.0)
	var slow := sin(time * 1.5)
	head.to_shift = Vector3(0, -0.13, 0.07) * on
	head.to_turn = Vector3(0.15, 0.2, 0.16) * on
	body.to_size = Vector3(1.03 + slow * 0.012, 0.95 + slow * 0.025, 1.0)
	for i in 2:
		_fins[i].to_turn.y = (1.0 - 2.0 * i) * -0.35 * on
	if clock > 1.0:
		eyes = "shut"


## Rolls onto its back, pats its belly.
func _on_the_back() -> void:
	var over := span(0.2, 0.9) * 0.5 + span(4.2, 4.8) * 0.5
	var on := hump(0.5, 1.0, 4.1, 4.5)
	tumble(Vector3(0, 0, over * TAU + 0.10 * sin(time * 2.4) * on), 0.205, Vector3(0, 0.02 * on + 0.05 * sin(over * TAU) * sin(over * TAU), 0))
	head.to_turn = Vector3(0.45, 0.25 * sin(time * 1.6), 0) * on
	head.to_shift = Vector3(0, -0.11, 0.02) * on  # not into the snow
	_rear.to_turn = Vector3(0.25 + 0.12 * sin(time * 3.0), 0, 0) * on
	for i in 2:
		var s := 1.0 - 2.0 * i
		_fins[i].to_turn = Vector3(0, 0, -s * (0.75 + 0.45 * maxf(0.0, sin(time * 7.0 + i * PI)))) * on
	if on > 0.4:
		eyes = "happy"
	if passed(0.7) or passed(4.6):
		puff(12)
	if clock > 4.85:
		whole.put(Vector3.ZERO, whole.shift)


## The chest up in the air, the weight on the behind.
func _rear_up(on: float) -> void:
	body.to_turn.x = -0.62 * on
	body.to_shift = Vector3(0, 0.045, -0.03) * on
	_rear.to_turn.x = 0.58 * on
	head.to_turn.x += 0.42 * on


func _clap(on: float) -> void:
	var hit_ := 0.5 + 0.5 * sin(clock * 17.0)
	for i in 2:
		var s := 1.0 - 2.0 * i
		_fins[i].to_turn = Vector3(-0.45, -s * (0.55 + 0.85 * hit_), s * 0.35) * on
	if on > 0.3:
		eyes = "happy"
		quick = 30.0
		if int((clock * 17.0 - PI / 2.0) / TAU) != int(((clock - _delta) * 17.0 - PI / 2.0) / TAU):
			say("egg_land", -19.0, 2.6)


## Claps, a ball comes out of the air onto the nose, up it goes, on the nose again, and away.
func _juggle() -> void:
	if _ball == null:
		_ball = BALL.instantiate()
		add_child(_ball)
	_rear_up(hump(0.0, 0.3, 5.1, 5.5))
	_clap(hump(0.15, 0.3, 0.95, 1.1) + hump(4.5, 4.6, 5.2, 5.4))
	var on := hump(1.0, 1.2, 4.2, 4.4)
	var sway := sin(clock * 3.4) * on
	body.to_turn.z = 0.12 * sway
	head.to_turn = head.to_turn.lerp(Vector3(-0.62, 0, -0.14 * sway), on)
	for i in 2:
		_fins[i].to_turn += Vector3(0, 0, (1.0 - 2.0 * i) * 0.7 * on)
	var nose := model.transform * body.node.transform * head.node.transform
	var tip := nose * Vector3(0, 0.063, 0.315) + (nose.basis * Vector3(0, 0.25, 1.0)).normalized() * 0.115
	var high := 0.0
	for toss: Array in [[2.2, 2.95], [3.3, 3.85]]:
		high += maxf(0.0, sin(clampf((clock - toss[0]) / (toss[1] - toss[0]), 0.0, 1.0) * PI)) * 0.62
	high += (1.0 - span(0.75, 1.25)) * 2.0
	_ball.visible = clock > 0.75 and clock < 5.4
	_ball.position = tip + Vector3(0, high, 0)
	if clock > 4.3:  # a last push: it flies away in an arc
		var t := (clock - 4.3) / 1.1
		_ball.position = tip.lerp(tip + Vector3(0.9, 0, 0.5), t) + Vector3(0, 2.6 * t - 3.6 * t * t, 0)
		_ball.scale = Vector3.ONE * (1.0 - smoothstep(0.75, 1.0, t))
	else:
		_ball.scale = Vector3.ONE
	_ball.rotation = Vector3(clock * 1.5, clock * 5.0, 0)
	if passed(1.22) or passed(2.95) or passed(3.85):
		say("boing", -17.0, 1.7)


func _swim(delta: float) -> void:
	_spin += delta
	var p := time * 7.0
	position.y = lerpf(position.y, enclosure.map.water - DEEP + 0.025 * sin(time * 2.2), 1.0 - exp(-5.0 * delta))
	body.to_turn.x = 0.05 * sin(p)
	_rear.to_turn = Vector3(0.17 * sin(p - 0.8), 0.08 * sin(p * 0.5), 0)
	head.to_turn.x = -0.12
	for i in 2:
		_fins[i].to_turn = Vector3(0.5, 0, (1.0 - 2.0 * i) * (0.45 + 0.2 * sin(time * 3.0)))
		_tails[i].to_turn.x = 0.35 * sin(p - 1.6)
	if _spin < 1.0:
		var t := smoothstep(0.0, 1.0, _spin)
		tumble(Vector3(-sin(t * PI) * 0.5, 0, t * TAU), 0.25, Vector3(0, sin(t * PI) * 0.55, 0))
		eyes = "happy"
	elif _spin < 1.0 + delta * 1.5:
		whole.put(Vector3.ZERO, Vector3.ZERO)
		eyes = "open"
		enclosure.splash(position)


func leave(what: String) -> void:
	if what == "ball" and _ball:
		_ball.hide()
	if what in ["back", "swim"]:
		whole.turn.z = wrapf(whole.turn.z, -PI, PI)
		_spin = 9.0
