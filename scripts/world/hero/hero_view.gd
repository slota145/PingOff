class_name HeroView
extends Node3D
## Draws what happens in the city of the heroes: cars, walkers, coins, golden fish, snowmen, rings, the road of ice and all the puffs and rings of light.

const COINS := 110
const FAR_COIN := 120.0
const WALKERS := 72
const ICE_ROOM := 14
## Seconds until the ice has melted.
const MELT := 11.0
const GOLD := Color("#ffc928")

var game: HeroGame
var actor: HeroActor
var eye := Vector3.ZERO
## Where a great film is made: no cars and no coins round it (INF = nowhere).
var stage := Vector3.INF
## Rings are shown only to who plays.
var rings := false
var _cars: Array[Node3D] = []
var _frost: StandardMaterial3D
var _men: MultiMesh
var _coins: MultiMesh
var _far_coins: MultiMesh
var _near := PackedInt32Array()
var _fish: MultiMesh
var _beams: MultiMesh
var _rings: Array[MeshInstance3D] = []
var _gold: StandardMaterial3D
var _next: StandardMaterial3D
var _later: StandardMaterial3D
var _mark: MeshInstance3D
var _people: Array[MultiMesh] = []
var _walkers: Array[Dictionary] = []
var _time := 0.0
var _beat := 0
var _ice: Array[Dictionary] = []
var _ice_look: StandardMaterial3D
var _last_ice := Vector3.INF
var _spray := 0.0
var folk: HeroFolk
var foes: HeroVillainView
var _gems: MultiMesh
var _gem_beams: MultiMesh
var _rockets: MultiMesh
var _balls: MultiMesh
var _smoke := 0.0
var _boulders: MultiMesh
var _crackers: MultiMesh
var _boomerangs: MultiMesh
var _hauls: MultiMesh
var _zap_look: StandardMaterial3D
var _swirl_look: StandardMaterial3D
## The portals over the great fish: the fish -> its portal.
var _doors: Dictionary[HeroGame.Haul, MeshInstance3D] = {}
var surf: HeroWave
## The proud city; the pictures behind the hero.
var glory: HeroGlory
var trail: SeaFoam
var mighty: HeroMightView
var _giants: MultiMesh


func build(from: HeroGame, species: String) -> void:
	game = from
	_make_cars()
	_men = _many("snowman", HeroGame.SNOWMEN, true)
	_coins = _many_of(FlockKit.mesh("coin"), COINS, false)
	_far_coins = _many_of(_plain_coin(), COINS, false)
	_fish = _many("goldfish", HeroBook.FISH.size(), true)
	_make_beams()
	_make_gems()
	_make_rings()
	_make_mark()
	_make_people(species)
	_ice_look = StandardMaterial3D.new()
	_ice_look.vertex_color_use_as_albedo = true
	_ice_look.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED  # it shines by itself
	_ice_look.cull_mode = BaseMaterial3D.CULL_DISABLED
	actor = HeroActor.new()
	add_child(actor)
	actor.build(game.body, species)
	_settle_fish()
	folk = HeroFolk.new()
	add_child(folk)
	folk.build(game, actor, self)
	foes = HeroVillainView.new()
	add_child(foes)
	foes.build(self)
	surf = HeroWave.new()
	add_child(surf)
	glory = HeroGlory.new()
	add_child(glory)
	glory.build(self, game.city)
	trail = SeaFoam.new()
	add_child(trail)
	_boulders = _many_of(CityKit.mesh("bot_brute", "Snow"), 4, true)
	_crackers = _many("x_cracker", 18, false)
	_boomerangs = _many("x_boomerang", 8, false)
	_hauls = _many("foe_fish", 12, true)
	_giants = _many_of(HeroMightView.snowball(), 3, true)
	mighty = HeroMightView.new()
	add_child(mighty)
	mighty.build(self)


func _many(id: String, count: int, shade: bool) -> MultiMesh:
	return _many_of(CityKit.mesh(id), count, shade)


func _many_of(mesh: Mesh, count: int, shade: bool) -> MultiMesh:
	var many := MultiMesh.new()
	many.transform_format = MultiMesh.TRANSFORM_3D
	many.mesh = mesh
	many.instance_count = count
	many.visible_instance_count = 0
	var node := MultiMeshInstance3D.new()
	node.multimesh = many
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if shade else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.custom_aabb = AABB(Vector3(-700, -10, -700), Vector3(1400, 300, 1400))
	add_child(node)
	return many


# --- cars ---

func _make_cars() -> void:
	_frost = StandardMaterial3D.new()
	_frost.albedo_color = Color(0.72, 0.92, 1.0, 0.62)
	_frost.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	_frost.roughness = 0.1
	for car in game.traffic.cars:
		var node := CityKit.make(car.kind)
		for part: GeometryInstance3D in node.find_children("*", "GeometryInstance3D", true, false):
			part.visibility_range_end = 115.0
		add_child(node)
		_cars.append(node)


func _show_cars() -> void:
	for k in _cars.size():
		var car := game.traffic.cars[k]
		var node := _cars[k]
		node.visible = car.at.distance_squared_to(eye) < 13000.0 and car.at.distance_squared_to(stage) > 4900.0
		if not node.visible:
			continue
		var flat := 1.0 - 0.28 * car.squash
		var bob := 0.03 * sin(_time * 17.0 + k) * minf(car.fast, 4.0) * 0.25
		var t := 1.0 - car.hop / HeroTraffic.HOP
		var over := Basis(Vector3.RIGHT, 0.0)
		if car.hop > 0.0:  # over the truck, once round and down on its wheels
			bob = 4.0 * (7.0 if car.flips != 0.0 else 4.5) * t * (1.0 - t)
			over = Basis(Vector3.RIGHT, -car.flips * TAU * smoothstep(0.0, 1.0, t)) if car.flips != 0.0 else Basis(Vector3.RIGHT, -0.35 * sin(TAU * t))
		node.transform = Transform3D(Basis(Vector3.UP, car.turn) * over * Basis.from_scale(Vector3(2.0 - flat, flat, 1.0)), car.at + Vector3(0, bob, 0))
		var cold := car.frozen > 0.0
		if node.get_meta("cold", false) != cold:
			node.set_meta("cold", cold)
			for part: GeometryInstance3D in node.find_children("*", "GeometryInstance3D", true, false):
				part.material_overlay = _frost if cold else null
			if not cold:
				puff(car.at + Vector3(0, 2.0, 0), 14, 5.0, Color("#dff8ff"), 0.14)


