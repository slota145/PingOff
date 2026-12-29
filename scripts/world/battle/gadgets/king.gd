extends BattleGadget
## The red carpet: friends run along it like the wind.

const TIME := 14.0
const WHEN := "chase"
const SOUND: Array = ["fanfare", -8.0, 1.2]
const COLOR := Color("#ff7a6a")
const LONG := 7.0

var _cloth: MeshInstance3D

func use(to: Vector2) -> bool:
	var way := to.normalized()
	var thing := put(me.at - way * 0.8, 6.0, 0.95, way)
	thing.angle = look_to(way)
	return true


func move(thing: Thing, _delta: float) -> void:
	for who in battle.fighters:
		var to := who.at - thing.at
		var along := to.dot(thing.velocity)
		if who.playing() and along > -0.3 and along < LONG and absf(to.dot(thing.velocity.orthogonal())) < thing.radius:
			if who.team == me.team:
				who.fast = maxf(who.fast, 0.8)
				who.slow = 0.0
			elif who.safe <= 0.0:
				who.slip = maxf(who.slip, 0.3)


func ready() -> void:
	super()
	var parts: Array[Array] = [[BattleMeshes._box(1.7, 0.05, LONG), Vector3(0, 0.03, LONG / 2.0), Vector3.ONE, Color("#d8303a")], [BattleMeshes._box(0.14, 0.055, LONG - 0.3), Vector3(-0.66, 0.035, LONG / 2.0), Vector3.ONE, Color("#ffd04a")],
		[BattleMeshes._box(0.14, 0.055, LONG - 0.3), Vector3(0.66, 0.035, LONG / 2.0), Vector3.ONE, Color("#ffd04a")]]
	for i in 9:
		for end: float in [-0.1, LONG + 0.1]:
			parts.append([BattleMeshes._box(0.09, 0.04, 0.24), Vector3(-0.72 + 0.18 * i, 0.03, end), Vector3.ONE, Color("#ffd04a")])
	for i in 5:
		parts.append([BattleMeshes._box(0.34, 0.056, 0.34), Vector3(0, 0.035, 0.9 + 1.3 * i), Vector3.ONE, Color("#f4c23a")])
	_cloth = MeshInstance3D.new()
	_cloth.mesh = BattleMeshes.put_together(parts)
	_cloth.hide()
	field.add_child(_cloth)


func show(delta: float) -> void:
	super(delta)
	_cloth.visible = battle != null and not battle.over and not things.is_empty()
	if _cloth.visible:
		var thing := things[0]
		_cloth.position = Vector3(thing.at.x, 0.02, thing.at.y)
		_cloth.rotation.y = -thing.angle
		_cloth.scale = Vector3(minf(1.0, thing.left * 4.0) + 0.001, 1, minf(1.0, 0.05 + thing.age * 3.2))
