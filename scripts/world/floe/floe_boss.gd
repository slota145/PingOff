class_name FloeBoss
extends FloeMatch
## The snowman king against all eight penguins (docs/references/floe_boss*.jpg), rules only. He stands on his lake of ice, and everything he does is shown
## on the snow first: a giant snowball, a wave to jump over, a sneeze with the carrot, small helpers. One of his buttons (or the nose) glows: snow on it
## counts more, and after enough of it he is dizzy. First he wears armour of ice, then he is smaller and surprised, in the end he is tiny and wants a hug.

## What he does now: wake, rest, ball, wave, carrot, imps, dizzy, change, tiny, sleep.
signal acted(kind: String)
## Snow on the king: on the glowing place or not.
signal king_hit(by: FloeFighter, weak: bool, at: Vector3, much: float)
signal stage_done(stage: int)
## The giant snowball has come down.
signal crashed(at: Vector3)
signal waved(at: Vector3)
signal sneezed
signal carrot_stuck(at: Vector3)
signal imp_came(imp: FloeFighter)
signal imp_gone(imp: FloeFighter, by: FloeFighter)
signal clinked(imp: FloeFighter)
signal cannon_shot(i: int)
signal boomed(at: Vector3)
signal hugged

const FIGHT := 200.0
## Snow he can take in all; the first half is the armour.
const POWER := 10500.0
## What the snow of the helpers counts, so that it is the player who matters; and how much of it counts in a second at most (the rest is saved up for
## some seconds): with every launcher the fight takes about two minutes.
const HELPERS := 0.36
const MOST: Array[float] = [43.0, 6.5]
const SAVED: Array[float] = [240.0, 30.0]
## How big he is with armour and without (the models are made for 1.0).
const SIZES: Array[float] = [0.72, 0.56]
## Belly and height of the model of size 1.
const BELLY := 3.3
const TOP := 10.2
## Glowing places: height and how far in front of the middle (size 1). The armour hides the blue button.
const PLACES: Dictionary[String, Vector2] = {"blue": Vector2(4.95, 3.02), "gold": Vector2(3.75, 3.34), "red": Vector2(2.1, 3.02), "nose": Vector2(8.05, 3.3)}
const ORDER: Array[Array] = [["gold", "red", "nose"], ["blue", "nose", "gold", "red"]]
const WEAK_FULL := 520.0
const WEAK_MORE := 2.2
const DIZZY := 4.0
const BALL_WIDE := 3.0
const WAVE_SPEED := 7.0
const WAVE_FAR := 23.0
const WAVE_HIGH := 0.75
const CARROT_WIDE := 1.25
const CARROT_FAR := 27.0
const CARROT_SPEED := 24.0
const HURT: Dictionary[String, float] = {"ball": 58.0, "wave": 34.0, "carrot": 50.0}
const HOP := 0.75
const IMP_LIFE: Array[float] = [46.0, 72.0]
## The two cannons: seconds for one penguin to load, seconds until the next time.
const LOADING := 4.4
const COOLING := 15.0
const CANNON_NEAR := 2.7
const CANNON_FLY := 0.85
const BOOM := 520.0
const HUG_NEAR := 1.7

var king: FloeFighter
var imps: Array[FloeFighter] = []
## 0 armour, 1 without, 2 tiny.
var phase := 0
var act := "wake"
## Seconds in this act and how long it lasts.
var acting := 0.0
var lasts := 3.4
var weak := "gold"
var weak_full := 0.0
## What comes: {id, kind: ball / carrot / wave / imp / boom, at: Vector2, t, long, ...}
var dangers: Array[Dictionary] = []
## {at: Vector3, load: 0..1, wait: seconds, by}
var cannons: Array[Dictionary] = []
var has_nose := true
## POWER for this level.
var full := POWER
var _may: Array[float] = []
var asleep := false
var _danger_id := 0
var _imp_id := 100
var _turn_to := Vector2(0, 1)
var _round := 0
var _hop_from := Vector2.ZERO
var _hop_to := Vector2.ZERO
var _nose_back := 0.0
var _all: Array[FloeFighter] = []
var _where := Vector3.ZERO