# --- what one collects ---

func _make_beams() -> void:
	var beam := CylinderMesh.new()
	beam.top_radius = 0.9
	beam.bottom_radius = 0.9
	beam.height = 1.0
	beam.radial_segments = 10
	beam.rings = 0
	beam.cap_top = false
	beam.cap_bottom = false
	var look := StandardMaterial3D.new()
	look.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	look.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	look.cull_mode = BaseMaterial3D.CULL_DISABLED
	look.albedo_color = Color(1.0, 0.86, 0.35, 0.26)
	look.disable_fog = true
	beam.material = look
	_beams = _many_of(beam, HeroBook.FISH.size(), false)


func _settle_fish() -> void:
	var n := 0
	for name: String in game.fish:
		if name in game.found:
			continue
		_beams.set_instance_transform(n, Transform3D(Basis.from_scale(Vector3(1, 26, 1)), game.fish[name] + Vector3(0, 13.4, 0)))
		n += 1
	_beams.visible_instance_count = n


func _make_gems() -> void:
	_gems = _many("crystal", HeroBook.CRYSTALS.size(), false)
	_rockets = _many("bot_rocket", 12, false)
	_balls = _many_of(CityKit.mesh("bot_brute", "Snow"), 9, false)
	_heaps = _many_of(CityKit.mesh("bot_hoof", "Mound"), HEAPS, false)
	_shells = _many_of(_shell(), 4, false)
	_tides = _many_of(CityKit.mesh("bot_fin", "Crest"), 6, false)
	_edges = _many_of(CityKit.mesh("bot_paw", "Edge"), 12, false)
	_slashes = _many_of(CityKit.mesh("bot_paw", "Slash"), 4, false)
	for k in 2:
		var rod := MeshInstance3D.new()
		var mesh := CylinderMesh.new()
		mesh.top_radius = [1.7, 0.85][k]
		mesh.bottom_radius = [1.1, 0.55][k]
		mesh.height = 1.0
		mesh.radial_segments = 12
		mesh.rings = 0
		var light := StandardMaterial3D.new()
		light.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		light.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		light.albedo_color = [Color(1.0, 0.68, 0.18, 0.6), Color(1.0, 0.98, 0.85, 0.95)][k]
		mesh.material = light
		rod.mesh = mesh
		rod.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		rod.hide()
		add_child(rod)
		_rods.append(rod)
	var beam := (_beams.mesh as CylinderMesh).duplicate() as CylinderMesh
	var look := (beam.material as StandardMaterial3D).duplicate() as StandardMaterial3D
	look.albedo_color = Color(0.35, 0.92, 1.0, 0.30)
	beam.material = look
	_gem_beams = _many_of(beam, HeroBook.CRYSTALS.size(), false)


static func _shell() -> Mesh:
	var ball := SphereMesh.new()
	ball.radius = 0.42
	ball.height = 1.5
	ball.radial_segments = 10
	ball.rings = 6
	var look := StandardMaterial3D.new()
	look.albedo_color = Color("#ffd35a")
	look.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	ball.material = look
	return ball


## The beam of the mech.
var _rods: Array[MeshInstance3D] = []
## Its fist on the way: a copy of the forearm with the hand.
var _fist: Node3D


func _show_mech() -> void:
	var on := game.body.beam > 0.0 and game.body.beam < HeroBody.BEAM - 0.22 and game.beam_to != Vector3.ZERO
	var way := game.beam_to - game.beam_from
	for k in 2:
		_rods[k].visible = on and way.length() > 1.0
		if _rods[k].visible:
			var up := way.normalized()
			var side := up.cross(Vector3.RIGHT if absf(up.x) < 0.9 else Vector3.UP).normalized()
			var wide := (1.0 + 0.14 * sin(_time * 50.0 + k)) * smoothstep(0.0, 0.16, game.body.beam)
			_rods[k].global_transform = Transform3D(Basis(side * wide, way, side.cross(up) * wide), game.beam_from + way / 2.0)
	if on and _smoke == 0.0:
		puff(game.beam_to, 7, 14.0, GOLD, 0.34, 0.5, 180.0)
		puff(game.beam_to, 4, 9.0, Color.WHITE, 0.7, 0.5, 180.0)
	var away := false
	for rocket in game.rockets:
		if not rocket.fist:
			continue
		away = true
		if not is_instance_valid(_fist):
			_fist = Node3D.new()
			for part: Array in [["ForeB", Vector3.ZERO], ["HandB", Vector3(0.2, -3.8, 0.1)]]:
				var piece := MeshInstance3D.new()
				piece.mesh = CityKit.mesh("mech", part[0])
				piece.position = part[1]
				_fist.add_child(piece)
			add_child(_fist)
		_fist.show()
		var fly := rocket.speed.normalized() * (-1.0 if rocket.back else 1.0)
		_fist.global_transform = Transform3D(HeroRobot._along(fly, Vector3.UP) * Basis(Vector3.BACK, 0.0 if rocket.back else _time * 9.0) * Basis(Vector3.RIGHT, -PI / 2.0), rocket.at)
		if _smoke == 0.0:
			var tail := rocket.at - fly * 1.5
			puff(tail, 4, 3.0, Color("#ffb35c"), 0.5, 0.4, 180.0)
			puff(tail, 3, 2.0, Color.WHITE, 0.6, 0.6, 180.0)
	if is_instance_valid(_fist) and not away:
		_fist.hide()


