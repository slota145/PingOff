class_name FlockItem
extends RefCounted
## One thing on the road of the penguin crowd. s = metres from the start, x = metres from the middle of the road (right is more).

## gates, loner, nest, coin, magnet, shield, or an obstacle (FlockRoad.OBSTACLES).
var kind := ""
var s := 0.0
var x := 0.0
## -1 or 1: which side it stands on, which way it turns.
var side := 1
## Obstacles: when its movement begins, how quick it is.
var phase := 0.0
var pace := 1.0
## gates: [{kind: plus, more (also a plus, blue), minus, twice, gold, rainbow, n, who}, the same for the right one]; empty until the crowd comes near.
var gates: Array[Dictionary] = []
var who := ""
var done := false
## Penguins this obstacle may still knock down; -1 = has not touched anybody yet.
var left := -1
## The snowball rolls: how far it has come towards the crowd.
var rolled := 0.0
var awake := false


func _init(what: String, at_s: float, at_x := 0.0) -> void:
	kind = what
	s = at_s
	x = at_x


func is_obstacle() -> bool:
	return kind in FlockRoad.OBSTACLES


## Where it is now (the snowball comes closer).
func here() -> float:
	return s - rolled


## What is dangerous at this moment: circles [x, s, radius] in metres of the road.
func shapes(time: float) -> Array[Vector3]:
	var t := time * pace + phase
	var out: Array[Vector3] = []
	match kind:
		"snowball":
			out.append(Vector3(ball_x(), here(), 1.25))
		"broom":
			out.append(Vector3(x, s, 0.42))
			var arm := Vector2.from_angle(broom_angle(time)) * 2.35
			out.append(Vector3(x + arm.x, s - arm.y, 0.62))
		"glove":
			out.append(Vector3(x, s, 0.95))
			var far := reach(time)
			for k in 4:
				out.append(Vector3(x - side * (0.9 + far * (k + 1) / 4.0), s, 0.42 if k == 3 else 0.25))
		"hole":
			out.append(Vector3(x, s, 1.30))
		"pendulum":
			var a := swing(time)
			if absf(a) < 0.72:
				out.append(Vector3(x + 2.95 * sin(a), s, 0.85))
		"block":
			out.append(Vector3(block_x(time), s, 1.10))
		"walrus":
			for k: float in [-1.6, -0.5, 0.6, 1.5]:
				out.append(Vector3(x + k * side, s, 0.80))
		"fan":
			out.append(Vector3(x, s, 0.90))
		"springman":
			out.append(Vector3(x, s, 0.60))
			var way := sin(tilt(time))
			if absf(way) > 0.72:
				for k: float in [1.0, 1.9, 2.5]:
					out.append(Vector3(x + way * k, s, 0.55))
		"ring", "ring_blue":
			out.append(Vector3(ring_x(time), s, 1.42))
	return out


func ball_x() -> float:
	return clampf(x + sin(phase + rolled * 0.16) * 1.6, -4.1, 4.1)


## The broom's arm: 0 = to the right, turns on.
func broom_angle(time: float) -> float:
	return (time * 1.5 * pace + phase) * side


## How far the glove is out of its hole: it waits, shakes a little, strikes and goes back.
func reach(time: float) -> float:
	var t := fposmod(time * 0.42 * pace + phase, 1.0)
	if t < 0.50:
		return 0.55
	if t < 0.62:
		return 0.55 - 0.35 * sin((t - 0.50) / 0.12 * PI)
	if t < 0.68:
		return lerpf(0.55, 4.6, (t - 0.62) / 0.06)
	if t < 0.78:
		return 4.6
	return lerpf(4.6, 0.55, (t - 0.78) / 0.22)


func swing(time: float) -> float:
	return 1.12 * sin(time * 1.75 * pace + phase)


func block_x(time: float) -> float:
	return x + 1.35 * side * sin(time * 1.3 * pace + phase)


func ring_x(time: float) -> float:
	return x + 2.3 * side * sin(time * 0.95 * pace + phase)


## The snowman lies down to the left and to the right, and stands a moment between.
func tilt(time: float) -> float:
	var a := sin(time * 1.5 * pace + phase)
	return side * signf(a) * smoothstep(0.35, 0.85, absf(a)) * 1.32