func _set_up(species: Array[String]) -> void:
	super(species)
	king = FloeFighter.new()
	king.index = 99
	king.team = 1
	king.state = "play"
	king.at = Vector3(0, land.snow(Vector2.ZERO), 0)
	full = POWER * lerpf(0.78, 1.15, level)
	king.life = full
	_may.resize(SOLO)
	_may.fill(MOST[1] * 2.0)
	_may[0] = MOST[0] * 3.0
	king.floor = true
	_measure()
	for at in FloeArena.CANNONS:
		cannons.append({"at": at, "load": 0.0, "wait": 6.0, "by": null, "crew": 0})
	_gather()


func _team(_i: int) -> int:
	return 0


func _brain() -> GDScript:
	return FloeBossBot


func _spots(_who: FloeFighter) -> Array[Vector2]:
	return FloeArena.AROUND


func _crate_fits(at: Vector2) -> bool:
	return at.length() > 5.5


func targets() -> Array[FloeFighter]:
	return _all


func _gather() -> void:
	_all = fighters.duplicate()
	_all.append_array(imps)
	_all.append(king)


func close() -> void:
	super()
	for imp in imps:
		imp.brain = null
		imp.target = null
	for cannon in cannons:
		cannon.by = null
	_all.clear()


func left() -> float:
	return maxf(0.0, FIGHT - time)


func size() -> float:
	return SIZES[mini(phase, 1)]


## 0..1 of the whole fight.
func power() -> float:
	return clampf(king.life / full, 0.0, 1.0)


func _measure() -> void:
	king.broad = BELLY * size()
	king.tall = TOP * size()
	_point()


## Where the glowing place is now.
func _point() -> void:
	var place := PLACES[weak] * size()
	king.core = Vector3(sin(king.yaw) * place.y, place.x, cos(king.yaw) * place.y)


# --- one moment ---

func step(delta: float) -> void:
	if over:
		return
	super(delta)
	if over:
		return
	for i in range(imps.size() - 1, -1, -1):
		_imp(imps[i], delta)
	for i in _may.size():
		_may[i] = minf(_may[i] + MOST[mini(i, 1)] * delta, SAVED[mini(i, 1)])
	_king(delta)
	_come(delta)
	_load(delta)
	for who in fighters:
		_keep_off(who)


## Nobody walks through him.
func _keep_off(who: FloeFighter) -> void:
	if phase == 2 or who.state != "play" or who.at.y > king.at.y + king.tall:
		return
	var off := who.ground_at() - king.ground_at()
	var least := king.broad + 0.5
	if off.length() < least:
		var to := king.ground_at() + (off.normalized() if off.length() > 0.05 else Vector2(0, 1)) * least
		who.at.x = to.x
		who.at.z = to.y


# --- the king ---

func _start(kind: String, long: float) -> void:
	act = kind
	acting = 0.0
	lasts = long
	acted.emit(kind)


func _rest() -> void:
	_start("rest", lerpf(2.6, 1.0, level) * (1.0 if phase == 0 else 0.75) * random.randf_range(0.8, 1.2))
	_turn_to = _someone(0.65).ground_at()


## One of the penguins that are there; more often the player.
func _someone(player := 0.4) -> FloeFighter:
	if me.state == "play" and random.randf() < player:
		return me
	var there := fighters.filter(func(who: FloeFighter) -> bool: return who.state == "play")
	return there[random.randi() % there.size()] if not there.is_empty() else me


func _king(delta: float) -> void:
	acting += delta
	if _nose_back > 0.0:
		_nose_back -= delta
		if _nose_back <= 0.0:
			has_nose = true
	if phase == 2:
		_small(delta)
		return
	if act in ["rest", "ball", "imps", "wake"]:
		var to := _turn_to - king.ground_at()
		king.yaw = rotate_toward(king.yaw, atan2(to.x, to.y), delta * 1.7)
	_point()
	match act:
		"rest":
			if acting >= lasts:
				_next_act()
		"wave":
			_hop(delta)
		"carrot":
			if acting >= lasts and has_nose:
				_sneeze()
			if acting >= lasts + 0.7:
				_rest()
		_:
			if acting >= lasts:
				if act == "ball":
					pass
				_rest()


