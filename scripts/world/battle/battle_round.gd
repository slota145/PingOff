class_name BattleRound
extends RefCounted
## The rules of one round of the snowball battle, without any picture: battle.gd shows it, tools/battle_balance.gd plays thousands of them.
## Fish jump out of the ice hole; the team that holds enough of them wins. Whoever loses all hearts is a snowman for a moment.
## Throws and star shows are lists of blocks (BattleStyles).

signal thrown(who: BattleFighter)
signal star_used(who: BattleFighter)
## A block of a throw or of a star show begins (again).
signal block_done(who: BattleFighter, block: Dictionary, at: Vector2)
signal hit(who: BattleFighter, damage: float, by: BattleFighter)
## Snow falls apart: against a wall, on the ground (big = how much).
signal splat(shot: BattleShot, big: float)
signal bounced(at: Vector2)
signal turned_back(shot: BattleShot)
signal became_snowman(who: BattleFighter, by: BattleFighter)
signal woke(who: BattleFighter)
signal fish_out(one: Fish)
signal fish_taken(one: Fish, who: BattleFighter)
signal healed(who: BattleFighter)
## Something hopped on the snow. Somebody has got a hot beak. The shield has stopped something.
signal hopped(shot: BattleShot)
signal got_hot(who: BattleFighter)
signal guarded(who: BattleFighter)
signal gadget_used(who: BattleFighter)
signal golden_star(who: BattleFighter)
## Snowmen count: by has got so many points (a crowned one counts twice). Somebody else wears the crown now (or nobody).
signal scored(by: BattleFighter, who: BattleFighter, points: int)
signal crowned(who: BattleFighter)
## A pad throws somebody up.
signal launched(who: BattleFighter)
signal overtime_began
signal finished(winner: int)

const TIME := 90.0
const GOAL := 10
## Seconds between fish.
const FISH_EVERY := 4.0
const SHOTS := 120
const FISHES := 32
const ZONES := 64
## An enemy in a bush is seen from so near.
const NEAR := 2.4
const HEAL_AFTER := 3.8
const HEAL := 1.1  # snow in a second
## A golden star is so much bigger, and the snow it brings to everybody near.
const GOLD_MORE := 1.4
const GOLD_HEAL := 2.0
const GOLD_WIDE := 4.0
## Seconds without a hot beak after one, and metres from hop to hop.
const COOL := 3.0
const HOP := 1.7
## The hunt on the big maps: seconds, seconds between fish, how many lie about, what one gives back (hearts, star), the flight from a pad.
const HUNT_TIME := 120.0
const HUNT_FISH := 2.6
const HUNT_FISHES := 9
const FISH_HEART := 2.0
const FISH_STAR := 0.15
const FLIGHT := 1.0

## Flies home from somebody who was hit by a bat.
const FETCHED := {"look": "heart", "fly": 9.0, "size": 0.19, "damage": 0.0, "soft": true}
## What a watermelon falls into.
const SEED := {"look": "seed", "fly": 9.0, "size": 0.16, "damage": 0.75}

class Fish:
	var number: int
	var alive := false
	var from: Vector2
	var at: Vector2
	## Seconds since it jumped, and how long the jump takes.
	var age := 0.0
	var fly := 0.9
	var high := 2.2

	func lying() -> bool:
		return alive and age >= fly

## A puddle of something on the snow.
class Zone:
	var alive := false
	var at: Vector2
	var radius := 1.0
	var team := 0
	var owner: BattleFighter
	var left := 0.0
	var long := 1.0
	var damage := 0.0  # in a second
	var heal := 0.0
	var fast := 0.0  # friends run
	var slip := 0.0  # enemies slide
	var stick := 0.3
	var look := ""

var zones: Array[Zone] = []
var arena: BattleArena
var fighters: Array[BattleFighter] = []
var bots: Array[BattleBot] = []
var shots: Array[BattleShot] = []
var fishes: Array[Fish] = []
var time := 0.0
var overtime := false
var over := false
var winner := -1
var random := RandomNumberGenerator.new()
## Things the computer throws at though nobody is there (BattleGadget.Thing).
var baits: Array[BattleGadget.Thing] = []
## Every team for itself on a big map: how many are in a team (0 = the round for fish, three against three), points to win.
var together := 0
var goal := GOAL
var crown: BattleFighter
## The last penguin on the snow wins (goal 0), or null.
var royal: BattleRoyal
## Three against three, each team has a safe (goal BattleHeist.SAFES), or null.
var heist: BattleHeist
## Three together against the big yeti (goal BattleBoss.YETI; there is no other team), or null.
var boss: BattleBoss
var _next_fish := 1.0
var _mirror := Vector2.INF
var _born := 0


## blue and orange: three species each, or on a big map (together > 0) the friends and everybody else, team after team. The first blue one is the player's (no bot) unless all are steered by the computer.
func _init(arena_: BattleArena, blue: Array, orange: Array, skill := 0.5, friends := 0.5, with_player := true, seed_ := randi(), levels: Array[int] = [], together_ := 0, goal_ := GOAL) -> void:
	arena = arena_
	random.seed = seed_
	together = together_
	goal = goal_
	var each := together if together > 0 else 3
	var turned := random.randi()
	for i in blue.size() + orange.size():
		var team := i / each
		var who := BattleFighter.new(i, team, blue[i] if i < blue.size() else orange[i - blue.size()], levels[i] if i < levels.size() else 1)
		if together > 0:
			who.at = _beside(arena.starts[(turned + team * arena.starts.size() * each / (blue.size() + orange.size())) % arena.starts.size()], i % each)
			who.facing = who.at.direction_to(arena._middle)
		else:
			who.at = arena.spawns[team][i % 3]
			who.facing = Vector2.RIGHT if team == 0 else Vector2.LEFT
		fighters.append(who)
		if i > 0 or not with_player:
			bots.append(BattleBot.new(self, who, friends if team == 0 else skill))
			who.gadget.charge = random.randf_range(0.2, 1.0)
		else:
			who.human = true
	for who in fighters:
		who.gadget.battle = self
		if who.kit:
			who.kit.battle = self
	for i in SHOTS:
		shots.append(BattleShot.new())
		shots[i].number = i
	for i in ZONES:
		zones.append(Zone.new())
	for i in FISHES:
		var fish := Fish.new()
		fish.number = i
		fishes.append(fish)
	for who in fighters:
		if who.kit:
			who.kit.begin()
	if together > 0 and goal == 0:
		royal = BattleRoyal.new(self)
		royal.kind = clampf(remap(skill, 0.05, 0.7, 0.5, 1.0), 0.5, 1.0)
	if goal == BattleHeist.SAFES:
		heist = BattleHeist.new(self)
		heist.kind = clampf(remap(skill, 0.05, 0.6, 0.55, 1.0), 0.55, 1.0)
	if goal == BattleBoss.YETI:
		boss = BattleBoss.new(self, skill)
		for who in fighters:
			who.facing = Vector2.UP