## Broken street that jumps up and sinks back.
const HEAPS := 40
## The great waves of the hovercraft.
var _tides: MultiMesh
var _edges: MultiMesh
var _slashes: MultiMesh
var _heaps: MultiMesh
var _shells: MultiMesh
## [where, turned, age, size, seconds it lasts]
var _broken: Array[Array] = []


func heap(at: Vector3, size: float, life := 1.1) -> void:
	if _broken.size() >= HEAPS:
		_broken.pop_front()
	_broken.append([at, randf() * TAU, 0.0, size * randf_range(0.85, 1.15), life])


func _show_heaps(delta: float) -> void:
	var n := 0
	for one: Array in _broken:
		one[2] += delta
		var t: float = one[2]
		var life: float = one[4]
		if t >= life:
			continue
		var up := minf(t / 0.10, 1.0) * (1.0 + 0.45 * maxf(0.0, 1.0 - absf(t - 0.12) / 0.12)) * (1.0 - smoothstep(life * 0.55, life, t))
		_heaps.set_instance_transform(n, Transform3D(Basis(Vector3.UP, one[1]).scaled_local(Vector3(1, maxf(up, 0.02), 1) * float(one[3])), one[0]))
		n += 1
	_heaps.visible_instance_count = n
	_broken = _broken.filter(func(one: Array) -> bool: return one[2] < one[4])


func _show_blades() -> void:
	var n := 0
	var m := 0
	for blade: HeroGame.Blade in game.blades:
		if blade.tour >= 0:
			continue
		if blade.wide:
			if m < 4:
				var size := 3.4 + 1.4 * smoothstep(0.0, 0.4, blade.time) if blade.huge else 1.1 + 1.1 * smoothstep(0.0, 0.4, blade.time)
				_slashes.set_instance_transform(m, Transform3D((Basis.looking_at(-blade.way, Vector3.UP if absf(blade.way.y) < 0.95 else Vector3.RIGHT) * Basis(Vector3.BACK, 0.32) * Basis(Vector3.RIGHT, -1.15)).scaled_local(Vector3.ONE * size), blade.at))
				m += 1
		elif n < 12:
			_edges.set_instance_transform(n, Transform3D(Basis(blade.way.cross(Vector3.UP).normalized() if absf(blade.way.y) < 0.95 else Vector3.RIGHT, 0.55) * Basis(Vector3.UP, _time * 22.0 + n).scaled_local(Vector3.ONE * (2.4 if blade.time > 0.1 else 1.4)), blade.at))
			n += 1
		if _smoke == 0.0:
			puff(blade.at, 3, 2.0, Color("#ffc35c"), 0.30, 0.45, 180.0)
	_edges.visible_instance_count = n
	_slashes.visible_instance_count = m


func _show_tides() -> void:
	var n := 0
	for quake in game.quakes:
		if not quake.water or quake.gone <= 0.0 or n >= 6:
			continue
		var way := Vector3(quake.to.x - quake.from.x, 0, quake.to.z - quake.from.z)
		if way.length() < 0.5:
			continue
		var at := quake.from + way.normalized() * quake.gone
		at.y = maxf(game.city.ground(at.x, at.z, maxf(quake.from.y, 0.0) + 2.5), HeroCity.SEA) - 0.1
		var size := smoothstep(0.0, 14.0, quake.gone) * 0.55 + 0.65
		_tides.set_instance_transform(n, Transform3D(Basis(Vector3.UP, atan2(way.x, way.z)).scaled_local(Vector3(size, size * (1.15 + 0.06 * sin(_time * 30.0)), size)), at))
		n += 1
	_tides.visible_instance_count = n


func _show_gems() -> void:
	var n := 0
	for name: String in game.crystals:
		if name in game.gems:
			continue
		var at := game.crystals[name]
		_gem_beams.set_instance_transform(n, Transform3D(Basis.from_scale(Vector3(1.2, 40, 1.2)), at + Vector3(0, 20.0, 0)))
		_gems.set_instance_transform(n, Transform3D(Basis(Vector3.UP, _time * 1.3 + n) * Basis(Vector3.BACK, 0.16 * sin(_time * 1.7 + n)) * Basis.from_scale(Vector3.ONE * (1.5 + 0.08 * sin(_time * 5.0 + n))), at + Vector3(0, 0.3 * sin(_time * 2.0 + n), 0)))
		n += 1
	_gems.visible_instance_count = n
	_gem_beams.visible_instance_count = n


func _show_rockets(delta: float) -> void:
	_smoke += delta
	var puffs := _smoke > 0.045
	if puffs:
		_smoke = 0.0
	var n := 0
	var m := 0
	var q := 0
	var c := 0
	for rocket: HeroGame.Rocket in game.rockets.slice(0, 18):
		if rocket.fist:
			continue
		var way := rocket.speed.normalized()
		if rocket.shell:
			if q < 4:
				_shells.set_instance_transform(q, Transform3D(Basis.looking_at(way, Vector3.UP if absf(way.y) < 0.95 else Vector3.RIGHT) * Basis(Vector3.RIGHT, PI / 2.0) * Basis.from_scale(Vector3.ONE * 1.5), rocket.at))
				q += 1
			if puffs:
				puff(rocket.at - way, 3, 1.5, Color("#ffb35c"), 0.3, 0.35, 180.0)
				puff(rocket.at - way * 1.5, 2, 1.2, Color.WHITE, 0.34, 0.5, 180.0)
			continue
		if rocket.snow:
			if m < 9:
				_balls.set_instance_transform(m, Transform3D(Basis(Vector3(0.6, 0.8, 0), _time * 9.0 + m).scaled(Vector3.ONE * 1.15), rocket.at))
				m += 1
			if puffs:
				puff(rocket.at, 2, 1.5, Color.WHITE, 0.2, 0.4, 180.0)
			continue
		if rocket.spark > 0:
			_crackers.set_instance_transform(c, Transform3D(Basis.looking_at(-way, Vector3.UP if absf(way.y) < 0.95 else Vector3.RIGHT) * Basis.from_scale(Vector3.ONE * 1.5), rocket.at))
			c += 1
			if puffs:
				puff(rocket.at - way * 0.9, 3, 1.6, SPARKS[rocket.spark % SPARKS.size()], 0.15, 0.5, 180.0)
				puff(rocket.at - way * 0.9, 1, 1.0, Color.WHITE, 0.13, 0.4, 180.0)
			continue
		_rockets.set_instance_transform(n, Transform3D(Basis.looking_at(-way, Vector3.UP if absf(way.y) < 0.95 else Vector3.RIGHT) * Basis(Vector3.BACK, _time * 9.0) * Basis.from_scale(Vector3.ONE * 1.5), rocket.at))
		n += 1
		if puffs:
			puff(rocket.at - way * 0.8, 2, 1.2, Color("#fff3df"), 0.26, 0.45, 180.0)
	_rockets.visible_instance_count = n
	_crackers.visible_instance_count = c
	_balls.visible_instance_count = m
	_shells.visible_instance_count = q