func _next_act() -> void:
	_round += 1
	var plan: Array[String] = ["ball", "wave", "ball", "imps", "carrot"]
	if phase == 1:
		plan = ["ball", "carrot", "wave", "imps", "ball", "wave"]
	var kind := plan[_round % plan.size()]
	if kind == "imps" and imps.size() >= 3 or kind == "carrot" and not has_nose:
		kind = "ball"
	var warn := lerpf(2.3, 1.45, level)
	match kind:
		"ball":
			var first := _someone()
			_turn_to = first.ground_at()
			_start("ball", 1.1)
			var count := 1 + int(level > 0.5) + phase
			for i in count:
				var at := first.ground_at() if i == 0 else _someone(0.0).ground_at()
				if dangers.any(func(one: Dictionary) -> bool: return one.kind == "ball" and (one.at as Vector2).distance_to(at) < 3.5):
					at += Vector2.from_angle(random.randf() * TAU) * 6.0
				_danger("ball", at, warn + 0.55 * i, {"r": BALL_WIDE})
		"wave":
			_hop_from = king.ground_at()
			_hop_to = Vector2.from_angle(random.randf() * TAU) * random.randf_range(2.5, 4.5) if phase == 1 else _hop_from
			_start("wave", lerpf(1.3, 0.9, level))
			_danger("hop", _hop_to, lasts + HOP, {"r": king.broad + 0.9})
		"carrot":
			var victim := _someone()
			var way := (victim.ground_at() - king.ground_at()).normalized()
			king.yaw = atan2(way.x, way.y)
			_start("carrot", lerpf(2.0, 1.35, level))
			_danger("carrot", king.ground_at() + way * (king.broad + 0.4), lasts, {"way": way, "gone": 0.0, "hit": {}})
		"imps":
			_start("imps", 1.4)
			for i in (2 if level < 0.4 else 3) + phase:
				if imps.size() + i >= 5:
					break
				var at := king.ground_at() + Vector2.from_angle(king.yaw * -1.0 + PI / 2.0 + (i - 1.0) * 0.8) * 7.2
				_danger("imp", at, 1.3, {"r": 1.1, "shield": i % 2 == 1})


func _danger(kind: String, at: Vector2, long: float, more := {}) -> void:
	_danger_id += 1
	var one := {"id": _danger_id, "kind": kind, "at": at, "t": 0.0, "long": long}
	one.merge(more)
	dangers.append(one)


func _hop(delta: float) -> void:
	if acting < lasts:
		return
	var t := (acting - lasts) / HOP
	var ground := land.snow(Vector2.ZERO)
	if t < 1.0:
		var at := _hop_from.lerp(_hop_to, t)
		king.at = Vector3(at.x, ground + 3.4 * 4.0 * t * (1.0 - t), at.y)
		return
	if t - delta / HOP < 1.0:
		king.at = Vector3(_hop_to.x, ground, _hop_to.y)
		waved.emit(king.at)
		_danger("wave", _hop_to, 99.0, {"r": king.broad * 0.8, "hit": {}})
	if t > 2.0:
		_rest()


func _sneeze() -> void:
	has_nose = false
	_nose_back = 5.0
	sneezed.emit()
	if weak == "nose":
		_other_place()


func _other_place() -> void:
	var order := ORDER[mini(phase, 1)]
	weak = order[(order.find(weak) + 1) % order.size()]
	if weak == "nose" and not has_nose:
		weak = order[0]
	weak_full = 0.0
	_point()