func team_points(team: int) -> int:
	var sum := 0
	for who in fighters:
		if who.team == team:
			sum += who.points
	return sum


func teams() -> int:
	return fighters.size() / together if together > 0 else 2


## All teams, the best one first; with the same points the player's comes first.
func ranking() -> Array[int]:
	var out: Array[int] = []
	for team in teams():
		out.append(team)
	var points := out.map(func(team: int) -> float: return royal.standing(team) if royal else float(team_points(team) if together > 0 else team_fish(team)))
	out.sort_custom(func(a: int, b: int) -> bool: return points[a] > points[b] or points[a] == points[b] and a < b)
	return out


## Friends start side by side.
func _beside(at: Vector2, number: int) -> Vector2:
	var side := at.direction_to(arena._middle).orthogonal()
	return arena.keep(at + side * [0.0, 1.3, -1.3][number], 0.5)


## Where somebody comes back: as far from all enemies as possible, better near friends.
func _home(who: BattleFighter) -> Vector2:
	var best := arena.starts[0]
	var most := -INF
	for at in arena.starts:
		var good := 14.0
		for other in fighters:
			if other == who or not other.playing():
				continue
			var far := other.at.distance_to(at)
			if other.team != who.team:
				good = minf(good, far)
			elif far > 5.0:
				good -= minf(0.25 * far, 4.0) / together
		if good > most:
			most = good
			best = at
	return best


## Lets everybody go (they know each other, so nothing would be freed by itself).
func close() -> void:
	over = true
	bots.clear()
	baits.clear()
	if royal:
		royal.close()
	royal = null
	if heist:
		heist.close()
	heist = null
	if boss:
		boss.close()
	boss = null
	for who in fighters:
		if who.gadget:
			who.gadget.close()
		who.gadget = null
		if who.kit:
			who.kit.battle = null
			who.kit.me = null
		who.kit = null
	crown = null
	fighters.clear()
	shots.clear()
	zones.clear()


## Everything still flying falls apart: the round is over.
func clear_air() -> void:
	for shot in shots:
		if shot.alive:
			shot.alive = false
			splat.emit(shot, shot.radius)
	for zone in zones:
		zone.alive = false


func team_fish(team: int) -> int:
	var sum := 0
	for who in fighters:
		if who.team == team:
			sum += who.fish
	return sum


func left() -> float:
	return maxf(0.0, (HUNT_TIME if together > 0 else BattleHeist.TIME if heist else BattleBoss.TIME if boss else TIME) - time)


func step(delta: float) -> void:
	if over:
		return
	time += delta
	arena.step(delta)
	for bot in bots:
		bot.step(delta)
	for who in fighters:
		_live(who, delta)
		if who.kit:
			who.kit.step(delta)
		who.gadget.step(delta)
	_part()
	for shot in shots:
		if shot.alive:
			_fly(shot, delta)
	for zone in zones:
		if zone.alive:
			_puddle(zone, delta)
	_see()
	if royal:
		_snacks(delta)
		royal.step(delta)
	elif boss:
		_snacks(delta)
		boss.step(delta)
	elif together > 0:
		_snacks(delta)
		_judge_hunt()
	else:
		_fish(delta)
		if heist:
			heist.step(delta)
		else:
			_judge()


# --- penguins ---

func _live(who: BattleFighter, delta: float) -> void:
	who.pause = maxf(0.0, who.pause - delta)
	who.safe = maxf(0.0, who.safe - delta)
	who.slow = maxf(0.0, who.slow - delta)
	who.seen = maxf(0.0, who.seen - delta)
	who.fast = maxf(0.0, who.fast - delta)
	who.dizzy = maxf(0.0, who.dizzy - delta)
	who.asleep = maxf(0.0, who.asleep - delta)
	who.hidden = maxf(0.0, who.hidden - delta)
	who.sweep = maxf(0.0, who.sweep - delta)
	who.slip = maxf(0.0, who.slip - delta)
	who.hot = maxf(0.0, who.hot - delta)
	who.cool = maxf(0.0, who.cool - delta)
	who.guard = maxf(0.0, who.guard - delta)
	who.mirror = maxf(0.0, who.mirror - delta)
	who.ward = maxf(0.0, who.ward - delta)
	who.steady = maxf(0.0, who.steady - delta)
	who.big = maxf(0.0, who.big - delta)
	who.rooted = maxf(0.0, who.rooted - delta)
	who.scared = maxf(0.0, who.scared - delta)
	who.lured = maxf(0.0, who.lured - delta)
	who.cover = maxf(0.0, who.cover - delta)
	who.veil = maxf(0.0, who.veil - delta)
	who.under = maxf(0.0, who.under - delta)
	who.load_fast = maxf(0.0, who.load_fast - delta)
	who.rest += delta
	if who.snowman > 0.0:
		who.snowman -= delta
		if not arena.movers.is_empty():  # rolling things push snowmen away, too
			who.at = arena.keep(who.at, 0.4)
		if who.snowman <= 0.0:
			_wake(who)
		return
	who.ammo = minf(3.0, who.ammo + delta / who.load_time * (2.6 if who.load_fast > 0.0 else 1.0))
	if who.rest > HEAL_AFTER and who.health < who.most:
		var before := ceili(who.health / who.most * who.hearts)
		who.health = minf(who.most, who.health + HEAL * delta)
		if ceili(who.health / who.most * who.hearts) > before or who.health == who.most:
			healed.emit(who)
	if who.show >= 0.0:
		_go_on(who, delta)
	if who.sweep > 0.0 or who.dash > 0.0 and who.dash_block.has("clean"):
		_sweep_back(who)
	if who.mirror > 0.0:
		_send_back(who, 1.35)
	if who.numbers.has("draw"):
		who.draw = move_toward(who.draw, 1.0 if who.drawing else 0.0, delta / float(who.numbers.draw.seconds))
	if who.leap > 0.0:
		_leap_on(who, delta)
		return
	if who.frozen > 0.0:
		who.frozen -= delta
		who.velocity = Vector2.ZERO
	elif who.dash > 0.0:
		_dash(who, delta)
	else:
		var speed := who.speed * (BattleStyles.SLOWER if who.slow > 0.0 else 1.0) * (1.4 if who.fast > 0.0 or who.hidden > 0.0 else 1.0) * (0.85 if who.drawing else 1.0) * (0.0 if who.rooted > 0.0 else 1.0)
		var way := Vector2.from_angle(time * 7.5 + who.index) if who.hot > 0.0 else who.want.limit_length()
		if who.scared > 0.0:
			way = (who.at - who.scare_from).normalized()
		elif who.lured > 0.0:
			way = who.at.direction_to(who.lure_to) if who.at.distance_squared_to(who.lure_to) > 0.6 else Vector2.ZERO
		var goal := way * speed
		if who.dizzy > 0.0:
			goal = goal.rotated(1.1 * sin(who.dizzy * 6.0))
		var grip := 2.2 if arena.slippery(who.at) or who.slip > 0.0 else 15.0  # puddles
		who.velocity = who.velocity.lerp(goal, 1.0 - exp(-grip * delta))
		if way != Vector2.ZERO and who.pause <= 0.05 and who.show < 0.0:
			who.facing = way.normalized()
	var before := who.at
	who.at += (who.velocity + who.push) * delta
	who.landed += delta
	if together > 0 and not who.flying() and who.dash <= 0.0:
		who.at += arena.drift(who.at) * delta
		var pad := arena.pad_at(who.at)
		if pad and who.landed > 1.2 and who.frozen <= 0.0:
			_launch(who, pad)
			return
		for spring in arena.springs:
			if who.health < who.most and Vector2(spring.x, spring.y).distance_squared_to(who.at) < spring.z * spring.z:
				who.health = minf(who.most, who.health + 0.8 * delta)
				if who.health == who.most:
					healed.emit(who)
	who.push = who.push * exp(-7.0 * delta)
	var kept := arena.keep_in(who.at, BattleFighter.RADIUS) if who.flying() else arena.keep(who.at, BattleFighter.RADIUS)
	if kept != who.at and who.dash > 0.0 and (who.dash_star or who.dash_block.has("steer")):
		var out := (kept - who.at).normalized()  # bounces off the walls
		if who.dash_way.dot(out) < 0.0:
			who.dash_way = who.dash_way.bounce(out)
			bounced.emit(who.at)
	who.at = kept
	if (who.at - before).length_squared() > 1.0:
		who.at = before.lerp(who.at, 0.5)  # never jumps
	who.bush = arena.bush_at(who.at)


