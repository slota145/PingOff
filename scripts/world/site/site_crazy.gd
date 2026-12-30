class_name SiteCrazy
## The four crazy machines of the building site: robot, giant vacuum cleaner, snowball roller, monster truck. Only rules, called by SiteMachine (m), which keeps all
## their numbers; site_machine_actor.gd shows them.

const KINDS: Array[String] = ["robot", "vacuum", "snowball", "monster"]
## The robot hits so far (m from its middle) and so high; the third blow comes from both fists.
const ARM := 4.2
const TOP := 5.4
## The vacuum cleaner: so many things fit in, it pulls from so far (seen from the horn), and from a house only when it is near.
const ROOM := 12
const PULL := 7.0
const NEAR := 2.9
const CONE := 0.8
## The snowball: radius at first and at most, how much it grows on every metre.
const SMALL := 0.55
const BIG := 1.9
const GROWS := 0.045
const MOST := 4
## The monster truck jumps so fast (m/s), and once more with a somersault.
const JUMP := 8.6
const FLIP := 5.6
const TURN := 0.75


## One snowball on its own way.
class Ball:
	extends RefCounted
	var at := Vector2.ZERO
	var high := 0.0
	var move := Vector2.ZERO
	var r := SMALL
	var spin := Basis.IDENTITY
	var age := 0.0

	func place() -> Vector3:
		return Vector3(at.x, high + r, at.y)


# --- where the button works ---

static func aim(m: SiteMachine) -> void:
	m.mark = Vector3.INF
	m.mark_block = null
	m.mark_toy = null
	match m.kind:
		"vacuum":
			if m.act == "suck":
				return
			var some: Variant = prey(m) if m.bag.size() < ROOM else null
			m.spits = not m.bag.is_empty() and some == null or m.act == "spit"
			if m.spits:
				_line(m, 20.0, 5.0)
			elif some is SiteBlocks.Block:
				m.mark_block = some
				m.mark = m.mark_block.at
			elif some is SiteToys.Toy:
				m.mark_toy = some
				m.mark = m.mark_toy.place() + Vector3(0, 0.7, 0)
		"snowball":
			_line(m, 22.0, m.snow * 2.0 + 0.6)


## The first standing block straight ahead.
static func _line(m: SiteMachine, far: float, top: float) -> void:
	var ahead := SiteMachine.way(m.yaw)
	var least := far
	for block in m.blocks.all:
		if block.state != SiteBlocks.STAND or block.at.y - m.high > top:
			continue
		var off := Vector2(block.at.x, block.at.z) - m.at
		var away := off.dot(ahead)
		if away > 1.5 and absf(off.cross(ahead)) < 1.0 and away + absf(block.at.y - m.high - 1.0) * 0.3 < least:
			least = away + absf(block.at.y - m.high - 1.0) * 0.3
			m.mark_block = block
			m.mark = block.at


# --- the robot ---