## Snow on the king.
func _hit_king(by: FloeFighter, much: float, at: Vector3, shown := true, boom := false) -> void:
	if act in ["wake", "change"] or phase == 2:
		return
	var on := at.distance_to(king.middle()) < 1.5 * size() / SIZES[0]
	much *= lerpf(1.7, 1.3, level) if by.human else HELPERS
	if on:
		much *= WEAK_MORE
	elif phase == 0:
		much *= 0.75  # the armour
	if not boom:
		much = minf(much, _may[by.index])
		_may[by.index] -= much
	if on and act != "dizzy":
		weak_full += much
	if act == "dizzy":
		much *= 1.4
	by.hits += 1
	king.life = maxf(king.life - much, full * 0.5 if phase == 0 else 0.0)
	if shown:
		king_hit.emit(by, on, at, much)
	if phase == 0 and king.life <= full * 0.5 or king.life <= 0.0:
		_lose_stage()
	elif weak_full > WEAK_FULL and act != "wave":
		_other_place()
		_start("dizzy", DIZZY)
		dangers = dangers.filter(func(one: Dictionary) -> bool: return one.kind in ["wave", "ball", "boom"])


func _lose_stage() -> void:
	phase += 1
	dangers = dangers.filter(func(one: Dictionary) -> bool: return one.kind == "boom")
	king.at.y = land.snow(Vector2.ZERO)
	has_nose = true
	_nose_back = 0.0
	if phase == 1:
		weak = "blue"
		weak_full = 0.0
		_measure()
		_start("change", 3.2)
	else:
		king.state = "hug"
		king.broad = 0.0
		king.tall = 2.4
		_start("tiny", 99.0)
		for imp in imps:
			imp.state = "cheer"
			imp.fire = false
		shots.clear()
	_round = 0
	stage_done.emit(phase)


## Tiny now: first he looks, then he runs to the player for a hug.
func _small(delta: float) -> void:
	var to := me.ground_at() - king.ground_at()
	king.yaw = rotate_toward(king.yaw, atan2(to.x, to.y), delta * 5.0)
	if act != "tiny" or me.state != "play":
		return
	if acting > 1.4 and to.length() < HUG_NEAR and absf(me.at.y - king.at.y) < 1.5:
		_start("hug", 99.0)
		me.yaw = king.yaw + PI
		me.move = Vector3.ZERO
		king.yaw = me.yaw + PI
		hugged.emit()
		return
	if acting > 3.0 and to.length() > HUG_NEAR * 0.8:
		var way := nav.path(king.at, me.at)
		var next := way[0] if way.size() > 1 else me.ground_at()
		if way.size() > 1 and next.distance_to(king.ground_at()) < 0.8:
			next = way[1]
		var at := king.ground_at() + (next - king.ground_at()).limit_length(4.4 * delta)
		king.at = Vector3(at.x, land.ground(at, king.at.y + 0.3), at.y)
		king.walked += 4.4 * delta


# --- what comes ---

func _come(delta: float) -> void:
	var stays: Array[Dictionary] = []
	for one in dangers.duplicate():
		one.t += delta
		var stay := true
		match one.kind:
			"ball":
				if one.t >= one.long:
					stay = false
					var at := Vector3(one.at.x, land.ground(one.at, COURT_FEET), one.at.y)
					crashed.emit(at)
					for who in fighters:
						if who.state == "play" and who.ground_at().distance_to(one.at) < float(one.r) and absf(who.at.y - at.y) < 2.4:
							_lose(who, king, HURT.ball)
			"wave":
				one.r += WAVE_SPEED * delta
				stay = one.r < WAVE_FAR
				for who in fighters:
					var far := who.ground_at().distance_to(one.at)
					if who.state != "play" or one.hit.has(who.index) or absf(far - float(one.r)) > 0.55:
						continue
					if who.at.y - land.snow(who.ground_at()) > WAVE_HIGH or _sheltered(one.at, who):
						continue
					one.hit[who.index] = true
					_lose(who, king, HURT.wave)
			"carrot":
				stay = _fly_carrot(one, delta)
			"hop":
				if one.t >= one.long:
					stay = false
					for who in fighters:
						if who.state == "play" and who.ground_at().distance_to(one.at) < float(one.r):
							_lose(who, king, HURT.wave)
			"imp":
				if one.t >= one.long:
					stay = false
					_make_imp(one.at, one.shield)
			"boom":
				if one.t >= one.long:
					stay = false
					boomed.emit(king.middle())
					if phase < 2 and not act in ["wake", "change"]:
						var was := phase
						_hit_king(one.by, BOOM / (lerpf(1.7, 1.3, level) if (one.by as FloeFighter).human else HELPERS), king.at + Vector3(0, 99, 0), true, true)
						if phase == was and act != "wave":
							_start("dizzy", DIZZY)
		if stay:
			stays.append(one)
	# what is new (or was called off) meanwhile
	dangers = dangers.filter(func(one: Dictionary) -> bool: return one in stays or one.t <= 0.0)


