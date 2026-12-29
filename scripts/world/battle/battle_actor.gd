class_name BattleActor
extends Node3D
## A penguin of the battle as one sees it: a ring in the colour of the team, a body that leans into the run, throws, and turns into a snowman.

## All penguins are about so high in the battle: nobody is hard to hit or to see.
const TALL := 1.42

var fighter: BattleFighter
var penguin: Penguin
var is_player := false
## The potion of the alchemist makes a giant.
var grown := 1.0
var _size := 1.0
var _ring: MeshInstance3D
var _arrow: MeshInstance3D
var _shadow: MeshInstance3D
var _snowman: Node3D
var _head: Node3D
var _arms: Array[Node3D] = []
var _shield: MeshInstance3D
var _ice: MeshInstance3D
var _mop: Node3D
var _snow_age := -1.0
var _last := Vector2.ZERO
var _squash := 0.0
var _squash_speed := 0.0
var _yaw := 0.0
var _time := randf() * 9.0
var _aimed := 0.0
var _turning := 0.0
var _drawn := false
var _wobble := 0.0
## The hobby horse and the ice cream lance of the knight.
var _horse: Node3D
## The shield in front while it stops the snow.
var _guard: Node3D
var _steam: CPUParticles3D
var _high := 0.0
## A hop because the ground shakes or the music plays: seconds left, of how many, how high.
var _hop_left := 0.0
var _hop_long := 1.0
var _hop_high := 0.0


func setup(who: BattleFighter, clothes: Array, stars: int, player: bool) -> void:
	fighter = who
	is_player = player
	penguin = Penguin.new()
	penguin.species = who.species
	penguin.playful = false
	penguin.adaptive = who.gadget and who.gadget.battle and who.gadget.battle.together > 0 and not player
	penguin.light_from = 3.5
	penguin.pitch = Catalog.PITCH[who.species]
	penguin.snow = 0 if stars < 2 else stars
	_size = TALL / (float(Penguin.SHAPES[who.species]["head_z"]) + float(Penguin.SHAPES[who.species]["head"]))
	penguin.scale = Vector3.ONE * _size
	add_child(penguin)
	Wear.dress(penguin, clothes)
	BattleModel.dress(penguin, ["blue", "orange", "red"][who.side()], who.team != 0)
	if penguin.adaptive and penguin.is_bared():  # many penguins: whoever has a hat or hair of its own keeps it, so that the light twin may be shown
		Wear.dress(penguin, clothes.filter(func(id: String) -> bool: return Catalog.THINGS[id].slot != "head"))
		BattleModel.dress(penguin, ["blue", "orange", "red"][who.side()])
	var color := BattleFlying.TEAM[who.side()]
	_shadow = _flat(BattleMeshes.disc(0.0, 0.5, 20), Color(0.16, 0.28, 0.50, 0.40), 0.58, 0.035)
	_ring = _flat(BattleMeshes.disc(0.70 if player else 0.76, 0.09, 32), color, 0.80 if player else 0.68, 0.04)
	if player:
		_arrow = _flat(_arrow_mesh(), Color("#ffffff").lerp(color, 0.25), 1.0, 0.045)
	_snowman = BattleModel.make("snowman")
	_snowman.hide()
	add_child(_snowman)
	_head = _snowman.find_child("Head") as Node3D
	_arms.assign([_snowman.find_child("ArmL"), _snowman.find_child("ArmR")])
	var scarf := _snowman.find_child("Scarf") as MeshInstance3D
	var cloth := (scarf.mesh.surface_get_material(0) as StandardMaterial3D).duplicate() as StandardMaterial3D
	cloth.albedo_color = color
	scarf.material_override = cloth
	_shield = _bubble(Color(0.55, 0.85, 1.0, 0.30), 0.95)
	_ice = MeshInstance3D.new()
	var cube := BoxMesh.new()
	cube.size = Vector3(1.15, 1.55, 1.15)
	cube.material = BattleMeshes.film(Color(0.60, 0.88, 1.0, 0.55), 1)
	(cube.material as StandardMaterial3D).shading_mode = BaseMaterial3D.SHADING_MODE_PER_PIXEL
	(cube.material as StandardMaterial3D).cull_mode = BaseMaterial3D.CULL_BACK
	_ice.mesh = cube
	_ice.position.y = 0.78
	_ice.hide()
	add_child(_ice)
	if BattleStyles.star_of(who.species).blocks[0].has("ride"):
		_horse = BattleModel.make("hobbyhorse")
		_horse.hide()
		add_child(_horse)
	if who.style == "bash":
		_guard = BattleModel.make("bigshield")
		_guard.hide()
		add_child(_guard)
	_steam = _hot_beak()
	_last = who.at
	_yaw = atan2(who.facing.x, who.facing.y)
	position = Vector3(who.at.x, 0, who.at.y)
	penguin.rotation.y = _yaw