static func robot(m: SiteMachine, delta: float) -> void:
	m.time += delta
	m.working = m.act != ""
	match m.act:
		"":
			m._turn_cab(delta)
			m.pause -= delta
			if m.pause < 0.0:
				m.blows = 0
			if not m._goes():
				return
			var some := m.find(ARM, 0.9, TOP)
			if some == null and m._closer(ARM, 0.9, TOP):
				return
			m._target = some
			var ahead := m.at + SiteMachine.way(m.facing()) * 3.0
			m._goal = some.at if some else Vector3(ahead.x, m.high + 1.7, ahead.y)
			if m.wish != Vector3.INF and some == null:
				var off := (Vector2(m.wish.x, m.wish.z) - m.at).limit_length(3.4)
				m._goal = Vector3(m.at.x + off.x, maxf(m.wish.y, m.high + 0.9), m.at.y + off.y)
			m.wish = Vector3.INF
			m._start("punch" if m.blows < 2 else "slam")
		"punch":
			var flat := Vector2(m._goal.x, m._goal.z)
			_face(m, flat, delta)
			var off := flat - m.at
			if m.time > 0.08 and m.time < 0.22 and off.length() > 3.0:  # one step into the blow
				m.speed = maxf(m.speed, 4.0 * maxf(0.0, off.normalized().dot(SiteMachine.way(m.yaw))))
			if m.time > 0.2 and not m._done:
				m._done = true
				var ahead := off.normalized() if off.length() > 0.1 else SiteMachine.way(m.yaw)
				var push := Vector3(ahead.x, 0.3, ahead.y) * 9.5
				var fist := Vector3(m.at.x, m._goal.y, m.at.y) + Vector3(ahead.x, 0, ahead.y) * clampf(off.length(), 1.8, ARM)
				var met := m.blocks.inside(fist, 0.5)
				if m._target and not m._target in met and m._target.state != SiteBlocks.GONE and m._target.at.distance_to(fist) < 2.4:
					met.append(m._target)
				for block in met:
					m.blocks.hit(block, 3, push)
				var hits := met.size()
				if m.toys:
					hits += m.toys.struck(fist, 1.0, ahead * 12.0)
				m.punched.emit(fist, hits > 0)
				if hits > 0:
					m.smashed.emit(fist, 0.65)
			if m.time > 0.42:
				m.blows += 1
				m.pause = 0.9
				m._start("")
		"slam":  # both fists: the ground shakes
			_face(m, Vector2(m._goal.x, m._goal.z), delta)
			if m.time > 0.56 and not m._done:
				m._done = true
				var ahead := SiteMachine.way(m.yaw + m.cab)
				var flat := m.at + ahead * 2.9
				var there := Vector3(flat.x, m.ground.height(flat) + 0.6, flat.y)
				m.ground.dig(flat, 1.8, 0.35)
				m.blocks.blast(there + Vector3(0, 0.4, 0), 2.0, 3, 8.5)
				m.blocks.tremble(there, 9.0)
				if m.toys:
					m.toys.touch(there, 3.2, 0.9)
				m.pounded.emit(there)
			if m.time > 1.0:
				m.blows = 0
				m._start("")


static func _face(m: SiteMachine, to: Vector2, delta: float) -> void:
	m._swing = 0.0
	m.cab = wrapf(lerp_angle(m.cab, m._cab_to(to), 1.0 - exp(-16.0 * delta)), -PI, PI)


# --- the vacuum cleaner ---

## The middle of the horn.
static func horn(m: SiteMachine) -> Vector3:
	var flat := m.front(2.0) + SiteMachine.way(m.yaw + m.cab) * 2.0
	return Vector3(flat.x, m.high + 0.75, flat.y)


static func _in_cone(m: SiteMachine, spot: Vector2, far: float) -> bool:
	var off := spot - m.front(1.4)
	return off.length() < far + 2.6 and (off.length() < 1.0 or absf(angle_difference(m.yaw, atan2(off.x, off.y))) < CONE)


## The nearest thing it could swallow: a loose block, one of a house right in front, a thing for the town. (Block, Toy or null)
static func prey(m: SiteMachine) -> Variant:
	var best: Variant = null
	var least := INF
	var here := horn(m)
	for block in m.blocks.all:
		if absf(block.at.x - here.x) > PULL + 1.0:
			continue
		if block.state in [SiteBlocks.GONE, SiteBlocks.HELD] or block.rolled or block.at.y - m.high > 6.0:
			continue
		var far := NEAR if block.state == SiteBlocks.STAND else PULL
		var away := block.at.distance_to(here)
		if away < least and Vector2(block.at.x - here.x, block.at.z - here.z).length() < far and _in_cone(m, Vector2(block.at.x, block.at.z), far):
			least = away
			best = block
	if m.toys:
		for toy in m.toys.all:
			if SiteToys.is_decor(toy.kind) and m.toys.liftable(toy) and _in_cone(m, toy.at, 5.0):
				var away := toy.place().distance_to(here)
				if away < least and away < 5.0:
					least = away
					best = toy
	return best