func _launch(who: BattleFighter, pad: BattleArena.Pad) -> void:
	who.leap = FLIGHT
	who.leap_long = FLIGHT
	who.leap_from = who.at
	who.leap_to = arena.keep(pad.to + Vector2(random.randf_range(-0.5, 0.5), random.randf_range(-0.5, 0.5)), BattleFighter.RADIUS)
	who.landed = -FLIGHT
	who.facing = who.at.direction_to(pad.to)
	who.safe = maxf(who.safe, FLIGHT)
	launched.emit(who)


## High over everything, down on the other side.
func _leap_on(who: BattleFighter, delta: float) -> void:
	who.leap = maxf(0.0, who.leap - delta)
	who.velocity = (who.leap_to - who.leap_from) / who.leap_long
	who.push = Vector2.ZERO
	who.at = who.leap_from.lerp(who.leap_to, 1.0 - who.leap / who.leap_long)
	who.bush = -1
	if who.leap <= 0.0:
		who.at = arena.keep(who.leap_to, BattleFighter.RADIUS)
		who.velocity = Vector2.ZERO


## Nobody stands in anybody else.
func _part() -> void:
	for i in fighters.size():
		for k in range(i + 1, fighters.size()):
			var a := fighters[i]
			var b := fighters[k]
			var between := b.at - a.at
			var far := between.length_squared()
			if far > 0.5 or not a.playing() or not b.playing() or a.leap > 0.0 or b.leap > 0.0 or a.flying() or b.flying():
				continue
			far = sqrt(far)
			var way := between / far if far > 0.001 else Vector2.RIGHT
			var by := (0.7072 - far) * 0.5
			a.at = arena.keep(a.at - way * by, BattleFighter.RADIUS)
			b.at = arena.keep(b.at + way * by, BattleFighter.RADIUS)


func _see() -> void:
	for who in fighters:
		who.visible = who.hidden <= 0.0 and who.under <= 0.0 and (who.bush < 0 and who.cover <= 0.0 or who.seen > 0.0 or who.dash > 0.0) or not who.playing()
		if who.visible or who.under > 0.0:
			continue
		for other in fighters:
			if other.team != who.team and other.playing() and other.at.distance_squared_to(who.at) < NEAR * NEAR:
				who.visible = true
				break


## Throws towards way; far matters only for throws over the walls (metres). True = the snowball has left.
func throw(who: BattleFighter, way: Vector2, far := 99.0) -> bool:
	if over or not who.can_throw() or way == Vector2.ZERO:
		return false
	who.ammo -= 1.0
	who.pause = who.numbers.pause
	who.seen = 1.2
	who.drawn = who.draw
	who.draw = 0.0
	who.drawing = false
	who.show_triple = who.triple
	who.show_giant = who.giant
	who.triple = false
	who.giant = false
	_begin(who, who.numbers.throw, way.normalized(), clampf(far, 1.2, who.reach), false)
	who.show_long = 0.0
	thrown.emit(who)
	if royal:
		royal.thrown(who, who.show_way, far, false)
	if heist:
		heist.thrown(who, who.show_way, far, false)
	if boss:
		boss.thrown(who, who.show_way, far, false)
	_go_on(who, 0.0)
	for bot in bots:
		if bot.who.team != who.team:
			bot.warn(who)
	return true


## The star button.
func use_star(who: BattleFighter, way: Vector2, far := 99.0) -> bool:
	if over or not who.can_star() or way == Vector2.ZERO:
		return false
	who.star = 0.0
	who.stars += 1
	who.gold = who.gold_next()
	who.golden = 0 if who.gold else who.golden + 1
	who.star_more = who.star_base * (GOLD_MORE if who.gold else 1.0)
	if who.gold:
		_golden(who)
	_begin(who, BattleStyles.star_of(who.species).blocks, way.normalized(), clampf(far, 2.0, 8.5), true)
	who.show_long = BattleStyles.seconds(who.species)
	who.seen = who.show_long + 0.8
	star_used.emit(who)
	if royal:
		royal.thrown(who, who.show_way, who.show_far, true)
	if heist:
		heist.thrown(who, who.show_way, who.show_far, true)
	if boss:
		boss.thrown(who, who.show_way, who.show_far, true)
	_go_on(who, 0.0)
	return true


## The golden star does what the usual one does, only bigger, and before that: a golden wave, hearts for everybody near.
func _golden(who: BattleFighter) -> void:
	who.safe = maxf(who.safe, 1.2)
	for other in fighters:
		if not other.playing() or other.at.distance_to(who.at) > GOLD_WIDE:
			continue
		if other.team == who.team:
			if other.health < other.most:
				other.health = minf(other.most, other.health + GOLD_HEAL)
				healed.emit(other)
		else:
			_strike(other, 0.8, other.at - who.at, 11.0, who, false)
	golden_star.emit(who)


## The green button. to = metres from the penguin; zero = the gadget chooses. False = not now.
func use_gadget(who: BattleFighter, to := Vector2.ZERO) -> bool:
	if over or not who.can_gadget():
		return false
	if to == Vector2.ZERO:
		var enemy := target(who, 8.5) if who.gadget.own("AIM", "run") == "enemy" else null
		if enemy:
			to = lead(who, enemy, 0.7) - who.at
		elif boss and who.gadget.own("AIM", "run") == "enemy":
			to = boss.at - who.at
		else:
			to = (who.want if who.want != Vector2.ZERO else who.facing).normalized() * 4.0
	if to == Vector2.ZERO or not who.gadget.use(to):
		return false
	who.gadget.charge = 0.0
	if boss:
		boss.gadget(who)
	gadget_used.emit(who)
	return true