func _show_fish() -> void:
	var n := 0
	for name: String in game.fish:
		if name in game.found:
			continue
		if game.fish[name].distance_squared_to(eye) > 40000.0:
			continue
		_fish.set_instance_transform(n, Transform3D(Basis(Vector3.UP, _time * 1.8 + n) * Basis.from_scale(Vector3.ONE * 1.25), game.fish[name] + Vector3(0, 0.25 * sin(_time * 2.4 + n) - 0.8, 0)))
		n += 1
	_fish.visible_instance_count = n


## From afar a coin is a simple gold disc.
func _plain_coin() -> Mesh:
	var disc := CylinderMesh.new()
	disc.top_radius = 0.34
	disc.bottom_radius = 0.34
	disc.height = 0.09
	disc.radial_segments = 10
	disc.rings = 0
	var tool := SurfaceTool.new()
	var low := FlockKit.mesh("coin").get_aabb()
	tool.append_from(disc, 0, Transform3D(Basis(Vector3.RIGHT, PI / 2.0), low.get_center()))
	var mesh := tool.commit()
	var look := StandardMaterial3D.new()
	look.albedo_color = Color("#ffc42e")
	look.emission_enabled = true
	look.emission = Color("#c07a10")
	mesh.surface_set_material(0, look)
	return mesh


## Behind the eye nothing has to be drawn.
func _behind(at: Vector3) -> bool:
	return (at - eye).dot(game.body.at + Vector3(0, 1, 0) - eye) < -6.0


func _show_coins() -> void:
	if stage != Vector3.INF:
		_coins.visible_instance_count = 0
		_far_coins.visible_instance_count = 0
		return
	if _beat % 15 == 0:
		_near.clear()
		for k in game.coins.size():
			if game.coins[k].distance_squared_to(eye) < FAR_COIN * FAR_COIN:
				_near.append(k)
				if _near.size() >= COINS * 2:
					break
	var n := 0
	var far := 0
	for k in _near:
		if game.coin_away[k] > 0.0 or _behind(game.coins[k]):
			continue
		var close := game.coins[k].distance_squared_to(eye) < 700.0
		if (n if close else far) >= COINS:
			continue
		(_coins if close else _far_coins).set_instance_transform(n if close else far, Transform3D(Basis(Vector3.UP, _time * 3.2 + k * 0.35) * Basis.from_scale(Vector3.ONE * 1.5), game.coins[k]))
		if close:
			n += 1
		else:
			far += 1
	_coins.visible_instance_count = n
	_far_coins.visible_instance_count = far


func _show_men() -> void:
	var n := 0
	for man in game.snowmen:
		if man.away > 0.0 or man.at.distance_squared_to(eye) > 12000.0 or _behind(man.at):
			continue
		var t := minf(man.age * 2.2, 1.0)
		var size := (1.0 + 0.3 * sin(t * PI)) * t
		if size < 0.02:
			continue
		var wave := 0.07 * sin(_time * 3.0 + man.turn)
		_men.set_instance_transform(n, Transform3D(Basis(Vector3.UP, man.turn) * Basis(Vector3.BACK, wave) * Basis.from_scale(Vector3.ONE * size * 0.95), man.at))
		n += 1
	_men.visible_instance_count = n


# --- rings ---

static func _bright(color: Color, glow: float, alpha := 1.0) -> StandardMaterial3D:
	var out := StandardMaterial3D.new()
	out.albedo_color = Color(color, alpha)
	out.roughness = 0.35
	out.emission_enabled = true
	out.emission = color
	out.emission_energy_multiplier = glow
	if alpha < 1.0:
		out.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	return out


func _make_rings() -> void:
	_gold = _bright(GOLD, 0.35)
	_next = _bright(Color("#ffd21f"), 0.6)
	_later = _bright(Color("#4fd2ff"), 0.45, 0.6)
	var mesh := CityKit.mesh("ring")
	for k in 6:
		var ring := MeshInstance3D.new()
		ring.mesh = mesh
		ring.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(ring)
		_rings.append(ring)
		var star := Sprite3D.new()
		star.name = "Star"
		star.texture = load("res://assets/icons/star.svg")
		star.pixel_size = 3.0 / maxf(1.0, star.texture.get_width())
		star.billboard = BaseMaterial3D.BILLBOARD_ENABLED
		ring.add_child(star)


