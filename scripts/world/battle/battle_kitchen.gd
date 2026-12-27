class_name BattleKitchen
extends BattleKit
## What the kits of the chef, lava, sleepy, beanie, ice, dragon, firefighter, bottle and gold share: throwing from somewhere else than the
## penguin, things that grow out of the snow, clouds of small things and a few movements.


# --- the rules ---

## May something of this penguin go on? Not as a snowman and not after the end of the round.
func going() -> bool:
	return me.playing() and not battle.over


## A snowball in a bow from any place. star = belongs to the star, even if the penguin is doing something else already.
func lob(from: Vector2, to: Vector2, what: Dictionary, star := false) -> BattleShot:
	var time := clampf(from.distance_to(to) / float(what.fly), 0.42, 0.9)
	var shot := battle._shoot(me, what, from, (to - from) / time, time)
	shot.way = BattleShot.LOB
	shot.to = to
	if star and not shot.from_star:
		shot.from_star = true
		shot.damage *= me.star_more
		shot.splash *= me.star_more
	return shot


## The place the star is aimed at, on the snow and not in a wall.
func aimed() -> Vector2:
	return battle.arena.keep(me.at + me.show_way * me.show_far, 0.6)


## The nearest enemy from there, or null.
func near(at: Vector2, reach: float) -> BattleFighter:
	var best: BattleFighter = null
	var least := reach
	for who in enemies():
		if who.at.distance_to(at) < least:
			least = who.at.distance_to(at)
			best = who
	return best


# --- the pictures ---

static func spot3(at: Vector2, high := 0.0) -> Vector3:
	return Vector3(at.x, high, at.y)


## Grows with a little too much, t = 0..1.
static func pop(t: float) -> float:
	if t <= 0.0:
		return 0.001
	return maxf(0.001, PenguinMove.eased(minf(1.0, t), PenguinMove.BACK))


## Seconds since it began and seconds it lasts -> its size: pops up, sinks at the end.
static func grown(age: float, long: float, up := 0.3, down := 0.3) -> float:
	return pop(age / up) * clampf((long - age) / down, 0.001, 1.0)


## A cloud of small things (feathers, flakes, drops), quiet until emitting.
func spray(what: Mesh, amount: int, time: float, size: float, speed: float, spread: float, fall := -9.0, wide := 0.1) -> CPUParticles3D:
	var drops := CPUParticles3D.new()
	drops.mesh = what
	drops.amount = amount
	drops.lifetime = time
	drops.emitting = false
	drops.emission_shape = CPUParticles3D.EMISSION_SHAPE_SPHERE
	drops.emission_sphere_radius = wide
	drops.direction = Vector3.UP
	drops.spread = spread
	drops.initial_velocity_min = speed * 0.5
	drops.initial_velocity_max = speed
	drops.gravity = Vector3(0, fall, 0)
	drops.angle_min = -180.0
	drops.angle_max = 180.0
	drops.scale_amount_min = size * 0.55
	drops.scale_amount_max = size
	var curve := Curve.new()
	curve.add_point(Vector2(0, 0.3))
	curve.add_point(Vector2(0.15, 1.0))
	curve.add_point(Vector2(0.7, 0.9))
	curve.add_point(Vector2(1, 0.0))
	drops.scale_amount_curve = curve
	drops.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	field.add_child(drops)
	return drops


## Small round things of one colour for spray().
static func bead(color: Color, size := 0.08, shape := Vector3.ONE) -> ArrayMesh:
	return BattleMeshes.put_together([[BattleMeshes._ball(size), Vector3.ZERO, shape, color]] as Array[Array], true)


static func snowflake() -> ArrayMesh:
	var parts: Array[Array] = []
	for i in 6:
		var out := Vector3(sin(i * TAU / 6.0), cos(i * TAU / 6.0), 0)
		for k in 3:
			parts.append([BattleMeshes._ball(0.030 if k < 2 else 0.042), out * (0.05 + 0.055 * k), Vector3.ONE, Color("#ffffff") if k < 2 else Color("#7fd4ff")])
	return BattleMeshes.put_together(parts, true)


## Movements several of these penguins use.
static func gesture(what: String) -> PenguinMove:
	var m := PenguinMove.new()
	match what:
		"raise":  # arms up, a hop of joy: look what I have made!
			m.to(0.12, {"squash": -0.16, "lift": 0.2, "fwd": 0.8}, PenguinMove.OUT)
			m.to(0.16, {"y": 0.28, "squash": 0.12, "lift": 2.0, "fwd": 0.0, "nod": -0.2, "joy": 1.0, "jaw": 0.9}, PenguinMove.OUT)
			m.to(0.14, {"y": 0.0, "squash": -0.10}, PenguinMove.IN)
			m.to(0.12, {"squash": 0.04})
			m.wait(0.25)
			m.rest(0.25)
		"stomp":  # both feet on the snow
			m.to(0.07, {"y": 0.24, "squash": 0.10, "lift": 1.5, "nod": -0.15}, PenguinMove.OUT)
			m.to(0.06, {"y": 0.0, "squash": -0.20, "lift": 0.5, "fwd": 0.9, "nod": 0.2, "jaw": 0.7}, PenguinMove.IN)
			m.rest(0.24, PenguinMove.BACK)
		"blow":  # a deep breath, then out with it
			m.to(0.06, {"bend": -0.24, "nod": -0.2, "squash": 0.08, "fwd": -0.6, "lift": 0.6}, PenguinMove.OUT)
			m.to(0.06, {"bend": 0.26, "nod": 0.05, "jaw": 1.0, "reach": 0.05, "fwd": -0.9}, PenguinMove.OUT)
			m.wait(0.16)
			m.rest(0.22)
		"hold":  # both wings hold something in front
			m.to(0.05, {"fwd": 1.45, "lift": 0.45, "bend": -0.10, "squash": -0.05}, PenguinMove.OUT)
			for i in 5:
				m.to(0.045, {"bend": -0.16, "y": 0.02})
				m.to(0.045, {"bend": -0.08, "y": 0.0})
			m.rest(0.22)
		_:
			return null
	return m