## The nearest thing the computer takes for somebody, or INF.
func bait(who: BattleFighter, reach: float) -> Vector2:
	var best := Vector2.INF
	for one in baits:
		if one.team != who.team and one.left > 0.0 and one.at.distance_to(who.at) < reach:
			reach = one.at.distance_to(who.at)
			best = one.at
	return best


func _begin(who: BattleFighter, blocks: Array, way: Vector2, far: float, star: bool) -> void:
	who.show = 0.0
	who.show_blocks = blocks
	who.show_done.fill(0)
	who.show_star = star
	who.show_way = way
	who.show_far = far
	who.facing = way
	who.marks = 0


## Does the blocks whose time has come.
func _go_on(who: BattleFighter, delta: float) -> void:
	who.show += delta
	if who.frozen > 0.0 and who.show_star:
		who.show = -1.0
		return
	var left := false
	for i in who.show_blocks.size():
		var block: Dictionary = who.show_blocks[i]
		var times: int = block.get("times", 1)
		var from: float = block.get("at", 0.0)
		while who.show_done[i] < times and who.show >= from + who.show_done[i] * float(block.get("every", 0.0)):
			who.show_done[i] += 1
			_do(who, block, who.show_done[i] - 1)
			if over or who.show < 0.0:
				return
		left = left or who.show_done[i] < times
	if not left and who.show >= who.show_long:
		who.show = -1.0


func _do(who: BattleFighter, block: Dictionary, turn: int) -> void:
	if who.show_triple and not who.show_star and block.do in ["own", "shots"]:
		var straight := who.show_way
		for side: float in [-0.32, 0.32]:
			who.show_way = straight.rotated(side)
			_do_once(who, block, turn)
		who.show_way = straight
	_do_once(who, block, turn)


func _do_once(who: BattleFighter, block: Dictionary, turn: int) -> void:
	var way := who.show_way
	var there := who.at
	var more := who.star_more if who.show_star else 1.35 if who.show_giant else 1.0
	match block.do:
		"own":
			who.kit.act(block, turn)
		"shots":
			_shots(who, block, turn)
		"rain":
			var times: int = block.times
			var area: float = block.area
			var spot := Vector2.from_angle(random.randf() * TAU) * sqrt(random.randf()) * area
			if block.has("grid"):  # like falling blocks of a game: column after column
				spot = Vector2((turn * 3 % 4 - 1.5) * area * 0.55, (turn / 4 % 4 - 1.5) * area * 0.55)
			elif block.has("ring"):
				spot = Vector2.from_angle((turn + random.randf() * 0.4) * TAU / times * 2.0) * lerpf(1.8, area, float(turn) / times)
			there = who.at + spot if block.has("here") else who.at + way * who.show_far + spot
			_lob(who, arena.keep_in(there, 0.3), block.shot)
		"boom":
			for other in fighters:
				if other.team != who.team and other.playing() and other.at.distance_to(who.at) < float(block.radius) * more:
					_touch_with(other, block)
					_strike(other, block.damage, other.at - who.at, block.push, who, false)
		"orbit":
			for i: int in block.count:
				var shot := _shoot(who, block.shot, who.at, Vector2.ZERO, block.seconds)
				shot.way = BattleShot.ORBIT
				shot.angle = i * TAU / int(block.count)
				shot.wide = block.wide
				shot.speed = block.get("speed", 5.2)
		"dash":
			who.dash_way = way
			who.dash_block = block
			who.dash = float(block.get("seconds", who.reach / float(block.fly))) * more
			who.dash_star = who.show_star
			who.marks = 0
			if block.has("over"):
				who.safe = maxf(who.safe, who.dash + 0.2)
		"leap":
			who.leap_from = who.at
			who.leap_to = arena.keep(who.at + way * maxf(3.5, who.show_far), BattleFighter.RADIUS)
			who.leap_long = block.seconds
			who.leap = who.leap_long
			who.safe = maxf(who.safe, who.leap_long + 0.15)
		"sweep":
			who.sweep = 0.26
			who.sweep_way = way
			who.sweep_radius = float(block.radius) * (1.35 if who.show_giant and not who.show_star else 1.0)
			who.sweep_angle = block.angle
			for other in fighters:
				var to := other.at - who.at
				if other.team != who.team and other.playing() and to.length() < who.sweep_radius and absf(way.angle_to(to)) < who.sweep_angle:
					who.marks |= 1 << other.index
					_strike(other, block.damage, to, block.push, who, not who.show_star)
		"guard":
			who.guard = block.seconds
			who.sweep = block.seconds
			who.sweep_way = way
			who.sweep_radius = block.radius
			who.sweep_angle = block.angle
		"heal":
			for other in fighters:
				if other.team == who.team and other.playing() and other.at.distance_to(who.at) < float(block.radius) * more and other.health < other.most:
					other.health = minf(other.most, other.health + float(block.snow))
					healed.emit(other)
		"shield":
			for other in fighters:
				if other.team == who.team and other.playing() and other.at.distance_to(who.at) < float(block.radius) * more:
					other.safe = maxf(other.safe, block.seconds)
		"fast":
			for other in fighters:
				if other.team == who.team and other.playing() and other.at.distance_to(who.at) < float(block.radius) * more:
					other.fast = block.seconds
		"hide":
			who.hidden = block.seconds
			who.seen = 0.0
		"magnet":
			for one in fishes:
				if one.lying() and one.at.distance_to(who.at) < float(block.radius) * more:
					one.from = one.at
					one.at = arena.keep(who.at + (one.at - who.at).limit_length(0.5), 0.5)
					one.age = 0.0
					one.fly = 0.5
					one.high = 1.0
					fish_out.emit(one)
		"zone":
			if not block.has("here"):
				there = arena.keep_in(who.at + way * who.show_far, 0.5)
			_pour(who, there, block, "flowers" if block.has("flowers") else block.get("look", "slush"))
	block_done.emit(who, block, there)


