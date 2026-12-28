class_name KitBits
extends RefCounted
## Small things several battle kits draw with: ribbons of light, a beam, tails of sparks. No species has this name, so this is not a kit.


## A band through the points, wide metres to each side; it lies flat when up is UP. UV.x = along, UV.y = across; the colours run along it.
static func ribbon(points: PackedVector3Array, wide: PackedFloat32Array, colors: Array[Color], up := Vector3.UP) -> ArrayMesh:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	var last := points.size() - 1
	for i in last:
		for one: Array in [[i, 0.0], [i + 1, 0.0], [i + 1, 1.0], [i, 0.0], [i + 1, 1.0], [i, 1.0]]:
			var k: int = one[0]
			var way := (points[mini(k + 1, last)] - points[maxi(k - 1, 0)]).normalized()
			var side := way.cross(up).normalized() * wide[k]
			var t := float(k) / last * (colors.size() - 1)
			var from := mini(int(t), colors.size() - 2)
			tool.set_color(colors[from].lerp(colors[from + 1], t - from))
			tool.set_uv(Vector2(float(k) / last, one[1]))
			tool.set_normal(Vector3.UP)
			tool.add_vertex(points[k] + side * (float(one[1]) * 2.0 - 1.0))
	return tool.commit()


## Light from the origin to +Z, one metre long, radius one: bright inside, nothing at its rim. Four flat pieces crossed.
static func beam() -> ArrayMesh:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	for k in 4:
		var side := Vector3.RIGHT.rotated(Vector3.BACK, k * PI / 4.0)
		for half: float in [-1.0, 1.0]:
			for one: Array in [[0.0, 0.0], [0.0, 1.0], [1.0, 1.0], [0.0, 0.0], [1.0, 1.0], [1.0, 0.0]]:
				tool.set_color(Color(1, 1, 1, (1.0 - float(one[1])) * (0.75 - 0.25 * float(one[0]))))
				tool.set_normal(Vector3.UP)
				tool.add_vertex(side * half * float(one[1]) * (0.45 + 0.55 * float(one[0])) + Vector3(0, 0, one[0]))
	return tool.commit()


## A flat round rainbow, radius one.
static func rings(colors: Array[Color]) -> ArrayMesh:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	var count := colors.size()
	for k in count:
		for i in 30:
			for one: Array in [[i, 0], [i + 1, 0], [i + 1, 1], [i, 0], [i + 1, 1], [i, 1]]:
				var r := (float(k) + float(one[1])) / count
				var a := float(one[0]) * TAU / 30.0 + r * 1.2
				tool.set_color(colors[k])
				tool.set_normal(Vector3.UP)
				tool.add_vertex(Vector3(cos(a), 0, sin(a)) * r * (1.0 + 0.05 * sin(a * 5.0) * r))
	return tool.commit()


## Sparks that stay behind whatever carries them.
static func trail(field: Node3D, look: String, amount: int, size: float, time: float, fall := -0.6) -> CPUParticles3D:
	var drops := (field as BattleShows)._foam(BattleMeshes.of(look), amount, size, time)
	drops.emission_sphere_radius = 0.12
	drops.initial_velocity_min = 0.2
	drops.initial_velocity_max = 0.9
	drops.spread = 180.0
	drops.gravity = Vector3(0, fall, 0)
	return drops


## Lets the trails follow the flying things of this look; the others stop.
static func follow(kit: BattleKit, look: String, trails: Array[CPUParticles3D], back := 0.3) -> void:
	var used := 0
	if not kit.battle.over:
		for shot in kit.battle.shots:
			if used < trails.size() and shot.alive and shot.look == look:
				var way := shot.velocity.normalized() * back
				trails[used].position = Vector3(shot.at.x - way.x, shot.height, shot.at.y - way.y)
				trails[used].emitting = true
				used += 1
	for i in range(used, trails.size()):
		trails[i].emitting = false


## 0 -> 1 -> 0: jumps in, a little too big, and goes at the end.
static func pop(age: float, left: float, fast := 6.0) -> float:
	var t := clampf(age * fast, 0.0, 1.0)
	return maxf(0.001, (t + 0.35 * sin(t * PI)) * clampf(left * fast, 0.0, 1.0))


## A movement of any penguin, also one its own kit does not know.
static func play(who: Penguin, what: String, move: PenguinMove) -> void:
	who.calm()
	who.doing = what
	who._move = move
	who.busy = true


## For fly(): a snowball that drops out of something hanging high metres over the place it falls to; long = shot.life.
static func drop(battle: BattleRound, shot: BattleShot, high: float) -> void:
	var t := minf(1.0, shot.age / shot.life)
	shot.at = shot.from.lerp(shot.to, t)
	shot.height = high * (1.0 - t * t) + 0.2
	if t >= 1.0:
		battle._burst(shot)