const COURT_FEET := FloeArena.COURT + 0.3


## A low wall between the king and the penguin stops the wave.
func _sheltered(from: Vector2, who: FloeFighter) -> bool:
	return not land.sees(Vector3(from.x, FloeArena.COURT + 0.6, from.y), Vector3(who.at.x, FloeArena.COURT + 0.6, who.at.z))


func _fly_carrot(one: Dictionary, delta: float) -> bool:
	if one.t < one.long:
		return true
	one.gone += CARROT_SPEED * delta
	var at: Vector2 = one.at + one.way * float(one.gone)
	for who in fighters:
		if who.state == "play" and not one.hit.has(who.index) and who.ground_at().distance_to(at) < CARROT_WIDE and who.at.y < FloeArena.COURT + 1.9:
			one.hit[who.index] = true
			_lose(who, king, HURT.carrot)
	var high := FloeArena.COURT + 0.9
	if one.gone > CARROT_FAR or land.snow(at) < 0.4 or land.blocked(Vector3(at.x, high, at.y)):
		carrot_stuck.emit(Vector3(at.x, maxf(land.snow(at), 0.0), at.y))
		return false
	return true


# --- small helpers ---

func _make_imp(at: Vector2, shield: bool) -> void:
	var imp := FloeFighter.new()
	_imp_id += 1
	imp.index = _imp_id
	imp.team = 1
	imp.species = "imp_shield" if shield else "imp"
	imp.at = Vector3(at.x, land.ground(at, COURT_FEET), at.y)
	imp.life = IMP_LIFE[int(shield)] * lerpf(0.7, 1.2, level)
	imp.most = imp.life
	imp.state = "play"
	imp.floor = true
	imp.safe = 0.5
	imp.wait = 1.2
	imp.yaw = atan2(at.x, at.y)
	imp.brain = FloeImpBrain.new(self, imp)
	imps.append(imp)
	_gather()
	imp_came.emit(imp)


func _imp(imp: FloeFighter, delta: float) -> void:
	if imp.state != "play":
		return
	imp.safe = maxf(0.0, imp.safe - delta)
	imp.since_hit += delta
	imp.brain.think(delta)
	imp.want *= 0.62
	_move(imp, delta)
	if imp.swims:
		_pop_imp(imp, null)
		return
	var was := imp.wait
	_throwing(imp, delta)
	if imp.wait > was:
		imp.wait = lerpf(2.6, 1.3, level)


func _pop_imp(imp: FloeFighter, by: FloeFighter) -> void:
	imp.state = "out"
	imps.erase(imp)
	_gather()
	if by and random.randf() < 0.45:
		drop_loot(_treat(), imp.ground_at(), imp.at.y)
	imp_gone.emit(imp, by)


func _touched(one: Dictionary, at: Vector3) -> FloeFighter:
	_where = at
	return super(one, at)


func _blast(one: Dictionary, at: Vector3) -> void:
	_where = at
	super(one, at)


func _blow(who: FloeFighter, gun: Dictionary, more: float, delta: float) -> void:
	_where = king.middle() if absf(angle_difference(king.yaw, atan2(who.at.x - king.at.x, who.at.z - king.at.z))) < 1.0 else king.at
	super(who, gun, more, delta)