func _shots(who: BattleFighter, block: Dictionary, turn: int) -> void:
	var what: Dictionary = block.shot
	var count: int = block.get("count", 1)
	var way := who.show_way
	if block.has("wobble"):
		way = way.rotated(random.randf_range(-1.0, 1.0) * float(block.wobble))
	if what.get("way", "") == "lob":
		_lob(who, who.at + way * who.show_far, what)
		return
	var far: float = what.get("far", who.reach)
	var fly: float = what.fly
	var more := 1.0
	if who.numbers.has("draw") and not who.show_star:
		var draw: Dictionary = who.numbers.draw
		far *= lerpf(1.0, draw.far, who.drawn)
		fly *= lerpf(1.0, draw.fly, who.drawn)
		more = lerpf(1.0, draw.damage, who.drawn)
		way = way.rotated(random.randf_range(-1.0, 1.0) * float(draw.shake) * (1.0 - who.drawn))
	var life := far / fly
	if what.has("gain"):  # the time to fly so far while getting faster
		life = (sqrt(fly * fly + 2.0 * float(what.gain) * far) - fly) / float(what.gain)
	var spread: float = block.get("spread", 0.0)
	for i in count:
		var side := (float(i) / (count - 1) - 0.5) if count > 1 else 0.0
		var out := way.rotated(side * spread)
		if block.has("ring"):
			out = Vector2.from_angle((i + 0.5 * (turn % 2)) * TAU / count)
		var hand := who.at + out * float(what.get("from", 0.4))
		if block.has("beside"):
			hand += way.orthogonal() * side * float(block.beside)
			if block.has("herd"):
				hand += way.orthogonal() * float(block.beside) / count * 0.5 * (turn % 2) - way * (0.8 * (i % 2) + 0.3 * (i % 3))  # no soldiers
			elif arena.touched(hand, 0.1) != -1:
				continue
		var shot := _shoot(who, what, hand, out * fly, life)
		shot.once = block.has("once")
		shot.damage *= more
		if what.has("curve"):
			var side_ := float(what.curve) * (1.0 if block.has("ring") or shot.born % 2 == 0 else -1.0)
			var chord := far if block.has("ring") else clampf(who.show_far, 1.5, far)
			shot.velocity = shot.velocity.rotated(side_)
			shot.bend_for = chord * side_ / sin(side_) / fly
			shot.bend = -2.0 * side_ / shot.bend_for
			shot.life = maxf(life, shot.bend_for)
		if what.get("way", "") == "boomerang":
			shot.way = BattleShot.BOOMERANG
			shot.to = who.at + out * far
			shot.life = 3.0


## The enemy to throw at: the nearest one that can be seen, better without a wall in between.
func target(who: BattleFighter, reach: float) -> BattleFighter:
	var best: BattleFighter = null
	var least := INF
	for other in fighters:
		if other.team == who.team or not other.playing() or not other.visible:
			continue
		var far := other.at.distance_to(who.at)
		if far > reach:
			continue
		if other.safe > 0.3:
			far += 4.0
		if who.numbers.aim != "spot" and far < least and not arena.clear(who.at, other.at):
			far += 5.0
		if far < least:
			least = far
			best = other
	return best


## Where the enemy will be when the snow gets there; part = how much of that is known, 0..1.
func lead(who: BattleFighter, enemy: BattleFighter, part := 1.0) -> Vector2:
	var time_ := who.at.distance_to(enemy.at) / who.fly / (lerpf(1.0, who.numbers.draw.fly, who.draw) if who.numbers.has("draw") else 1.0)
	return enemy.at + enemy.velocity * time_ * part


## A tap without aiming: at the nearest enemy, or straight ahead. The way there in metres.
func easy_aim(who: BattleFighter, star := false) -> Vector2:
	var enemy := target(who, maxf(6.5, who.star_reach if star else who.reach * 1.1))
	if heist:  # the safe, unless somebody is nearer
		var safe := heist.other(who.team)
		var far := safe.at.distance_to(who.at) - BattleHeist.WIDE
		if far < (who.star_reach if star else who.reach) and (enemy == null or enemy.at.distance_to(who.at) > far) and (who.numbers.aim == "spot" or star or arena.clear(who.at, safe.at)):
			return safe.at - who.at
	if boss:  # a kid that is very near, otherwise always him
		var kid := boss.kid_near(who.at, 3.2)
		if kid and boss.at.distance_to(who.at) > kid.at.distance_to(who.at) + BattleBoss.WIDE:
			return kid.at - who.at
		return boss.at - who.at
	if enemy:
		return lead(who, enemy, 0.8) - who.at
	if not star and who.numbers.throw[0].has("shot") and who.numbers.throw[0].shot.has("mend"):  # nobody to hit: a friend may need it
		for friend in fighters:
			if friend != who and friend.team == who.team and friend.playing() and friend.health < friend.most and friend.at.distance_to(who.at) < who.reach:
				return lead(who, friend, 0.8) - who.at
	var crate := royal.crate_near(who.at, maxf(who.star_reach if star else who.reach, 3.0)) if royal else null
	if crate:
		return crate.at - who.at
	return who.facing * minf(4.5, who.reach * 0.7)


func _dash(who: BattleFighter, delta: float) -> void:
	who.dash -= delta
	var fly: float = who.dash_block.fly
	if (who.dash_star or who.dash_block.has("steer")) and who.want != Vector2.ZERO:
		who.dash_way = Vector2.from_angle(rotate_toward(who.dash_way.angle(), who.want.angle(), 5.0 * delta))
	who.facing = who.dash_way
	who.velocity = who.dash_way * fly
	if who.dash_star and fmod(who.dash, 0.8) + delta >= 0.8:
		who.marks = 0  # the same one may be bumped again
	var wide: float = who.dash_block.get("wide", 1.0)
	for other in fighters:
		if other.team == who.team or not other.playing() or who.marks & (1 << other.index) or who.dash_block.has("over"):
			continue
		if other.at.distance_squared_to(who.at) < wide * wide:
			who.marks |= 1 << other.index
			_strike(other, who.dash_block.damage, who.dash_way + (other.at - who.at).normalized(), who.dash_block.push, who, not who.dash_star)
	if who.dash <= 0.0:
		who.velocity *= 0.4
		if who.dash_block.has("land"):
			who.at = arena.keep(who.at, BattleFighter.RADIUS)
			_do(who, who.dash_block.land, 0)


## The mop turns the snowballs of the others back.
func _sweep_back(who: BattleFighter) -> void:
	if who.sweep <= 0.0:
		_send_back(who, 1.7)
	else:
		_send_back(who, who.sweep_radius, who.sweep_way, who.sweep_angle)


## All snowballs of the others that come so near (all around, or only in front) fly home.
func _send_back(who: BattleFighter, far: float, ahead := Vector2.ZERO, angle := 0.0) -> void:
	var around := ahead == Vector2.ZERO
	for shot in shots:
		if not shot.alive or shot.team == who.team or shot.heavy or shot.soft or shot.way == BattleShot.ORBIT:
			continue
		var to := shot.at - who.at
		if to.length_squared() > far * far or not around and absf(ahead.angle_to(to)) > angle or shot.height > 1.6:
			continue
		var home := (shot.owner.at - shot.at).normalized() if shot.owner.playing() else to.normalized()
		if shot.spec.has("own"):  # only its kit knows how it flies: from now on a usual snowball
			shot.spec = shot.spec.duplicate()
			shot.spec.erase("own")
		shot.way = BattleShot.STRAIGHT
		shot.velocity = home * maxf(9.0, shot.velocity.length())
		shot.owner = who
		shot.team = who.team
		shot.marks = 0
		shot.age = 0.0
		shot.life = 0.8
		shot.wave = 0.0
		shot.bend = 0.0
		shot.hop = 0.0
		shot.height = 0.62
		turned_back.emit(shot)


# --- flying things ---