func _show_rings() -> void:
	for k in _rings.size():
		var ring := _rings[k]
		var star := ring.get_node("Star") as Sprite3D
		if not rings:
			ring.hide()
			continue
		var number := 0
		var which := k
		if game.course >= 0:
			which = game.course
			number = game.ring + k
			ring.visible = k < 4 and number < game.rings[which].size()
			star.visible = ring.visible and number == game.rings[which].size() - 1
		else:
			ring.visible = true
			star.visible = true
		if not ring.visible:
			continue
		var at: Array = game.rings[which][number]
		var way: Vector3 = at[1]
		# right before the eye its rim would cover everything
		var off: Vector3 = eye - (at[0] as Vector3)
		var along := off.dot(way)
		if Vector2(along, (off - way * along).length() - HeroGame.RING).length() < 4.5:
			ring.hide()
			continue
		var size := HeroGame.RING * 2.0 / 7.68
		if game.course >= 0 and k == 0:
			size *= 1.0 + 0.07 * sin(_time * 7.0)
			ring.material_override = _next
		elif game.course >= 0:
			size *= 0.9
			ring.material_override = _later
		else:
			ring.material_override = _gold
		ring.transform = Transform3D(Basis.looking_at(way, Vector3.UP if absf(way.y) < 0.95 else Vector3.RIGHT) * Basis(Vector3.BACK, _time * 0.6) * Basis.from_scale(Vector3.ONE * size), at[0])


# --- what the power would hit ---

func _make_mark() -> void:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	for k in 32:  # four bows round the middle
		if k % 8 >= 6:
			continue
		for n: int in [0, 1, 2, 2, 1, 3]:
			var a := TAU * (k + n / 2) / 32.0
			var r := 0.78 if n % 2 == 0 else 1.0
			tool.add_vertex(Vector3(cos(a) * r, sin(a) * r, 0))
	for k in 20:
		for n in 3:
			var a := TAU * (k + n - 1) / 20.0
			tool.add_vertex(Vector3.ZERO if n == 0 else Vector3(cos(a), sin(a), 0) * 0.17)
	_mark = MeshInstance3D.new()
	_mark.mesh = tool.commit()
	var look := StandardMaterial3D.new()
	look.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	look.cull_mode = BaseMaterial3D.CULL_DISABLED
	look.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	look.no_depth_test = true
	look.disable_fog = true
	_mark.material_override = look
	_mark.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_mark.hide()
	add_child(_mark)


func _show_mark() -> void:
	_mark.visible = rings and game.aim != Vector3.INF and not game.body.state in ["dash", "zip"]
	if not _mark.visible:
		return
	var away := game.aim - eye
	var far := maxf(away.length(), 1.0)
	var size := maxf(0.9, far * 0.032) * (1.0 + 0.08 * sin(_time * 8.0))
	_mark.transform = Transform3D(Basis.looking_at(away / far, Vector3.UP if absf(away.y / far) < 0.97 else Vector3.RIGHT) * Basis(Vector3.BACK, _time * 1.5) * Basis.from_scale(Vector3.ONE * size), game.aim - away / far * 1.0)
	(_mark.material_override as StandardMaterial3D).albedo_color = Color(1.0, 0.33, 0.25, 0.95) if game.aims_at in ["snowman", "rascal", "flame", "villain"] else Color(1, 1, 1, 0.75)


# --- walkers ---

func _make_people(own: String) -> void:
	var kinds: Array[String] = []
	for who: String in ["propeller", "hawaii", "pirate", "robot", "kaniek", "domka", "diver"]:
		if who != own and ResourceLoader.exists(FlockKit.FILE % ("penguin_" + who)) and kinds.size() < 6:
			kinds.append(who)
	for who in kinds:
		var many := MultiMesh.new()
		many.transform_format = MultiMesh.TRANSFORM_3D
		many.use_custom_data = true
		many.mesh = FlockCrowd.shape(who)
		many.instance_count = WALKERS
		many.visible_instance_count = 0
		var node := MultiMeshInstance3D.new()
		node.multimesh = many
		node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
		node.custom_aabb = AABB(Vector3(-400, -5, -400), Vector3(800, 60, 800))
		add_child(node)
		_people.append(many)
	for k in WALKERS:
		_walkers.append({"way": randf() * 150.0, "fast": randf_range(1.5, 2.6) * (1.0 if k % 2 else -1.0), "joy": 0.0, "step": randf() * TAU, "turn": 0.0, "look": 0.0, "size": randf_range(0.85, 1.1), "greeted": 0.0})


## Around the blocks near the eye somebody always walks; who walks there depends only on the block.
func _show_people(delta: float) -> void:
	var counts := PackedInt32Array()
	counts.resize(_people.size())
	var me := game.body.at
	var here := Vector2i(roundi(me.x / HeroCity.PITCH + 4.5), roundi(me.z / HeroCity.PITCH + 4.5))
	var k := 0
	var fans: Array[Array] = []
	for j in range(here.y - 1, here.y + 2):
		for i in range(here.x - 1, here.x + 2):
			if i < 0 or j < 0 or i >= HeroCity.SIDE or j >= HeroCity.SIDE or me.y > 90.0:
				continue
			var park := HeroCity.letter(i, j) == "P"
			for n in 7:
				var slot := posmod(i * 7 + j * 31 + n * 11, WALKERS)
				var one := _walkers[slot]
				var block := HeroCity.middle(i, j)
				var p := HeroTraffic.along(Vector2(block.x, block.z), Vector2.ONE * 20.9, 1.5, one.way + n * 23.0) if not park else HeroTraffic.along(Vector2.ZERO, Vector2.ONE * (13.0 + 5.0 * (n % 3)), 9.0, one.way + slot * 9.0)
				var at := Vector3(p.x, HeroCity.KERB, p.y)
				var away := at.distance_squared_to(eye)
				if away < 12.0 or away > 4900.0 or _behind(at):
					continue  # not right before the eye, not where nobody looks
				var off := me - at
				var close := off.length_squared() < 260.0
				if k % 3 == _beat % 3 or close:
					one.joy = move_toward(one.joy, 1.0 if close else 0.0, delta * (4.0 if close else 1.2))
				var goal: float = atan2(off.x, off.z) if close else p.z + (0.0 if one.fast > 0.0 else PI)
				one.look = lerp_angle(one.look, goal, 1.0 - exp(-8.0 * delta))
				var hop: float = absf(sin(_time * 7.5 + slot)) * 0.55 * one.joy
				var kind := slot % maxi(1, _people.size())
				if _people.is_empty() or counts[kind] >= WALKERS:
					continue
				var many := _people[kind]
				many.set_instance_transform(counts[kind], Transform3D(Basis(Vector3.UP, one.look) * Basis.from_scale(Vector3.ONE * float(one.size) * 1.0), at + Vector3(0, hop, 0)))
				many.set_instance_custom_data(counts[kind], Color(one.step, 1.0 - float(one.joy), float(one.joy), 0.0))
				counts[kind] += 1
				k += 1
				if away < 1600.0:
					fans.append([at + Vector3(0, hop, 0), one.look, one.joy])
	for one in _walkers:
		one.way += float(one.fast) * delta * (1.0 - float(one.joy))
		one.step += delta * 7.0
	glory.cheer(delta, fans)
	for n in _people.size():
		_people[n].visible_instance_count = counts[n]