func _flat(mesh: Mesh, color: Color, wide: float, high: float) -> MeshInstance3D:
	var node := MeshInstance3D.new()
	node.mesh = mesh
	node.material_override = BattleMeshes.film(color)
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.scale = Vector3(wide, 1, wide)
	node.position.y = high
	add_child(node)
	return node


static func _arrow_mesh() -> ArrayMesh:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	for at: Vector3 in [Vector3(-0.24, 0, 0.86), Vector3(0.24, 0, 0.86), Vector3(0, 0, 1.18)]:
		tool.set_color(Color.WHITE)
		tool.set_normal(Vector3.UP)
		tool.add_vertex(at)
	return tool.commit()


func _bubble(color: Color, wide: float) -> MeshInstance3D:
	var node := MeshInstance3D.new()
	var ball := SphereMesh.new()
	ball.radius = wide
	ball.height = wide * 2.0
	ball.radial_segments = 20
	ball.rings = 10
	ball.material = BattleMeshes.film(color, 1)
	(ball.material as StandardMaterial3D).cull_mode = BaseMaterial3D.CULL_BACK
	(ball.material as StandardMaterial3D).rim_enabled = true
	node.mesh = ball
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.position.y = 0.75
	node.hide()
	add_child(node)
	return node


## White clouds out of a beak that has met a chili.
func _hot_beak() -> CPUParticles3D:
	var drops := CPUParticles3D.new()
	var ball := Puff.ball(Color.WHITE, 0.1)
	(ball.material as StandardMaterial3D).vertex_color_use_as_albedo = true
	drops.mesh = ball
	drops.amount = 14
	drops.lifetime = 0.6
	drops.emitting = false
	drops.color = Color("#fff1ea")
	drops.direction = Vector3(0, 0.5, 1)
	drops.spread = 22.0
	drops.initial_velocity_min = 1.2
	drops.initial_velocity_max = 2.6
	drops.gravity = Vector3(0, 2.2, 0)
	drops.scale_amount_min = 0.7
	drops.scale_amount_max = 1.9
	drops.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	drops.position = Vector3(0, TALL * 0.78, 0.45)
	penguin.add_child(drops)
	return drops


## Hop, hop: the horse and the rider jump together.
func _ride(delta: float) -> void:
	var on := fighter.dash > 0.0 and fighter.dash_star
	if on:
		_horse.show()
	var size := move_toward(_horse.scale.x if _horse.visible else 0.05, 1.0 if on else 0.05, delta * (7.0 if on else 4.0))
	_horse.scale = Vector3.ONE * size * 1.12
	_horse.visible = on or size > 0.06
	if _horse.visible:
		var hop := absf(sin(_time * 12.0)) * float(on)
		penguin.position.y = 0.20 * hop
		_horse.position = Vector3(sin(_yaw) * 0.30, 0.26 * hop, cos(_yaw) * 0.30)
		_horse.rotation = Vector3(0.14 * cos(_time * 24.0) * float(on), _yaw, 0)