func _shoot(who: BattleFighter, what: Dictionary, at: Vector2, velocity: Vector2, life: float) -> BattleShot:
	var shot := shots[0]
	for one in shots:
		if not one.alive:
			shot = one
			break
	shot.take(what)
	_born += 1
	shot.born = _born
	shot.alive = true
	shot.way = BattleShot.STRAIGHT
	shot.owner = who
	shot.team = who.team
	shot.from_star = who.show_star and who.show >= 0.0
	if shot.from_star and who.star_more > 1.0:
		shot.radius *= who.star_more
		shot.small = shot.radius
		shot.big *= who.star_more
		shot.splash *= who.star_more
		shot.damage *= who.star_more
	elif who.show_giant and who.show >= 0.0:
		shot.radius *= 1.8
		shot.small = shot.radius
		shot.big *= 1.5
		shot.splash *= 1.3
		shot.damage *= 1.4
		shot.push *= 1.5
	shot.at = at
	shot.from = at
	shot.velocity = velocity
	shot.life = life
	shot.once = false
	return shot


func _lob(who: BattleFighter, to: Vector2, what: Dictionary) -> void:
	var from := who.at + (to - who.at).normalized() * 0.4
	var time_ := clampf(from.distance_to(to) / float(what.fly), 0.42, 0.9)
	if what.has("fall"):  # straight from the sky
		from = to
		time_ = 0.6
	var shot := _shoot(who, what, from, (to - from) / time_, time_)
	shot.way = BattleShot.LOB
	shot.to = to


func _fly(shot: BattleShot, delta: float) -> void:
	shot.age += delta
	if shot.spec.has("own"):
		shot.owner.kit.fly(shot, delta)
		return
	shot.at += shot.velocity * delta
	var t := shot.age / shot.life
	match shot.way:
		BattleShot.LOB:
			shot.height = 7.0 * (1.0 - t * t) if shot.fall else 0.7 * (1.0 - t) + sin(minf(t, 1.0) * PI) * 2.6
			if t >= 1.0:
				_burst(shot)
			return
		BattleShot.ORBIT:
			if not shot.owner.playing() or t >= 1.0:
				_end(shot)
				return
			shot.angle += shot.speed * delta
			shot.at = shot.owner.at + Vector2.from_angle(shot.angle) * lerpf(0.9, shot.wide, sin(minf(t, 1.0) * PI * 0.62))
			if fmod(shot.age, 0.6) < delta:
				shot.marks = 0
			_touch(shot)
			return
		BattleShot.BOOMERANG:
			shot.angle += 16.0 * delta
			var speed: float = shot.spec.fly
			if shot.back:
				var home := shot.owner.at - shot.at
				shot.velocity = shot.velocity.lerp(home.normalized() * speed * 1.05, 1.0 - exp(-9.0 * delta))
				if home.length_squared() < 0.6 or shot.age > shot.life or not shot.owner.playing():
					if shot.look == "heart" and shot.owner.playing():
						shot.owner.health = minf(shot.owner.most, shot.owner.health + shot.slow)
						healed.emit(shot.owner)
					_end(shot)
					return
			elif shot.at.distance_squared_to(shot.from) >= (shot.to - shot.from).length_squared() * 0.86 or arena.touched(shot.at, shot.radius * 0.6) != -1:
				shot.back = true
				shot.marks = 0
			else:
				shot.velocity = (shot.to - shot.from).normalized() * speed * lerpf(1.0, 0.55, minf(1.0, shot.at.distance_to(shot.from) / maxf(0.1, shot.to.distance_to(shot.from))))
			_touch(shot)
			return
	if shot.big > 0.0:
		shot.radius = lerpf(shot.small, shot.big, minf(1.0, t * (2.0 if shot.heavy else 1.0)))
	if shot.gain > 0.0:
		shot.velocity += shot.velocity.normalized() * shot.gain * delta
	if shot.bend != 0.0 and shot.age < shot.bend_for:  # glides like a bird
		shot.velocity = shot.velocity.rotated(shot.bend * delta)
	elif shot.turn > 0.0:
		_follow(shot, delta)
	if shot.wave > 0.0:  # like a fish: from side to side
		shot.at += shot.velocity.normalized().orthogonal() * cos(shot.age * 11.0) * 11.0 * shot.wave * delta
	if shot.spec.has("trail") and shot.age > 0.05 and fmod(shot.age, shot.spec.trail.every) < delta and shot.way == BattleShot.STRAIGHT:
		_pour(shot.owner, shot.at, shot.spec.trail, shot.spec.trail.look)
	if shot.soft:
		shot.velocity *= exp(-1.2 * delta)
	if shot.roll:
		shot.height = shot.radius
	elif shot.hop > 0.0:
		var far := shot.age * shot.velocity.length() / HOP + 0.35
		shot.height = 0.22 + shot.hop * absf(sin(far * PI))
		if floorf(far) > floorf(far - delta * shot.velocity.length() / HOP):
			hopped.emit(shot)
	elif not shot.soft and t > 0.75:
		shot.height = lerpf(0.62, 0.25, (t - 0.75) * 4.0)
	if shot.heavy:
		for who in fighters:  # takes everybody along
			if shot.marks & (1 << who.index) and who.playing() and who.at.distance_squared_to(shot.at) < pow(shot.radius + 0.6, 2):
				who.push = shot.velocity * 0.95
		if arena.outside(shot.at + shot.velocity.normalized() * 0.5) and shot.velocity.dot(shot.at) > 0.0:
			t = 1.0
	if t >= 1.0:
		_burst(shot)
		return
	if not shot.heavy and not (shot.spec.has("over") and not arena.outside(shot.at)):
		var wall := arena.touched(shot.at, minf(shot.radius, 0.3) * 0.8)
		if wall != -1:
			if shot.bounce > 0:
				_bounce(shot, wall, delta)
			else:
				_burst(shot)
				return
	if shot.spec.has("smash"):
		for other in shots:
			if other.alive and other.team != shot.team and not other.heavy and not other.soft and other.way != BattleShot.ORBIT and other.height < 1.6 \
					and other.at.distance_squared_to(shot.at) < pow(shot.radius + other.radius, 2):
				other.alive = false
				splat.emit(other, other.radius)
	_touch(shot)


## Turns gently towards the nearest enemy in front of it.
func _follow(shot: BattleShot, delta: float) -> void:
	var best := Vector2.ZERO
	var least := 7.5 * 7.5
	for who in fighters:
		if who.team == shot.team or not who.playing() or not who.visible or shot.marks & (1 << who.index):
			continue
		var to := who.at - shot.at
		if to.length_squared() < least and (shot.velocity.dot(to) > 0.0 or shot.from_star):
			least = to.length_squared()
			best = to
	if best != Vector2.ZERO:
		shot.velocity = shot.velocity.rotated(clampf(shot.velocity.angle_to(best), -shot.turn * delta, shot.turn * delta))


func _bounce(shot: BattleShot, wall: int, delta: float) -> void:
	var small := minf(shot.radius, 0.3) * 0.8
	var out := (arena.walls[wall].push(shot.at, small) if wall >= 0 else arena.keep_in(shot.at, small)) - shot.at
	shot.at += out
	out = out.normalized()
	if shot.velocity.dot(out) < 0.0:
		shot.velocity = shot.velocity.bounce(out)
		shot.bounce -= 1
		shot.marks = 0
		bounced.emit(shot.at)
	shot.at += shot.velocity * delta * 0.5