static func vacuum(m: SiteMachine, delta: float) -> void:
	m.time += delta
	var to := m.mark if m.mark != Vector3.INF else Vector3.INF
	match m.act:
		"":
			if m._goes():
				m.wish = Vector3.INF
				m.spat = 0.0
				m._start("spit" if m.spits else "suck")
		"suck":
			m.working = true
			to = _suck(m, delta)
			if not m.held and m.time > 0.7:
				m._start("")
			elif m.bag.size() >= ROOM:
				m.spat = -0.25
				m._start("spit")
		"spit":
			m.working = true
			m.spat += delta
			while m.spat > 0.09 and not m.bag.is_empty():
				m.spat -= 0.09
				_spit(m)
			if m.bag.is_empty() and m.time > 0.3:
				m._start("")
	var goal := 0.0
	if to != Vector3.INF:
		var off := Vector2(to.x, to.z) - m.front(2.0)
		goal = clampf(angle_difference(m.yaw, atan2(off.x, off.y)), -0.65, 0.65)
	m.cab = lerpf(m.cab, goal, 1.0 - exp(-7.0 * delta))
	m.load = lerpf(m.load, m.bag.size() / float(ROOM), 1.0 - exp(-10.0 * delta))


## Everything loose flies to the horn; a house gives its blocks one by one. Returns where the horn looks.
static func _suck(m: SiteMachine, delta: float) -> Vector3:
	var here := horn(m)
	var out := Vector3.INF
	var least := INF
	for block in m.blocks.all:
		if not (block.state == SiteBlocks.FALL or block.state == SiteBlocks.REST) or block.rolled:
			continue
		var off := here - block.at
		var away := off.length()
		if away > PULL + 1.0 or not _in_cone(m, Vector2(block.at.x, block.at.z), PULL):
			continue
		if away < 1.35 and m.bag.size() < ROOM:
			m.blocks.take(block, "sucked")
			m.bag.append(block)
			m.swallowed.emit(here, m.bag.size())
			continue
		if away < least:
			least = away
			out = block.at
		m.blocks._wake(block)
		block.calm = 0.0
		var want := off / away * (5.5 + (PULL - minf(away, PULL)) * 1.3)
		block.move = block.move.lerp(want, 1.0 - exp(-6.0 * delta)) + Vector3(0, SiteBlocks.PULL * 0.8 * delta, 0)
		block.spin += Vector3(randf_range(-1, 1), randf_range(-1, 1), randf_range(-1, 1)) * 14.0 * delta
	m._soak -= delta
	if m._soak <= 0.0:
		m._soak = 0.3
		var some: Variant = prey(m)
		if some is SiteBlocks.Block and (some as SiteBlocks.Block).state == SiteBlocks.STAND:
			var block: SiteBlocks.Block = some
			out = block.at
			if m.blocks.hit(block, 1, (here - block.at).normalized() * 6.0):
				m.punched.emit(block.at, false)
	if m.toys:
		for toy: SiteToys.Toy in m.toys.all.duplicate():
			if not m.toys.liftable(toy) or not _in_cone(m, toy.at, 5.0):
				continue
			var off := Vector2(here.x, here.z) - toy.at
			var far := float(SiteToys.KINDS[toy.kind].far)
			if SiteToys.is_decor(toy.kind):
				toy.at += off.normalized() * minf(off.length(), delta * 4.5)
				if off.length() < 1.2 and m.bag.size() < ROOM:
					m.bag.append(toy.kind)
					m.toys.remove(toy)
					m.swallowed.emit(here, m.bag.size())
			elif toy.kind in SiteToys.PUSH and off.length() > far + 0.7:  # too big: it only comes along
				toy.move = toy.move.lerp(off.normalized() * 5.0, 1.0 - exp(-4.0 * delta))
	if m.water and m.water.depth(Vector2(here.x, here.z)) > 0.05:
		m.water.drain(Vector2(here.x, here.z), 1.8 * delta)
	return out


## One thing out of the tank: a cannon that shoots with what it has swallowed.
static func _spit(m: SiteMachine) -> void:
	var some: Variant = m.bag.pop_front()
	var here := horn(m)
	var ahead := SiteMachine.way(m.yaw + m.cab + randf_range(-0.07, 0.07))
	if some is SiteBlocks.Block:
		var block: SiteBlocks.Block = some
		block.at = here + Vector3(ahead.x, 0.5, ahead.y) * 0.8
		m.blocks.throw(block, Vector3(ahead.x * 18.0, randf_range(3.0, 5.5), ahead.y * 18.0))
	elif some is String and m.toys:
		var toy := m.toys.add(some, Vector2(here.x, here.z), m.yaw)
		m.toys.toss(toy, ahead * 12.0)
	m.speed -= 0.5
	m.spit.emit(here + Vector3(ahead.x, 0, ahead.y) * 0.6, Vector3(ahead.x, 0.2, ahead.y))