func _lose(who: FloeFighter, by: FloeFighter, much: float, shown := true) -> void:
	if who == king:
		_hit_king(by, much, _where, shown)
		return
	if who.species == "imp_shield" and by:
		var from := by.ground_at() - who.ground_at()
		if absf(angle_difference(who.yaw, atan2(from.x, from.y))) < 1.1:
			much *= 0.45
			clinked.emit(who)
	super(who, by, much, shown)


func _full(who: FloeFighter, by: FloeFighter) -> void:
	if who.index >= SOLO:
		_pop_imp(who, by)
		return
	super(who, by)


# --- the cannons ---

func _load(delta: float) -> void:
	for i in cannons.size():
		var cannon := cannons[i]
		cannon.crew = 0
		if phase == 2:
			cannon.load = 0.0
			continue
		cannon.wait = maxf(0.0, float(cannon.wait) - delta)
		if cannon.wait > 0.0:
			continue
		for who in fighters:
			if who.state == "play" and who.at.distance_to(cannon.at) < CANNON_NEAR:
				cannon.crew += 1
				if cannon.crew == 1 or who.human:
					cannon.by = who
		if cannon.crew == 0:
			cannon.load = maxf(0.0, float(cannon.load) - delta * 0.15)
			continue
		cannon.load += delta * mini(2, cannon.crew) / LOADING
		if cannon.load >= 1.0:
			cannon.load = 0.0
			cannon.wait = COOLING
			cannon_shot.emit(i)
			_danger("boom", Vector2(cannon.at.x, cannon.at.z), CANNON_FLY, {"by": cannon.by, "cannon": i})


# --- the end ---

func _count() -> void:
	if act == "hug" and acting > 0.1:
		_end(1)
	elif phase < 2 and time > FIGHT:
		asleep = true
		_start("sleep", 99.0)
		_end(2)


func _end(place: int) -> void:
	for who in fighters:
		who.place = place
		who.fire = false
	over = true
	finished.emit()


# --- for the computer ---

## Where to run now, or nothing: out of the rings and lines on the snow.
func flee(who: FloeFighter, saw: Callable) -> Vector2:
	var here := who.ground_at()
	for one in dangers:
		if one.t < 0.3 or not one.kind in ["ball", "hop", "carrot"] or not saw.call(one.id):
			continue
		var off: Vector2 = here - (one.at as Vector2)
		if one.kind == "carrot":
			var along := off.dot(one.way)
			var side: float = (one.way as Vector2).cross(off)
			if along > float(one.gone) - 1.0 and absf(side) < CARROT_WIDE + 0.7:
				return _dry(here, (one.way as Vector2).orthogonal() * (-1.0 if side > 0.0 else 1.0) * -1.0)
		elif off.length() < float(one.r) + 0.7:
			return _dry(here, off.normalized() if off.length() > 0.2 else Vector2.from_angle(who.index * 1.9))
	return Vector2.ZERO


func _dry(here: Vector2, way: Vector2) -> Vector2:
	for turn: float in [0.0, 0.7, -0.7, 1.4, -1.4]:
		if walkable(here + way.rotated(turn) * 1.8):
			return way.rotated(turn)
	return way


## A wave is on its way to this penguin: seconds until then (99 = none).
func wave_in(who: FloeFighter) -> float:
	var least := 99.0
	for one in dangers:
		if one.kind == "wave" and not one.hit.has(who.index) and not _sheltered(one.at, who):
			var far := who.ground_at().distance_to(one.at) - float(one.r)
			if far > 0.0 and far + float(one.r) < WAVE_FAR:
				least = minf(least, far / WAVE_SPEED)
	return least


## Is a wave just about to arrive?
func wave_near(who: FloeFighter) -> bool:
	for one in dangers:
		if one.kind == "wave" and not one.hit.has(who.index):
			var far := who.ground_at().distance_to(one.at) - float(one.r)
			if far > 0.0 and far < WAVE_SPEED * 0.30 and not _sheltered(one.at, who):
				return true
	return false