## Does it meet somebody of the other team?
func _touch(shot: BattleShot) -> void:
	for who in fighters:
		if shot.mend > 0.0 and who.team == shot.team and who != shot.owner and who.playing() and who.health < who.most and not shot.marks & (1 << who.index) and who.at.distance_squared_to(shot.at) < pow(shot.radius + BattleFighter.RADIUS + 0.15, 2):
			shot.marks |= 1 << who.index  # flies on: a heart for everybody
			who.health = minf(who.most, who.health + shot.mend)
			healed.emit(who)
		if who.team == shot.team or not who.playing() or shot.marks & (1 << who.index):
			continue
		var near := shot.radius + BattleFighter.RADIUS
		if who.at.distance_squared_to(shot.at) > near * near:
			continue
		if shot.once:
			if shot.owner.marks & (1 << who.index):
				continue
			shot.owner.marks |= 1 << who.index
		shot.marks |= 1 << who.index
		if shot.splash > 0.0:
			_burst(shot)
			return
		_touch_with(who, shot.spec)
		var damage := shot.damage
		if shot.roll and not shot.heavy:
			damage *= lerpf(0.75, 1.5, minf(1.0, shot.age / shot.life))
		_strike(who, damage, shot.velocity if shot.way != BattleShot.ORBIT else who.at - shot.owner.at, shot.push, shot.owner, not shot.from_star)
		if shot.owner.kit:
			shot.owner.kit.touched(shot, who)
			if not shot.alive:
				return
		if shot.spec.has("fetch"):
			_fetch(shot, who)
		if shot.chain > 0:  # leaps to somebody else
			shot.chain -= 1
			_leap(shot, who)
			return
		if shot.way == BattleShot.STRAIGHT and not shot.pierce and not shot.heavy:
			_burst(shot)
			return


## A little heart flies home; it can hit nobody.
func _fetch(shot: BattleShot, from: BattleFighter) -> void:
	var heart := _shoot(shot.owner, FETCHED, from.at, (from.at - shot.owner.at).normalized() * 3.0, 2.0)
	heart.way = BattleShot.BOOMERANG
	heart.back = true
	heart.marks = -1
	heart.slow = shot.spec.fetch


func _leap(shot: BattleShot, from: BattleFighter) -> void:
	var next: BattleFighter = null
	var least := 5.5
	for who in fighters:
		if who.team != shot.team and who != from and who.playing() and who.visible and who.at.distance_to(from.at) < least:
			least = who.at.distance_to(from.at)
			next = who
	if next == null:
		_burst(shot)
		return
	shot.marks = 1 << from.index
	shot.velocity = (next.at - shot.at).normalized() * shot.velocity.length()
	shot.age = 0.0
	shot.life = 0.7


## Slow, frozen or asleep.
func _touch_with(who: BattleFighter, what: Dictionary) -> void:
	if who.safe > 0.0:
		return
	who.slow = maxf(who.slow, what.get("slow", 0.0))
	who.frozen = maxf(who.frozen, what.get("freeze", 0.0))
	if what.has("sleep"):
		who.frozen = maxf(who.frozen, what.sleep)
		who.asleep = who.frozen
	if what.has("hot") and who.cool <= 0.0:
		who.hot = what.hot
		who.cool = who.hot + COOL
		got_hot.emit(who)
	who.dizzy = maxf(who.dizzy, what.get("dizzy", 0.0))


## The end of a flight: a splash, a puddle, pieces.
func _burst(shot: BattleShot) -> void:
	shot.alive = false
	if not shot.soft:
		splat.emit(shot, maxf(shot.radius, shot.splash))
	if shot.splash > 0.0:
		for who in fighters:
			if who.team != shot.team and who.playing() and who.at.distance_squared_to(shot.at) < shot.splash * shot.splash:
				_touch_with(who, shot.spec)
				_strike(who, shot.damage, who.at - shot.at, shot.push, shot.owner, not shot.from_star)
	if shot.spec.has("leave"):
		_pour(shot.owner, shot.at, shot.spec.leave, shot.spec.leave.get("look", "potion"))
	if shot.owner.kit:
		shot.owner.kit.burst(shot)
	if shot.split > 0:
		var marks := shot.marks
		var owner := shot.owner
		var from := shot.at
		var ahead := shot.velocity.angle()
		var star := shot.from_star
		var count := shot.split
		for i in count:
			var out := Vector2.from_angle(ahead + (float(i) / (count - 1) - 0.5) * 2.6)
			var piece := _shoot(owner, SEED, from, out * SEED.fly, 0.3)
			piece.marks = marks
			piece.from_star = star


func _end(shot: BattleShot) -> void:
	shot.alive = false


func _pour(who: BattleFighter, at: Vector2, what: Dictionary, look: String) -> void:
	for zone in zones:
		if zone.alive:
			continue
		zone.alive = true
		zone.at = at
		zone.radius = what.radius
		zone.team = who.team
		zone.owner = who
		zone.left = what.seconds
		zone.long = what.seconds
		zone.damage = what.get("damage", 0.0)
		zone.heal = what.get("heal", 0.0)
		zone.fast = what.get("fast", 0.0)
		zone.slip = what.get("slip", 0.0)
		zone.stick = what.get("stick", 0.3)
		zone.look = look
		return


func _puddle(zone: Zone, delta: float) -> void:
	zone.left -= delta
	if zone.left <= 0.0:
		zone.alive = false
		return
	for who in fighters:
		if not who.playing() or who.at.distance_squared_to(zone.at) > zone.radius * zone.radius:
			continue
		if zone.slip > 0.0:  # dust: friends run, the others slide
			if who.team == zone.team:
				who.fast = maxf(who.fast, zone.fast)
			elif who.safe <= 0.0:
				who.slip = maxf(who.slip, zone.slip)
		elif who.team != zone.team:
			if who.safe <= 0.0:
				who.slow = maxf(who.slow, zone.stick)
				who.health -= zone.damage * delta
				who.rest = 0.0
				if who.health <= 0.01:
					_cover(who, zone.owner)
		elif zone.heal > 0.0:
			who.health = minf(who.most, who.health + zone.heal * delta)


