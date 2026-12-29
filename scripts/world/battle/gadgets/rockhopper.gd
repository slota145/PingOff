extends BattleGadget
## A big loudspeaker: BOOM, and everybody around flies away, snowballs too.

const TIME := 13.0
const WHEN := "near"
const SOUND: Array = ["drum_bass", -3.0, 0.9]
const CLIPS: Array[String] = ["cymbal"]
const COLOR := Color("#b79bff")
const RING := 4.2
const TRICK := "flap"
const WEAR: Array = ["gadget_speaker", 1.0, 0.75, 0.9]

var _loud := 0.0

func use(_to: Vector2) -> bool:
	swallow(me.at, 4.0)
	blast(me.at, 3.8, 0.7, 15.0)
	_loud = 0.8
	return true


func live(delta: float) -> void:
	_loud = maxf(0.0, _loud - delta)


func used() -> void:
	super()
	effects.ring(me.at, 3.2, Color("#ffffff"), 0.6)
	effects.ring(me.at, 2.2, Color("#ffd23c"), 0.75)
	sound("cymbal", -12.0)


func worn() -> float:
	return _loud


func picture_worn(node: Node3D, _delta: float) -> void:
	node.scale *= 1.0 + 0.12 * sin(_clock * 45.0)
