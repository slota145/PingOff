class_name BattleFlying
extends Node3D
## Pictures of everything that flies or lies on the snow: snowballs, their shadows and tails, fish, puddles. Each kind is drawn at once
## (MultiMesh), so forty snowballs cost no more than one.

## By BattleFighter.side(): the player's team, the orange one, all others on the big maps.
const TEAM: Array[Color] = [Color("#2f8fff"), Color("#ff8420"), Color("#f03c3c")]

## The funny snowball the player has chosen: it flies instead of whatever the penguin throws (only in the eyes, the rules know nothing of it).
var my_look := ""
var _round: BattleRound
var _balls: Dictionary[String, MultiMesh] = {}
var _tint: Dictionary[String, Array] = {}
var _count: Dictionary[String, int] = {}
var _shadows: MultiMesh
var _tails: MultiMesh
var _fish: MultiMesh
var _halos: MultiMesh
var _disc: ArrayMesh
var _dust: ArrayMesh
var _pools: Array[MeshInstance3D] = []
var _pool_looks: Dictionary[String, StandardMaterial3D] = {}
var _time := 0.0


func show_round(battle: BattleRound) -> void:
	_round = battle
	var disc := BattleMeshes.disc(0.0, 0.45, 18)
	_shadows = _many(disc, 2 * BattleRound.SHOTS, BattleMeshes.film(Color(0.16, 0.28, 0.50, 0.34)))
	_tails = _many(_tail_mesh(), BattleRound.SHOTS, BattleMeshes.film(Color.WHITE))
	_fish = _many(BattleMeshes._merge(BattleModel.make("fish")), BattleRound.FISHES)
	_halos = _many(BattleMeshes.disc(0.62, 0.16, 24), BattleRound.FISHES, BattleMeshes.film(Color(1.0, 0.80, 0.16, 0.9)))
	for look: String in ["dust", "grove"]:
		_pool_looks[look] = BattleMeshes.film({"dust": Color(1, 1, 1, 1), "grove": Color(0.48, 0.84, 1.0, 0.45)}[look])
	for look: String in ["potion", "slush", "flowers", "soup", "honey"]:
		_pool_looks[look] = BattleMeshes.film({"potion": Color(0.62, 0.36, 0.95, 0.5), "slush": Color(0.35, 0.62, 0.98, 0.42), "flowers": Color(1.0, 0.55, 0.75, 0.42), "soup": Color(1.0, 0.36, 0.14, 0.6), "honey": Color(1.0, 0.76, 0.05, 0.85)}[look])
	_disc = BattleMeshes.disc(0.0, 0.1, 26)
	_dust = BattleMeshes.dust()
	for i in BattleRound.ZONES:
		var one := MeshInstance3D.new()
		one.mesh = _disc
		one.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		one.hide()
		add_child(one)
		_pools.append(one)
	if BattleMeshes.LOOKS.has(my_look):
		_ready_look(my_look)
	else:
		my_look = ""
	# everything these six can throw is made now, not in the middle of the round
	for who in battle.fighters:
		BattleMeshes.learn(who.species)
		var pools: Dictionary = BattleStyles.own(who.species, "POOLS", {}).merged(who.gadget.own("POOLS", {}))
		for look: String in pools:
			_pool_looks[look] = BattleMeshes.film(pools[look])
		var looks: Dictionary = BattleStyles.own(who.species, "LOOKS", {})
		for look: String in looks:
			_ready_look(look)
		for block: Dictionary in who.numbers.throw + BattleStyles.star_of(who.species).blocks:
			if block.has("shot"):
				_ready_look(block.shot.look)
				if block.shot.has("pieces"):
					_ready_look(block.shot.pieces)


## Waves, breath and what circles round a penguin stay what they are, and so does everything of the superpower.
func _look_of(shot: BattleShot) -> String:
	if my_look == "" or shot.owner.index != 0 or shot.from_star or shot.soft or shot.once or shot.way == BattleShot.ORBIT:
		return shot.look
	return my_look


func _ready_look(look: String) -> void:
	if _balls.has(look):
		return
	_balls[look] = _many(BattleMeshes.of(look), BattleRound.SHOTS)
	_tint[look] = (BattleMeshes.info(look)[3] as Array).map(func(text: String) -> Color: return Color(text))
	_count[look] = 0


func _many(mesh: Mesh, most: int, look: Material = null) -> MultiMesh:
	var many := MultiMesh.new()
	many.transform_format = MultiMesh.TRANSFORM_3D
	many.use_colors = true
	many.mesh = mesh
	many.instance_count = most
	many.visible_instance_count = 0
	var node := MultiMeshInstance3D.new()
	node.multimesh = many
	node.material_override = look
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.custom_aabb = AABB(Vector3(-26, -1, -20), Vector3(52, 12, 40))
	add_child(node)
	return many