func _strike(who: BattleFighter, damage: float, way: Vector2, strong: float, by: BattleFighter, charges: bool) -> void:
	if not who.playing() or who.safe > 0.0:
		return
	if who.ward > 0.0:  # the star on the belt takes it
		who.ward = 0.0
		who.safe = 0.35
		guarded.emit(who)
		return
	if who.steady > 0.0 or who.big > 0.0:
		damage *= 0.5
		strong = 0.0
	if who.guard > 0.0 and way.dot(who.sweep_way) < 0.0:  # onto the shield
		damage *= 0.25
		strong *= 0.3
		guarded.emit(who)
	damage *= (1.0 + BattleRoyal.HARDER * mini(by.power, BattleRoyal.MOST)) / (1.0 + BattleRoyal.TOUGHER * mini(who.power, BattleRoyal.MOST))
	if royal and who.human:
		damage *= royal.kind
	who.health -= damage
	who.rest = 0.0
	who.seen = 1.0
	who.push += way.normalized() * strong
	by.hits += damage
	if charges:
		by.star = minf(1.0, by.star + damage / by.need)
	if by.drink > 0 and damage > 0.3 and by.playing():
		by.drink -= 1
		if by.health < by.most:
			by.health = minf(by.most, by.health + 0.9)
			healed.emit(by)
	hit.emit(who, damage, by)
	if who.health <= 0.01:
		_cover(who, by)


## All hearts gone: a snowman, and half of the fish jump out.
func _cover(who: BattleFighter, by: BattleFighter) -> void:
	who.falls += 1
	if together > 0 and by.team != who.team:
		var points := 2 if who == crown else 1
		by.points += points
		scored.emit(by, who, points)
		if royal == null:
			_crown()
	who.health = 0.0
	who.snowman = royal.fallen(who) if royal else BattleFighter.SNOWMAN
	who.velocity = Vector2.ZERO
	who.push = Vector2.ZERO
	who.show = -1.0
	who.dash = 0.0
	who.frozen = 0.0
	who.asleep = 0.0
	who.fast = 0.0
	who.slip = 0.0
	who.leap = 0.0
	who.draw = 0.0
	who.drawing = false
	who.hot = 0.0
	who.cool = 0.0
	who.guard = 0.0
	who.sweep = 0.0
	who.hidden = 0.0
	who.safe = 0.0
	who.slow = 0.0
	who.dizzy = 0.0
	who.forget()
	who.gadget.fallen()
	if who.kit:
		who.kit.fallen()
	var count := ceili(who.fish / 2.0)  # the other half stays: nobody loses everything
	who.fish -= count
	for i in count:
		var way := Vector2.from_angle((i + random.randf() * 0.6) * TAU / count)
		_jump_out(who.at, arena.keep(who.at + way * random.randf_range(1.0, 1.9), 0.5), 0.55, 1.3)
	became_snowman.emit(who, by)


func _wake(who: BattleFighter) -> void:
	who.snowman = 0.0
	woke.emit(who)  # the old place is still there
	who.at = royal.home(who) if royal else _home(who) if together > 0 else arena.spawns[who.team][who.index % 3]
	who.velocity = Vector2.ZERO
	who.facing = Vector2.RIGHT if who.team == 0 else Vector2.LEFT
	if together > 0:
		who.facing = who.at.direction_to(arena._middle)
	who.health = who.most
	who.ammo = 3.0
	who.safe = BattleFighter.SAFE * (1.6 if royal else 1.0)
	who.rest = 99.0


# --- fish ---

func _jump_out(from: Vector2, to: Vector2, fly: float, high: float) -> void:
	for one in fishes:
		if one.alive:
			continue
		one.alive = true
		one.from = from
		one.at = to
		one.age = 0.0
		one.fly = fly
		one.high = high
		fish_out.emit(one)
		return


func _fish(delta: float) -> void:
	_next_fish -= delta
	if _next_fish <= 0.0:
		_next_fish = FISH_EVERY * random.randf_range(0.85, 1.15)
		var to := -_mirror  # every second one lands opposite the last: nobody is luckier
		if _mirror == Vector2.INF:
			to = arena.hole + Vector2.from_angle(random.randf() * TAU) * (arena.hole_radius + random.randf_range(0.9, 3.4))
			_mirror = to
		else:
			_mirror = Vector2.INF
		var gap := team_fish(0) - team_fish(1)
		if absi(gap) >= 4 and to.x * gap > 0.0:  # a little help for the team that is behind
			to.x = 2.0 * arena.hole.x - to.x
		_jump_out(arena.hole, arena.keep(to, 0.5), 0.9, 2.4)
	for one in fishes:
		if not one.alive:
			continue
		one.age += delta
		if one.age < one.fly:
			continue
		for who in fighters:
			if who.playing() and who.frozen <= 0.0 and who.at.distance_squared_to(one.at) < 0.72:
				one.alive = false
				who.taken += 1
				if heist:  # only a snack
					_eat(who)
				else:
					who.fish += 1
				fish_taken.emit(one, who)
				break


func _judge() -> void:
	var blue := team_fish(0)
	var orange := team_fish(1)
	if blue >= GOAL or orange >= GOAL or time >= TIME and blue != orange:
		over = true
		winner = 0 if blue > orange else 1
		finished.emit(winner)
	elif time >= TIME and not overtime:
		overtime = true
		overtime_began.emit()


# --- the hunt on the big maps ---

## Fish lie about everywhere: one gives a heart back and a piece of the star.
func _snacks(delta: float) -> void:
	_next_fish -= delta
	if _next_fish <= 0.0:
		_next_fish = HUNT_FISH * random.randf_range(0.8, 1.2)
		var lying := 0
		for one in fishes:
			lying += int(one.alive)
		if lying < (3 if boss else HUNT_FISHES):
			var at := arena._middle + Vector2.from_angle(random.randf() * TAU) * arena.size * sqrt(random.randf()) * 0.88
			at = arena.keep(at, 0.6)
			if arena.roomy(at, 0.55) and arena.pad_at(at) == null and (royal == null or royal.inside(at, 1.0)):
				_jump_out(at, at, 0.6, 1.4)
	for one in fishes:
		if not one.alive:
			continue
		one.age += delta
		if one.age < one.fly:
			continue
		for who in fighters:
			if who.playing() and who.frozen <= 0.0 and who.leap <= 0.0 and who.at.distance_squared_to(one.at) < 0.72:
				one.alive = false
				who.taken += 1
				_eat(who)
				fish_taken.emit(one, who)
				break


func _eat(who: BattleFighter) -> void:
	who.star = minf(1.0, who.star + FISH_STAR)
	if who.health < who.most:
		who.health = minf(who.most, who.health + FISH_HEART * who.most / 6.0)
		healed.emit(who)


## The crown is for the best one of the best team; whoever has it keeps it until somebody has more.
func _crown() -> void:
	var best := ranking()[0]
	var now := crown if crown and crown.team == best else null
	if crown and now == null and team_points(crown.team) == team_points(best):
		return
	for who in fighters:
		if who.team == best and who.points > (now.points if now else 0):
			now = who
	if now != crown and team_points(best) >= 2:
		crown = now
		crowned.emit(crown)


func _judge_hunt() -> void:
	var most := 0
	var best := -1
	var same := false
	for team in teams():
		var points := team_points(team)
		if points > most:
			most = points
			best = team
			same = false
		elif points == most:
			same = true
	if not same and best >= 0 and (most >= goal or time >= HUNT_TIME):
		over = true
		winner = best
		finished.emit(winner)
	elif time >= HUNT_TIME and not overtime:
		overtime = true
		overtime_began.emit()