## moved = false: the round stands still (before the whistle, after the end).
func move(delta: float, moving: bool) -> void:
	_time += delta
	var jump := fighter.at.distance_squared_to(_last) > 4.0  # back at the base
	var went := 0.0 if jump else fighter.at.distance_to(_last)
	_last = fighter.at
	position = Vector3(fighter.at.x, 0, fighter.at.y)
	_snow(delta)
	var shown := fighter.visible or fighter.team == 0
	if visible != shown:
		visible = shown
		penguin.unseen = not shown
	if not fighter.playing():
		penguin.waddle = 0.0
		return
	# the squash is a spring: thrown, hit, landed
	_squash_speed += (-_squash * 420.0 - _squash_speed * 19.0) * delta
	_squash = clampf(_squash + _squash_speed * delta, -0.35, 0.35)
	penguin.scale = Vector3(1.0 - _squash * 0.6, 1.0 + _squash, 1.0 - _squash * 0.6) * _size * grown
	grown = move_toward(grown, (1.55 if fighter.big > 0.0 and moving else 1.0) + 0.045 * mini(fighter.power, BattleRoyal.MOST), delta * 2.6)
	if not moving:
		penguin.waddle = move_toward(penguin.waddle, 0.0, delta * 6.0)
		return
	var sliding := fighter.dash > 0.0 and not fighter.dash_block.has("clean") and not fighter.dash_block.has("charge") and not fighter.dash_block.has("upright") and not fighter.dash_block.has("boat")
	var stance := "belly" if sliding else "stand"
	if penguin.stance != stance:
		penguin.stance = stance
	var riding := fighter.dash > 0.0 and fighter.dash_block.has("boat")
	_high = 2.6 if fighter.flying() else move_toward(_high, 0.26 if riding else 0.0, delta * (13.0 if _high > 0.5 else 2.5))
	penguin.position.y = _high
	_forest(delta)
	_steam.emitting = fighter.hot > 0.0
	if fighter.hot > 0.0:
		penguin.position.y = 0.14 * absf(sin(_time * 19.0))
	if _hop_left > 0.0:
		_hop_left -= delta
		penguin.position.y += _hop_high * sin(PI * clampf(_hop_left / _hop_long, 0.0, 1.0))
	if _horse:
		_ride(delta)
	if _guard:
		var up := clampf((_guard.scale.x if _guard.visible else 0.05) + (9.0 if fighter.guard > 0.0 else -7.0) * delta, 0.05, 1.0)
		_guard.visible = up > 0.06
		_guard.scale = Vector3.ONE * up
		_guard.position = Vector3(sin(_yaw) * 0.72, 0.72, cos(_yaw) * 0.72)
		_guard.rotation = Vector3(-0.12, _yaw, 0)
	penguin.walked += went / _size
	var speed := went / maxf(delta, 0.001)
	penguin.waddle = move_toward(penguin.waddle, 1.0 if speed > 0.5 and not sliding and not riding else 0.0, delta * 9.0)
	var to := atan2(fighter.facing.x, fighter.facing.y)
	_aimed = maxf(0.0, _aimed - delta)
	_yaw = lerp_angle(_yaw, to, 1.0 - exp(-(40.0 if _aimed > 0.0 else 16.0) * delta))
	_turning = move_toward(_turning, 1.0 if fighter.dash > 0.0 and fighter.dash_block.has("clean") else 0.0, delta * 5.0)
	penguin.rotation.y = _yaw + (_time * 11.0 if _turning > 0.0 else 0.0)  # the waltz with the mop
	penguin.lean.y = lerpf(penguin.lean.y, 0.26 * sin(_time * 7.0) if fighter.dizzy > 0.0 else 0.07 * sin(_time * 5.0) if riding else 0.0, 1.0 - exp(-12.0 * delta))
	penguin.lean.x = lerpf(penguin.lean.x, clampf(speed * 0.03, 0.0, 0.16) if not sliding else 0.0, 1.0 - exp(-10.0 * delta))
	if fighter.flying() or fighter.veil > 0.0:
		penguin.hide()  # only bats, or a box
	elif fighter.hidden > 0.0:
		penguin.visible = fmod(_time, 0.16) < 0.10  # flickers: only its own team sees it
	elif not penguin.visible:
		penguin.show()
	_ice.visible = fighter.frozen > 0.0 and fighter.asleep <= 0.0
	if _ice.visible:
		_ice.position.x = 0.03 * sin(_time * 40.0) if fighter.frozen < 0.5 else 0.0
	var safe := fighter.safe > 0.0 and fighter.leap <= 0.0 and fighter.under <= 0.0 and not fighter.flying() and _high < 0.5 and (fighter.safe > 0.6 or fmod(_time, 0.2) < 0.12)
	_shield.visible = safe
	if safe:
		_shield.scale = Vector3.ONE * (1.0 + 0.03 * sin(_time * 7.0))
	if is_player:
		_ring.scale = Vector3.ONE * (0.80 + 0.04 * sin(_time * 5.0))
		_arrow.rotation.y = to
	penguin.eyes = "sleep" if fighter.asleep > 0.0 else "happy" if fighter.show >= 0.0 and fighter.show_star or riding or fighter.dizzy > 0.0 else "open"