# --- the road of ice ---

func _show_ice(delta: float) -> void:
	var body := game.body
	if body.state == "slide":
		var at := body.at - Vector3(0, 0.12, 0)
		if _ice.is_empty() or _ice[-1].done or _last_ice.distance_to(at) > 12.0:
			_new_ice()
			_last_ice = Vector3.INF
		var road := _ice[-1]
		var points: Array = road.points
		var way := body.speed.normalized() if body.fast() > 1.0 else body.front()
		var side := Vector3.UP.cross(way).normalized().rotated(way, body.lean * 0.55)
		if _last_ice == Vector3.INF or _last_ice.distance_to(at) > 1.3:
			points.append([at, side])
			_last_ice = at
			_draw_ice(road)
			if points.size() > ICE_ROOM:
				road.done = true
				_new_ice()
				_ice[-1].points.append([at, side])
		elif points.size() > 1:
			points[-1] = [at, side]
			_draw_ice(road)
			_last_ice = points[-2][0]
		_spray += delta
		if _spray > 0.09:
			_spray = 0.0
			puff(at + side * (1.0 if randf() < 0.5 else -1.0), 3, 4.0, Color("#e9fbff"), 0.10, 0.5)
	elif not _ice.is_empty():
		_ice[-1].done = true
	for road in _ice.duplicate():
		road.age += delta
		var node: MeshInstance3D = road.node
		if road.age > MELT - 1.5:
			var t := clampf((road.age - MELT + 1.5) / 1.5, 0.0, 1.0)
			node.position.y = -3.0 * t * t
			node.transparency = t
			if t >= 1.0 and road.done:
				var points: Array = road.points
				if not points.is_empty():
					puff((points[points.size() / 2][0] as Vector3) - Vector3(0, 3, 0), 8, 3.0, Color("#dff8ff"), 0.14)
				node.queue_free()
				_ice.erase(road)


func _new_ice() -> void:
	var node := MeshInstance3D.new()
	node.mesh = ArrayMesh.new()
	node.material_override = _ice_look
	add_child(node)
	_ice.append({"node": node, "points": [], "age": 0.0, "done": false})


func _draw_ice(road: Dictionary) -> void:
	var points: Array = road.points
	if points.size() < 2:
		return
	# across: outer foot, rim, inner edge, middle, and back
	var cut: Array[Vector2] = [Vector2(-1.25, -0.35), Vector2(-1.35, 0.34), Vector2(-1.05, 0.36), Vector2(-0.9, 0.02), Vector2(0.9, 0.02), Vector2(1.05, 0.36), Vector2(1.35, 0.34), Vector2(1.25, -0.35), Vector2(-1.25, -0.35)]
	var colors: Array[Color] = [Color("#58b4e6"), Color("#9adcf7"), Color("#f3fdff"), Color("#b9e9fb"), Color("#b9e9fb"), Color("#f3fdff"), Color("#9adcf7"), Color("#58b4e6"), Color("#3f9dd6")]
	var at := PackedVector3Array()
	var tint := PackedColorArray()
	var index := PackedInt32Array()
	var normals := PackedVector3Array()
	var wide := cut.size()
	for k in points.size():
		var side: Vector3 = points[k][1]
		var ahead: Vector3 = ((points[mini(k + 1, points.size() - 1)][0] as Vector3) - (points[maxi(k - 1, 0)][0] as Vector3)).normalized()
		var up := ahead.cross(side).normalized()
		for c in wide:
			at.append((points[k][0] as Vector3) + side * cut[c].x + up * cut[c].y)
			normals.append((up * 0.8 + side * cut[c].x * 0.3).normalized() if c < wide - 1 else -up)
			tint.append(colors[c].lightened(0.35 if k % 4 == 0 else 0.0))
			if k > 0 and c < wide - 1:
				var n := k * wide + c
				index.append_array(PackedInt32Array([n - wide, n - wide + 1, n + 1, n - wide, n + 1, n]))
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = at
	arrays[Mesh.ARRAY_NORMAL] = normals
	arrays[Mesh.ARRAY_COLOR] = tint
	arrays[Mesh.ARRAY_INDEX] = index
	var mesh := (road.node as MeshInstance3D).mesh as ArrayMesh
	mesh.clear_surfaces()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)


# --- puffs and rings of light ---

func puff(at: Vector3, amount: int, speed := 6.0, color := Color.WHITE, size := 0.16, time := 0.7, spread := 75.0, way := Vector3.UP) -> void:
	Puff.burst(self, at, amount, spread, speed, color, size, time, way, -11.0)


