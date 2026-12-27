class_name FlockBrain
extends RefCounted
## The computer leads the crowd (tests, pictures, setting the numbers). skill 0..1: how often it looks where it goes.

var skill := 1.0
var _rng := RandomNumberGenerator.new()
var _think := 0.0


func _init(how := 1.0, seed_ := 1) -> void:
	skill = how
	_rng.seed = seed_


func lead(run: FlockRun, delta: float) -> void:
	_think -= delta
	if _think > 0.0:
		return
	_think = 0.18
	if _rng.randf() > skill:
		if _rng.randf() < 0.15:
			run.goal = _rng.randf_range(-3.5, 3.5)
		return
	var best := run.goal
	var worth := -INF
	for k in range(-5, 6):
		var x := run.room() * k / 5.0
		var sum := _worth(run, x) - 0.05 * absf(x - run.x)
		if sum > worth:
			worth = sum
			best = x
	run.goal = best


func _worth(run: FlockRun, x: float) -> float:
	var sum := 0.0
	var r := run.radius()
	for item in run.road.items:
		if item.done or item.here() < run.s - r:
			continue
		var far := item.here() - run.s
		if far > 30.0:
			break
		var close := 1.0 / (1.0 + far * 0.12)
		if item.kind == "gates":
			if not item.gates.is_empty():
				var gate := item.gates[0 if x < 0.0 else 1]
				sum += close * (float(gate.n) if gate.kind in ["plus", "more"] else float(run.count()) if gate.kind == "twice" else -float(gate.n) * 1.5 if gate.kind == "minus" else 3.0)
		elif item.is_obstacle():
			if far < 22.0:
				for shape in item.shapes(run.time + far / run.speed()):
					var gap := absf(shape.x - x) - shape.z - r * 0.85
					if gap < 0.3:
						sum -= close * minf(8.0, (0.3 - gap) * 4.0 + 1.0)
		else:
			var gap := maxf(0.0, absf(item.x - x) - r)
			sum += close * (0.5 if item.kind == "coin" else 3.0) / (1.0 + gap)
	return sum