## The bow while it is drawn, the leap over the rainbow, feet that slide on shining dust.
func _forest(delta: float) -> void:
	if fighter.drawing and not _drawn:
		BattleMoves.play(penguin, "draw")
		if fighter.index == 0:
			Sounds.play(self, "bow_draw", -10.0)
	elif not fighter.drawing and _drawn and penguin.doing == "draw":
		penguin.calm()
	_drawn = fighter.drawing
	if _drawn:
		_aimed = 0.1
	_wobble = move_toward(_wobble, 1.0 if fighter.slip > 0.0 else 0.0, delta * 6.0)
	penguin.lean.y = 0.22 * _wobble * sin(_time * 13.0)
	if fighter.leap > 0.0:
		penguin.position.y = BattleShows.arch(1.0 - fighter.leap / fighter.leap_long)
	var high := penguin.position.y
	_shadow.scale = Vector3(0.58, 1, 0.58) * (1.0 - 0.12 * high)


func thrown(strong := 1.0) -> void:
	_aimed = 0.3
	_squash_speed = -5.5 * strong
	BattleMoves.throw(penguin, fighter.style)


## Everybody hops: only a picture.
func hop(high: float, seconds := 0.36) -> void:
	_hop_left = seconds
	_hop_long = seconds
	_hop_high = high


func hit(damage: float) -> void:
	_squash_speed = -3.0 - 2.2 * minf(damage, 3.0)
	if not penguin.busy:
		BattleMoves.play(penguin, "ouch")


func star() -> void:
	_squash_speed = 6.0
	var own: String = BattleStyles.own(fighter.species, "STAR_MOVE", "")
	if own.begins_with("trick:"):
		penguin.trick(own.trim_prefix("trick:"))
	elif own != "":
		BattleMoves.play(penguin, own)
	elif BattleMoves.STAR.has(fighter.species) and fighter.show_star and fighter.show >= 0.0:
		BattleMoves.play(penguin, BattleMoves.STAR[fighter.species])
	elif _horse:
		BattleMoves.play(penguin, "ride")
	elif BattleStyles.star_of(fighter.species).blocks[0].has("boat"):
		penguin.trick("flap")
	elif not BattleStyles.star_of(fighter.species).blocks[0].has("over"):
		penguin.trick("signature")


func become_snowman() -> void:
	_snow_age = 0.0
	_ice.hide()
	_shield.hide()
	_steam.emitting = false
	if _horse:
		_horse.hide()
	if _guard:
		_guard.hide()
	penguin.calm()
	penguin.hide()
	penguin.stance = "stand"
	_snowman.show()
	_ring.show()


## Out of the snow, at home again.
func wake() -> void:
	_snow_age = -1.0
	_snowman.hide()
	penguin.show()
	_last = fighter.at
	position = Vector3(fighter.at.x, 0, fighter.at.y)
	_yaw = atan2(fighter.facing.x, fighter.facing.y)
	_squash = -0.3
	BattleMoves.play(penguin, "ouch")


func _snow(delta: float) -> void:
	if _snow_age < 0.0:
		return
	_snow_age += delta
	var t := minf(1.0, _snow_age / 0.45)
	var grown := 1.0 - pow(2.0, -9.0 * t) * cos(t * TAU * 1.6)
	_snowman.scale = Vector3(1.0 / sqrt(maxf(grown, 0.3)), maxf(grown, 0.05), 1.0 / sqrt(maxf(grown, 0.3)))
	var left := fighter.snowman
	var shake := smoothstep(1.0, 0.0, left)  # it wakes up inside
	_snowman.rotation = Vector3(0, 0.25 * sin(_snow_age * 1.7), 0.14 * shake * sin(_snow_age * 38.0))
	_head.rotation = Vector3(0.08 * sin(_snow_age * 3.1), 0.7 * sin(_snow_age * 2.3), 0.12 * sin(_snow_age * 4.0))
	for i in 2:
		_arms[i].rotation.z = (0.35 + 0.35 * shake) * sin(_snow_age * (7.0 + 14.0 * shake) + i * 1.3)