## Another machine: what is in the tank falls out behind.
static func empty(m: SiteMachine) -> void:
	for some: Variant in m.bag:
		if some is SiteBlocks.Block:
			var block: SiteBlocks.Block = some
			var out := Vector2.from_angle(randf() * TAU)
			block.at = Vector3(m.at.x + out.x * 2.6, m.high + 1.5, m.at.y + out.y * 2.6)
			m.blocks.throw(block, Vector3(out.x * 3.0, 4.0, out.y * 3.0))
			block.thrown = false
	m.bag.clear()


# --- the snowball ---

## Where the ball is that the machine pushes (its middle on the ground).
static func before(m: SiteMachine) -> Vector2:
	return m.front(1.95 + m.snow)


static func snowball(m: SiteMachine, delta: float) -> void:
	m.time += delta
	if m.act == "kick":
		m.working = true
		if m.time > 0.45:
			m._start("")
		return
	m.snow = maxf(m.snow, minf(SMALL, m.snow + delta * 1.4))
	m.snow = minf(BIG, m.snow + absf(m.speed) * delta * GROWS)
	var here := before(m)
	m.roll = (Basis(Vector3(SiteMachine.way(m.yaw).y, 0, -SiteMachine.way(m.yaw).x), m.speed * delta / m.snow) * m.roll).orthonormalized()
	var high := m.ground.height(here)
	m.blocks.shove(Vector3(here.x, high + m.snow, here.y), m.snow, Vector3(SiteMachine.way(m.yaw).x, 0, SiteMachine.way(m.yaw).y) * maxf(m.speed, 0.0))
	if m.toys and m.speed > 1.0:
		m.toys.struck(Vector3(here.x, high + m.snow, here.y), m.snow, SiteMachine.way(m.yaw) * m.speed * 1.2, false)
	for one: Ball in m.balls.duplicate():
		if one.move.length() < 2.0 and one.at.distance_to(here) < one.r + m.snow:
			if m.snow < 0.95:  # an old one: back into the arms
				m.snow = maxf(one.r, m.snow)
				m.balls.erase(one)
			else:
				_pile(m, one, m.snow)
				m.snow = 0.2
			break
	if not m._once and not (m.held and m.snow > 1.0) or m.snow < SMALL * 0.9:
		return
	m.wish = Vector3.INF
	var ball := Ball.new()
	ball.at = here
	ball.high = high
	ball.r = m.snow
	ball.spin = m.roll
	ball.move = SiteMachine.way(m.yaw) * (14.0 + maxf(0.0, m.speed) * 0.5)
	m.balls.append(ball)
	m.snow = 0.2
	m._start("kick")
	m.punched.emit(ball.place(), true)
	if m.balls.size() > MOST:
		_burst(m, m.balls[0])


## Two balls meet: a snowman.
static func _pile(m: SiteMachine, one: Ball, r: float) -> void:
	m.balls.erase(one)
	if m.toys:
		var man := m.toys.add("snowman", one.at, m.yaw + PI)
		man.grown = clampf((one.r + r - 1.6) / 2.0, 0.0, 1.0)
	m.piled.emit(one.place())


static func _burst(m: SiteMachine, ball: Ball) -> void:
	m.balls.erase(ball)
	m.snowed.emit(ball.place(), ball.r)


