extends BattleGadget
## A magnet: all the fish around come flying.

const TIME := 14.0
const SOUND: Array = ["gold_ting", -5.0, 0.9]
const COLOR := Color("#ffe14d")
const RING := 6.5
const WEAR: Array = ["kart/magnet", 1.75, 0.0, 0.75]
const WIDE := 9.0

var _pull := 0.0

func use(_to: Vector2) -> bool:
	var count := 0
	for one in battle.fishes:
		if one.lying() and one.at.distance_to(me.at) < WIDE:
			count += 1
			one.from = one.at
			one.at = battle.arena.keep(me.at + (one.at - me.at).limit_length(0.4), 0.4)
			one.age = 0.0
			one.fly = 0.5
			one.high = 1.0
			battle.fish_out.emit(one)
	if count == 0:
		return false
	_pull = 1.0
	return true


func good(_enemy: BattleFighter) -> bool:
	for one in battle.fishes:
		if one.lying() and one.at.distance_to(me.at) < WIDE * 0.8:
			return true
	return false


func live(delta: float) -> void:
	_pull = maxf(0.0, _pull - delta)


func worn() -> float:
	return _pull


func picture_worn(node: Node3D, _delta: float) -> void:
	node.rotation.z = 0.3 * sin(_clock * 18.0)
