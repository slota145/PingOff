extends Walker
## A little reindeer: an elegant trot, digs in the snow with a hoof, shakes its antlers. Tapped: takes a run and gallops a round in the air
## in a trail of sparkles.

const ROUNDS := 2.0
const WIDE := 1.0


func setup() -> void:
	radius = 0.50
	tall = 0.95
	gait = 1.05
	stride = 0.62
	lift = 0.10
	beat = [0.0, 0.5, 0.5, 0.0]
	super()


func whim() -> void:
	var roll := randf()
	if roll < 0.26:
		begin("scrape", 3.6)
	elif roll < 0.40:
		begin("shake", 1.8)
	elif roll < 0.58 and visit():
		pass
	elif roll < 0.80:
		rest_somewhere("scrape", 3.6)
	else:
		rest_somewhere("rest", 12.0)


func trick() -> void:
	begin("gallop", 5.4)


func pose(delta: float) -> void:
	var breath := sin(time * 2.4)
	body.to_size = Vector3(1.0 + breath * 0.007, 1.0 + breath * 0.010, 1.0)
	head.to_turn = Vector3(_gaze.y, _gaze.x, sin(time * 0.8) * 0.04)
	tail.to_turn = Vector3(0.12 * sin(time * 13.0) * clampf(sin(time * 0.8) * 3.0 - 1.5, 0.0, 1.0), 0.15 * sin(time * 2.0), 0)
	for i in 2:
		var s := 1.0 - 2.0 * i
		ears[i].to_turn = Vector3(0, -0.35 * s * maxf(0.0, sin(time * 1.4 + i * 2.6) - 0.8) * 5.0, 0.06 * sin(time * 1.3 + i) * s)
	stroll(0.035)
	body.to_shift.y += absf(sin(walked / stride * TAU)) * 0.03 * pace
	match doing:
		"scrape":
			_scrape()
		"shake":
			var on := hump(0.1, 0.3, 1.3, 1.6)
			head.to_turn = Vector3(0.25, 0.10 * sin(clock * 21.0), 0.38 * sin(clock * 21.0)) * on
			body.to_turn.z = 0.05 * sin(clock * 21.0 - 0.7) * on
			for i in 2:
				ears[i].to_turn.z = 0.6 * sin(clock * 21.0 - 1.0) * on
			eyes = "shut" if on > 0.5 else "open"
			quick = 26.0
		"rest":
			_lie()
		"gallop":
			_gallop()
		"leap":
			fly()


func _scrape() -> void:
	var on := hump(0.2, 0.6, 2.9, 3.3)
	var p := fposmod(clock * 2.1, 1.0)
	head.to_turn = Vector3(0.62, 0.12, 0) * on
	head.to_shift = Vector3(0, -0.05, 0.04) * on
	body.to_turn.x = 0.14 * on
	body.to_shift.y = -0.015 * on
	var up := sin(p * PI) if p < 0.55 else 0.0
	paws[0].to_shift = Vector3(-0.01, 0.09 * up, lerpf(0.15, -0.04, smoothstep(0.45, 1.0, p)) if p > 0.45 else lerpf(-0.04, 0.15, p / 0.45)) * on
	paws[0].to_turn.x = 0.5 * up * on
	quick = 20.0
	if on > 0.6 and fposmod((clock - _delta) * 2.1, 1.0) < 0.6 and p >= 0.6:
		say("dig", -19.0, 1.3)
		if not unseen:
			glitter(Vector3(0.07, 0.03, 0.22), 7, SNOW, 2.2, Vector3(0, 0.7, -1), 26.0, 0.6, -7.0, 0.035)
	if clock > 3.3:
		eyes = "happy"


func _lie() -> void:
	body.to_shift = Vector3(0, -0.165, 0)
	body.to_size.y += 0.015 * sin(time * 1.7)
	head.to_shift = Vector3(0, -0.03, 0)
	head.to_turn = Vector3(0.20 + 0.03 * sin(time * 1.7), 0.35, 0.06)
	for i in 2:
		var s := 1.0 - 2.0 * i
		paws[i].to_shift = Vector3(-0.01 * s, -0.006, 0.17)
		paws[i].to_turn.x = -0.5
		paws[i + 2].to_shift = Vector3(0.045 * s, -0.006, 0.16)
	if clock > 1.4:
		eyes = "shut"


## Two rounds over the heads of everybody, legs like on snow.
func _gallop() -> void:
	var up := hump(0.45, 1.3, 4.2, 5.0)
	var turn := TAU * ROUNDS * smoothstep(0.45, 5.0, clock)
	quick = 24.0
	eyes = "happy" if up > 0.3 else "open"
	var on := hump(0.0, 0.15, 5.0, 5.3)
	var beats := clock * 2.7
	loose.fill(1.0 if up > 0.02 else 0.0)
	for i in 4:
		var p := beats + (0.0 if i < 2 else 0.45) + (0.0 if i % 2 == 0 else 0.14)
		paws[i].to_shift = Vector3(0, 0.05 + 0.06 * maxf(0.0, sin(p * TAU)), 0.15 * cos(p * TAU)) * on
		paws[i].to_turn.x = 0.5 * sin(p * TAU) * on
	body.to_turn.x = 0.11 * sin(beats * TAU) * on
	rear.to_turn.x = -0.14 * sin(beats * TAU) * on
	head.to_turn = Vector3(-0.10 * sin(beats * TAU), 0, 0) * on
	tail.to_turn.x = -0.4 * on
	var wide := WIDE * up
	var place := Vector3(wide * (1.0 - cos(turn)), 1.75 * up + 0.10 * sin(clock * 5.0) * up, wide * sin(turn))
	tumble(Vector3(-0.45 * (hump(0.5, 0.9, 1.0, 1.5) - hump(4.0, 4.4, 4.6, 5.0)), turn, -0.28 * up), 0.35, place)
	if passed(0.45):
		say("jump", -11.0, 0.9)
		puff(16)
	if passed(0.75):
		say("glide", -15.0, 1.4)
	if up > 0.15 and fposmod(clock - _delta, 0.11) > fposmod(clock, 0.11):
		var behind := whole.shift + Basis(Vector3.UP, turn) * Vector3(0, 0.25, -0.35)
		glitter(behind, 5, [Color("#ffe27a"), Color("#fff6cf"), Color("#a9e4ff")].pick_random(), 0.7, Vector3.UP, 180.0, 1.1, -0.8, 0.032)
	if passed(5.0):
		say("egg_land", -17.0, 1.4)
		puff(16)


func leave(what: String) -> void:
	if what == "gallop":
		whole.turn.y = wrapf(whole.turn.y, -PI, PI)