## A ring of light or snow that grows and fades.
func wave(at: Vector3, face: Vector3, color: Color, wide := 7.0, time := 0.45, thick := 0.16) -> void:
	var node := MeshInstance3D.new()
	var mesh := TorusMesh.new()
	mesh.inner_radius = 1.0 - thick
	mesh.outer_radius = 1.0
	mesh.rings = 28
	mesh.ring_segments = 6
	node.mesh = mesh
	var look := StandardMaterial3D.new()
	look.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	look.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	look.albedo_color = Color(color, 0.85)
	node.material_override = look
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.position = at
	var up := face.normalized()
	var side := up.cross(Vector3.RIGHT if absf(up.x) < 0.9 else Vector3.UP).normalized()
	node.basis = Basis(side, up, side.cross(up)).scaled_local(Vector3(0.3, 0.3, 0.3))
	add_child(node)
	var tween := node.create_tween().set_parallel()
	tween.tween_property(node, "scale", Vector3(wide, wide * 0.5, wide), time).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	tween.tween_property(look, "albedo_color:a", 0.0, time).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	tween.chain().tween_callback(node.queue_free)


## Lightning along these points: it trembles three times and is gone.
func lightning(points: PackedVector3Array) -> void:
	if points.size() < 2:
		return
	if _zap_look == null:
		_zap_look = StandardMaterial3D.new()
		_zap_look.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		_zap_look.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		_zap_look.vertex_color_use_as_albedo = true
		_zap_look.cull_mode = BaseMaterial3D.CULL_DISABLED
	var node := MeshInstance3D.new()
	var mesh := ImmediateMesh.new()
	node.mesh = mesh
	node.material_override = _zap_look
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(node)
	_draw_zap(mesh, points, 1.0)
	var tween := node.create_tween()
	for k in 4:
		tween.tween_interval(0.07)
		tween.tween_callback(_draw_zap.bind(mesh, points, 1.0 - 0.2 * (k + 1)))
	tween.tween_interval(0.06)
	tween.tween_callback(node.queue_free)


func _draw_zap(mesh: ImmediateMesh, points: PackedVector3Array, strong: float) -> void:
	mesh.clear_surfaces()
	mesh.surface_begin(Mesh.PRIMITIVE_TRIANGLES)
	for k in points.size() - 1:
		var way := points[k + 1] - points[k]
		var pieces := clampi(int(way.length() / 2.2), 2, 16)
		for branch in 2:
			var last := points[k]
			for i in range(1, pieces + 1):
				var next := points[k] + way * (float(i) / pieces)
				if i < pieces:
					next += Vector3(randf_range(-1, 1), randf_range(-1, 1), randf_range(-1, 1)) * (0.75 + 0.7 * branch)
				_bar(mesh, last, next, (0.42 if branch == 0 else 0.16) * strong + 0.05, Color(1.0, 0.82, 0.16, 0.75))
				if branch == 0:
					_bar(mesh, last, next, 0.15 * strong + 0.03, Color(1, 1, 1, 1))
				last = next
	mesh.surface_end()


## A flat stripe that looks at the eye.
func _bar(mesh: ImmediateMesh, from: Vector3, to: Vector3, wide: float, color: Color) -> void:
	var side := (to - from).cross(eye - from).normalized() * wide
	mesh.surface_set_color(color)
	for p: Vector3 in [from - side, from + side, to + side, from - side, to + side, to - side]:
		mesh.surface_add_vertex(p)


## The whirl of a portal looking that way; it opens, turns and closes (life 0: it stays).
func portal(at: Vector3, face: Vector3, wide := 2.6, life := 0.5) -> MeshInstance3D:
	if _swirl_look == null:
		_swirl_look = StandardMaterial3D.new()
		_swirl_look.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		_swirl_look.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		_swirl_look.albedo_texture = load("res://assets/ui/hero_swirl.png")
		_swirl_look.cull_mode = BaseMaterial3D.CULL_DISABLED
	var node := MeshInstance3D.new()
	var mesh := QuadMesh.new()
	mesh.size = Vector2.ONE * 2.0
	node.mesh = mesh
	node.material_override = _swirl_look
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var holder := Node3D.new()
	holder.position = at
	var out := face.normalized() if face.length() > 0.1 else Vector3.BACK
	holder.basis = Basis.looking_at(out, Vector3.UP if absf(out.y) < 0.95 else Vector3.RIGHT)
	add_child(holder)
	holder.add_child(node)
	node.scale = Vector3.ONE * 0.05
	var turn := node.create_tween().set_loops()
	turn.tween_property(node, "rotation:z", TAU, 0.8).from(0.0)
	var tween := holder.create_tween()
	tween.tween_property(holder, "scale", Vector3.ONE * wide * 20.0, 0.13).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	if life > 0.0:
		tween.tween_interval(life)
		tween.tween_property(holder, "scale", Vector3.ONE * 0.01, 0.16)
		tween.tween_callback(holder.queue_free)
	return node


func _close(door: MeshInstance3D) -> void:
	if not is_instance_valid(door):
		return
	var holder := door.get_parent() as Node3D
	var tween := holder.create_tween()
	tween.tween_property(holder, "scale", Vector3.ONE * 0.01, 0.16)
	tween.tween_callback(holder.queue_free)