## From the ball (z = 0) back to a point (z = -1), fading.
static func _tail_mesh() -> ArrayMesh:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	for way: Vector3 in [Vector3.RIGHT, Vector3.UP]:
		for one: Array in [[way, 0.0, 0.75], [-way, 0.0, 0.75], [Vector3.ZERO, -1.0, 0.0]]:
			tool.set_color(Color(1, 1, 1, one[2]))
			tool.set_normal(Vector3.UP)
			tool.add_vertex((one[0] as Vector3) + Vector3(0, 0, one[1]))
	return tool.commit()


func _process(delta: float) -> void:
	_time += delta
	if _round == null or _round.shots.is_empty():
		return
	for look in _count:
		_count[look] = 0
	var shadows := 0
	var tails := 0
	for shot in _round.shots:
		if not shot.alive:
			continue
		var look := _look_of(shot)
		if not _balls.has(look):
			_ready_look(look)
		var many := _balls[look]
		var number := _count[look]
		_count[look] = number + 1
		var info: Array = BattleMeshes.info(look)
		var at := Vector3(shot.at.x, shot.height if info[2] != "gallop" else 0.16 * absf(sin(shot.age * 8.5 + shot.born)), shot.at.y)
		var way := Vector3(shot.velocity.x, 0, shot.velocity.y)
		var size := shot.radius / float(info[1]) * (1.12 if shot.radius < 0.5 else 1.0) * minf(1.0, 0.35 + shot.age * 9.0) * (1.3 if look == my_look and look != shot.look else 1.0)
		many.set_instance_transform(number, Transform3D(_turned(info[2], shot, way).scaled(Vector3.ONE * size), at))
		var tints := _tint[look]
		var tint: Color = tints[shot.born % tints.size()]
		if shot.soft:  # a breath fades
			tint.a = lerpf(0.95, 0.2, minf(1.0, shot.age / shot.life))
		many.set_instance_color(number, tint)
		var wide := shot.radius * (1.25 - 0.10 * minf(shot.height, 5.0))
		_shadows.set_instance_transform(shadows, Transform3D(Basis.from_scale(Vector3(wide, 1, wide)), Vector3(at.x + 0.05, 0.045, at.z + 0.05)))
		_shadows.set_instance_color(shadows, Color.WHITE)
		shadows += 0 if shot.spec.has("light") else 1  # sound and light have no shadow
		if shot.fall:  # where it will land
			_shadows.set_instance_transform(shadows, Transform3D(Basis.from_scale(Vector3(shot.splash, 1, shot.splash) * minf(1.0, shot.age * 4.0) * 0.8), Vector3(shot.to.x, 0.04, shot.to.y)))
			_shadows.set_instance_color(shadows, Color(1, 1, 1, 0.55))
			shadows += 1
		elif not shot.soft and way.length_squared() > 1.0:
			var fly := way
			if shot.way == BattleShot.LOB:
				fly.y = (2.6 * PI * cos(minf(1.0, shot.age / shot.life) * PI)) / shot.life
			var basis_ := Basis.looking_at(-fly.normalized(), Vector3.UP if absf(fly.normalized().y) < 0.98 else Vector3.RIGHT)
			var long := minf(fly.length() * 0.13, 0.25 + shot.age * fly.length())
			_tails.set_instance_transform(tails, Transform3D(basis_ * Basis.from_scale(Vector3(shot.radius * 0.9, shot.radius * 0.9, long)), at))
			_tails.set_instance_color(tails, tail_color(shot.owner) if look != "comet" else tint.lightened(0.2))
			tails += 1
	for look in _count:
		_balls[look].visible_instance_count = _count[look]
	_shadows.visible_instance_count = shadows
	_tails.visible_instance_count = tails
	_show_fish()
	for i in _pools.size():
		var zone := _round.zones[i]
		_pools[i].visible = zone.alive
		if zone.alive:
			if _pools[i].material_override != _pool_looks[zone.look]:
				_pools[i].material_override = _pool_looks[zone.look]
				_pools[i].mesh = _dust if zone.look == "dust" else _disc
			var wide := zone.radius * minf(1.0, (zone.long - zone.left) * 5.0) * minf(1.0, zone.left * 3.0) * (1.0 + 0.02 * sin(_time * 6.0 + i))
			_pools[i].transform = Transform3D(Basis.from_scale(Vector3(maxf(wide, 0.01), 1, maxf(wide, 0.01))), Vector3(zone.at.x, 0.05 + i * 0.002, zone.at.y))


## The team's colour, or the penguin's own one when that has been bought.
static func tail_color(who: BattleFighter) -> Color:
	if who.level >= 5:
		return (Penguin.SHAPES[who.species]["back"] as Color).lightened(0.25)
	return TEAM[who.side()]


