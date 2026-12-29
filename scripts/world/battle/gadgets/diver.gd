extends BattleGadget
## Down under the snow! Only the periscope looks out.

const TIME := 14.0
const WHEN := "danger"
const SOUND: Array = ["dig", -5.0, 1.0]
const CLIPS: Array[String] = ["plop"]
const COLOR := Color("#ffe07a")
const LONG := 2.8

var _node: Node3D

func use(_to: Vector2) -> bool:
	me.under = LONG
	me.veil = LONG
	me.safe = maxf(me.safe, LONG)
	me.fast = maxf(me.fast, LONG)
	return true


func ready() -> void:
	super()
	_node = prop("gadget_periscope")


func show(delta: float) -> void:
	super(delta)
	var on := battle != null and not battle.over and me.playing() and me.under > 0.0 and me.team == 0
	_node.visible = on
	if on:
		_node.position = Vector3(me.at.x, -0.05, me.at.y)
		_node.rotation.y = actor._yaw
		_node.scale = Vector3.ONE * KitBits.pop(LONG - me.under, me.under)
	if battle and me.under > 0.0 and Engine.get_process_frames() % 6 == 0 and me.velocity.length_squared() > 1.0:
		effects.puff(Vector3(me.at.x, 0.05, me.at.y), Color("#f2f9ff"), 0.09, 1.8, 0.5)