## What the later heroes throw.
func _show_thrown() -> void:
	var n := 0
	var great := 0
	for ball: HeroGame.Boulder in game.boulders.slice(0, 4):
		var flat := Vector3(ball.speed.x, 0, ball.speed.z)
		var axis := Vector3.UP.cross(flat).normalized() if flat.length() > 0.5 else Vector3.RIGHT
		if ball.might > 0.0:
			if great < 3:
				_giants.set_instance_transform(great, Transform3D(Basis(axis, ball.time * 6.5).scaled(Vector3.ONE * ball.size), ball.at))
				great += 1
		else:
			_boulders.set_instance_transform(n, Transform3D(Basis(axis, ball.time * flat.length() / ball.size * 0.8).scaled(Vector3.ONE * ball.size / _ball_size()), ball.at))
			n += 1
		if _beat % 3 == 0:
			puff(ball.at - Vector3(0, ball.size * 0.7, 0), 4 if ball.might <= 0.0 else 9, 5.0 + ball.size, Color.WHITE, 0.16 + ball.size * 0.08, 0.6)
	_boulders.visible_instance_count = n
	_giants.visible_instance_count = great
	n = 0
	for blade: HeroGame.Blade in game.blades:
		if blade.tour >= 0:
			if n < 8:
				_boomerangs.set_instance_transform(n, Transform3D(Basis(Vector3.RIGHT, 0.25) * Basis(Vector3.UP, _time * 26.0).scaled(Vector3.ONE * (2.0 if blade.might <= 0.0 else 3.2)), blade.at))
				n += 1
			if _beat % 2 == 0:
				puff(blade.at, 2, 1.0, SPARKS[(_beat / 2) % SPARKS.size()], 0.17, 0.5, 180.0)
	_boomerangs.visible_instance_count = n
	n = 0
	for haul: HeroGame.Haul in game.hauls.slice(0, 12):
		if haul.time < 0.0:
			continue
		if not _doors.has(haul):
			_doors[haul] = portal(haul.to + Vector3(0, 13.6, 0), Vector3.UP, 3.0, 0.0)
		if haul.time < 0.15:
			continue
		var flat := 1.0 if haul.lies <= 0.0 else 1.0 - 0.35 * maxf(0.0, (haul.lies - 0.6) / 0.3)
		var gone := clampf(haul.lies / 0.2, 0.0, 1.0) if haul.lies > 0.0 else clampf((haul.time - 0.1) / 0.15, 0.1, 1.0)
		var wag := 0.22 * sin(_time * 26.0) if haul.lies > 0.0 else 0.0
		_hauls.set_instance_transform(n, Transform3D(Basis(Vector3.UP, haul.to.x + wag) * Basis(Vector3.BACK, 0.25 * sin(_time * 19.0) if haul.lies > 0.0 else -0.5) * Basis.from_scale(Vector3(1.0, flat, 1.0) * _fish_size() * gone * (1.0 if haul.might <= 0.0 else 1.6)), haul.at))
		n += 1
	_hauls.visible_instance_count = n
	for haul: HeroGame.Haul in _doors.keys():
		if _doors[haul] != null and haul.lies > 0.0 and haul.lies < 0.65:
			_close(_doors[haul])
			_doors[haul] = null
		if not haul in game.hauls:
			if _doors[haul] != null:
				_close(_doors[haul])
			_doors.erase(haul)


const SPARKS: Array[Color] = [Color("#ff5b5b"), Color("#ffb02e"), Color("#ffe24a"), Color("#6fe06a"), Color("#58b8ff"), Color("#c07bff")]


func _ball_size() -> float:
	return maxf(_boulders.mesh.get_aabb().size.y * 0.5, 0.01)


func _fish_size() -> float:
	return 4.2 / maxf(_hauls.mesh.get_aabb().get_longest_axis_size(), 0.01)


## Icy breath: a fan of snow flies ahead and crystals grow where it ends.
func breath(to: Vector3) -> void:
	var from := actor.middle()
	var way := (to - from)
	way.y = maxf(way.y, -0.2)
	way = way.normalized()
	puff(from + way, 34, 26.0, Color("#eafcff"), 0.17, 0.5, 24.0, way)
	puff(from + way, 18, 20.0, Color("#8fdcff"), 0.22, 0.45, 18.0, way)
	var floor_ := maxf(game.city.ground(to.x, to.z, to.y + 2.0), HeroCity.SEA)
	wave(Vector3(to.x, floor_ + 0.3, to.z), Vector3.UP, Color("#aeeaff"), 14.0, 0.6)
	for k in 9:
		var crystal := CityKit.make("x_shoulder")
		var a := TAU * k / 9.0 + randf()
		var r := randf_range(2.0, 8.0)
		var at := Vector3(to.x + cos(a) * r, 0, to.z + sin(a) * r)
		at.y = maxf(game.city.ground(at.x, at.z, to.y + 2.0), HeroCity.SEA) - 0.1
		crystal.position = at
		crystal.rotation = Vector3(0, randf() * TAU, 0.9)
		crystal.scale = Vector3.ONE * 0.05
		add_child(crystal)
		var tween := crystal.create_tween()
		tween.tween_property(crystal, "scale", Vector3.ONE * randf_range(4.0, 7.5), 0.3).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT).set_delay(0.08 + r * 0.02)
		tween.tween_interval(3.2)
		tween.tween_property(crystal, "scale", Vector3.ONE * 0.05, 0.5)
		tween.tween_callback(crystal.queue_free)


func fish_taken(name: String) -> void:
	var at := game.fish[name]
	puff(at, 26, 9.0, GOLD, 0.16, 1.0)
	puff(at, 12, 6.0, Color.WHITE, 0.12, 0.9)
	wave(at, Vector3.UP, GOLD, 9.0, 0.6)
	wave(at, game.body.front(), Color("#fff3b0"), 6.0, 0.5)
	_settle_fish()


func show_at(delta: float, from: Vector3) -> void:
	eye = from
	_time += delta
	_beat += 1
	_show_cars()
	_show_coins()
	_show_fish()
	_show_gems()
	_show_rockets(delta)
	_show_heaps(delta)
	_show_tides()
	_show_blades()
	_show_thrown()
	_show_mech()
	_show_men()
	_show_rings()
	_show_mark()
	_show_people(delta)
	_show_ice(delta)
	actor.show_at(delta)
	folk.show_at(delta)
	foes.show_at(delta)
	surf.show_at(delta, game.body, self)
	mighty.show_at(delta)
	glory.step(delta)
	var big := 6.0 if game.body.giant() else 2.4 if game.body.robot != "" else 1.0
	trail.follow(delta, actor.middle() if game.body.robot == "" else game.body.at + Vector3(0, big, 0), game.body.speed, Basis.looking_at(-(eye - game.body.at).normalized()) if eye.distance_to(game.body.at) > 0.1 else Basis.IDENTITY, big, game.body.state != "blink", eye)