func _turned(how: String, shot: BattleShot, way: Vector3) -> Basis:
	match how:
		"roll":
			var axis := Vector3.UP.cross(way)
			return Basis(axis.normalized() if axis.length_squared() > 0.001 else Vector3.RIGHT, shot.age * way.length() / maxf(shot.radius, 0.22))
		"fly":
			return Basis.looking_at(-way.normalized() if way.length_squared() > 0.01 else Vector3.FORWARD) * Basis(Vector3.UP, 0.35 * sin(shot.age * 22.0) if shot.wave > 0.0 else 0.0)
		"spin":
			return Basis(Vector3.RIGHT, 0.25) * Basis(Vector3.UP, shot.age * 15.0 + shot.born)
		"tumble":
			return Basis(Vector3(0.7, 0.3, 0.65).normalized(), shot.age * 9.0 + shot.born)
		"arrow":  # nose first, from the sky nose down
			return Basis(Vector3.UP, shot.born * 1.3) * Basis(Vector3.RIGHT, PI / 2.0) if shot.fall else Basis.looking_at(-way.normalized() if way.length_squared() > 0.01 else Vector3.FORWARD) * Basis(Vector3.BACK, shot.age * 9.0)
		"wheel":  # to the camera, turning like a wheel
			return Basis(Vector3.RIGHT, -0.75) * Basis(Vector3.BACK, shot.age * 8.0 + shot.born)
		"axle":  # rolls round its own x, across the way
			return Basis(Vector3.UP, atan2(way.x, way.z)) * Basis(Vector3.RIGHT, shot.age * 26.0)
		"front":  # only turned to where it goes: a wave
			return Basis(Vector3.UP, atan2(way.x, way.z))
		"gallop":
			return Basis(Vector3.UP, atan2(way.x, way.z)) * Basis(Vector3.RIGHT, 0.20 * sin(shot.age * 17.0 + shot.born * 2.0))
		"square":
			return Basis(Vector3.UP, 0.0)
		"glide":  # turned to the camera, leans into the arc, beats its wings
			return Basis(Vector3.RIGHT, -0.55) * Basis(Vector3.BACK, clampf(way.x * -0.04, -0.4, 0.4)) * Basis.from_scale(Vector3(1.0 + 0.16 * sin(shot.age * 24.0), 1, 1))
		"hop":
			return Basis(Vector3.UP, 0.5 * clampf(way.x * 0.12, -1.0, 1.0)) * Basis(Vector3.RIGHT, -0.35) * Basis(Vector3.BACK, -signf(way.x) * (0.25 + 0.35 * sin(shot.age * 14.0)))
		"stand":
			return Basis(Vector3.UP, atan2(way.x, way.z)) * Basis(Vector3.BACK, 0.25 * sin(shot.age * 18.0))
		"flap":
			return flap(shot.age + shot.born * 0.13, way)
	return Basis(Vector3.UP, 0.4 * sin(shot.age * 7.0 + shot.born)) * Basis(Vector3.RIGHT, -0.5)


## A bat: turned to the eyes of the player and a little to where it flies; the wings beat.
static func flap(age: float, way: Vector3) -> Basis:
	var beat := sin(age * 24.0)
	return Basis(Vector3.UP, clampf(way.x * 0.08, -0.6, 0.6)) * Basis(Vector3.RIGHT, -0.6) * Basis(Vector3.BACK, -clampf(way.x * 0.05, -0.4, 0.4)) * Basis.from_scale(Vector3(0.86 + 0.24 * beat, 1.0 - 0.10 * beat, 1.0))


func _show_fish() -> void:
	var fish := 0
	var halos := 0
	for one in _round.fishes:
		if not one.alive:
			continue
		var t := minf(1.0, one.age / one.fly)
		var at := one.from.lerp(one.at, t)
		var turn := one.number * 2.4
		if t < 1.0:
			var high := sin(t * PI) * one.high
			_fish.set_instance_transform(fish, Transform3D(Basis(Vector3.UP, turn) * Basis(Vector3.RIGHT, t * TAU * 1.25) * Basis.from_scale(Vector3.ONE * (0.5 + 0.7 * t)), Vector3(at.x, 0.1 + high, at.y)))
		else:
			var flop := maxf(0.0, sin(_time * 3.1 + turn) - 0.55) * 0.5
			_fish.set_instance_transform(fish, Transform3D(Basis(Vector3.UP, turn + 0.35 * sin(_time * 9.0 + turn) * flop * 4.0) * Basis(Vector3.RIGHT, 0.5) * Basis.from_scale(Vector3.ONE * 1.25), Vector3(at.x, 0.10 + flop, at.y)))
			var wide := 0.68 + 0.07 * sin(_time * 4.0 + turn)
			_halos.set_instance_transform(halos, Transform3D(Basis.from_scale(Vector3(wide, 1, wide)), Vector3(at.x, 0.05, at.y)))
			_halos.set_instance_color(halos, Color.WHITE)
			halos += 1
		_fish.set_instance_color(fish, Color.WHITE)
		fish += 1
	_fish.visible_instance_count = fish
	_halos.visible_instance_count = halos