static func roll_balls(m: SiteMachine, delta: float) -> void:
	for ball: Ball in m.balls.duplicate():
		if not ball in m.balls:
			continue
		ball.age += delta
		if m.kind != "snowball" and m.high < ball.high + 1.5:  # any machine pushes it
			var off := ball.at - m.at
			if off.length() < 1.7 + ball.r and absf(m.speed) > 0.5:
				ball.move = off.normalized() * absf(m.speed) * 1.15
		var here := ball.at
		var down := Vector2(m.ground.height(here - Vector2(0.8, 0)) - m.ground.height(here + Vector2(0.8, 0)), m.ground.height(here - Vector2(0, 0.8)) - m.ground.height(here + Vector2(0, 0.8)))
		if down.length() > 0.12:
			ball.move += down * 7.0 * delta
		ball.high = lerpf(ball.high, m.ground.height(here), 1.0 - exp(-14.0 * delta))
		if m.water and m.water.depth(here) > 0.5:  # it melts
			m.water.pour(here, ball.r * ball.r * ball.r * 1.5)
			_burst(m, ball)
			continue
		var speed := ball.move.length()
		if speed < 0.1:
			ball.move = Vector2.ZERO
			continue
		var by := ball.move * delta
		ball.at += by
		ball.move *= exp(-(0.35 if speed > 3.0 else 1.1) * delta)
		ball.r = minf(BIG, ball.r + by.length() * GROWS * 0.4)
		ball.spin = (Basis(Vector3(by.y, 0, -by.x).normalized(), by.length() / ball.r) * ball.spin).orthonormalized()
		for k in 2:
			var most := SiteGround.HALF[k] - ball.r - 0.3
			if absf(ball.at[k]) > most:
				ball.at[k] = clampf(ball.at[k], -most, most)
				ball.move[k] *= -0.5
		var push := ball.move
		if m.toys and speed > 2.0:
			m.toys.struck(ball.place(), ball.r, push, false)
		for block in m.blocks.inside(ball.place(), ball.r - 0.1, false):
			if block.move.dot(Vector3(push.x, 0, push.y)) < push.length_squared() * 0.5:
				m.blocks.hit(block, 1, Vector3(push.x, 2.0, push.y) * 0.7)
		var met := m.blocks.inside(ball.place(), ball.r - 0.1, true, false)
		if not met.is_empty():
			if speed > 3.0:
				for block in met:
					m.blocks.hit(block, 1 + int(ball.r * 1.7), Vector3(push.x * 0.75, 2.5, push.y * 0.75))
				m.smashed.emit(met[0].at, clampf(ball.r * 0.55, 0.3, 1.0))
				ball.r *= 0.86
				ball.move *= 0.72
				if ball.r < 0.8 or ball.move.length() < 4.5:
					_burst(m, ball)
				continue
			ball.move *= -0.4
		for other: Ball in m.balls.duplicate():
			if other != ball and ball in m.balls and other.at.distance_to(ball.at) < (other.r + ball.r) * 0.9 and other.move.length() < 2.0 and other.age > 0.5:
				_pile(m, other, ball.r)
				m.balls.erase(ball)


# --- the monster truck ---

static func monster(m: SiteMachine, delta: float) -> void:
	m.time += delta
	if m.flip > 0.0:
		m.flip = minf(1.0, m.flip + delta / TURN)
	m.pause -= delta
	if m.air:
		if m._once and m.flip == 0.0 and m.up < JUMP - 1.0:
			m.flip = 0.001
			m.up = maxf(m.up, FLIP)
			m.flipped.emit()
		return
	m.flip = 0.0
	if (m._once or m.held) and m.pause <= 0.0:
		m.wish = Vector3.INF
		m.pause = 0.3
		m.start_flight(JUMP, m.steep > 0.12 and m.speed > 2.5)
		m.jumped.emit()


## Down again: what is below becomes flat, a house gets a blow.
static func stomp(m: SiteMachine, how: float) -> void:
	var here := Vector3(m.at.x, m.high + 0.7, m.at.y)
	for block in m.blocks.inside(here, 2.0, false):
		squash(m, block)
	if how > 0.4:
		if m.blocks.inside(here, 2.0, true, false).size() > 0:
			m.blocks.blast(here, 2.3, 3, 8.0)
			m.smashed.emit(here, 0.9)
		if m.toys:
			m.toys.touch(here, 1.6, 0.6)


static func squash(m: SiteMachine, block: SiteBlocks.Block) -> void:
	if block.rolled or block.at.y > m.high + 1.9:
		return
	block.rolled = true
	block.age = 0.0
	block.state = SiteBlocks.FALL
	block.move = Vector3.ZERO
	m.squashed.emit(block)
