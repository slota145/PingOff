extends Furniture
## The round rug is a flying carpet, as long as nothing stands on it.

const HIGH := 0.75
const LONG := 5.0

var _fly := 0.0
var _wave := 0.0


func setup() -> void:
	stay = Vector2(6.0, 9.0)


func live(delta: float) -> void:
	_wave = move_toward(_wave, 0.0, delta * 1.3)
	_fly = move_toward(_fly, 0.0, delta)
	var up := smoothstep(0.0, 1.1, minf(_fly, LONG - _fly)) if _fly > 0.0 else 0.0
	model.position.y = up * (HIGH + 0.10 * sin(time * 2.2)) + 0.05 * _wave * absf(sin(time * 13.0))
	model.rotation = Vector3(0.10 * up * sin(time * 1.7), 0.35 * up * sin(time * 0.9), 0.10 * up * cos(time * 2.0))


func arrive(_who: Resident, slot: Node3D) -> void:
	puff(slot.position + Vector3(0, 0.1, 0), 12, Color("#fff4dc"), 0.045, 1.6, -3.0)


func at_work(who: Resident, _slot: Node3D, t: float, _delta: float) -> void:
	who.eyes = "happy"
	who.wings = 0.7 * absf(sin(time * 5.0)) if _fly > 0.6 and _fly < LONG - 0.6 and who.stance == "sit" else 0.0
	if who.stance == "lie" and _fly <= 0.0:  # rolls from side to side
		who.rotate_object_local(Vector3.FORWARD, 0.22 * sin(t * 2.4) * minf(1.0, maxf(0.0, t - 0.7)))


func leave(who: Resident, _slot: Node3D) -> void:
	who.wings = 0.0


## Nothing stands on it and nobody just walks across.
func _free() -> bool:
	for other in house.pieces:
		if other == id or Catalog.FURNITURE[other].on != "floor":
			continue
		var there := house.pieces[other]
		if Vector2(there.position.x - position.x, there.position.z - position.z).length() < 1.5 + there.box.size.length() * 0.35:
			return false
	for who in house.residents:
		if who.visible and who.toy != id and who.position.y < 0.5 and Vector2(who.position.x - position.x, who.position.z - position.z).length() < 1.8:
			return false
	return true


func play() -> void:
	puff(Vector3(0, 0.1, 0), 26, Color("#fff4dc"), 0.05, 2.6, -3.5)
	if not house.furnish.active and _fly <= 0.0 and not guests().is_empty() and _free():
		_fly = LONG
		Sounds.play(self, "glide", -9.0, 1.1)
		Sounds.play(self, "crystal", -12.0, 1.3)
		for i in 8:
			twinkle(Vector3(1.5 * cos(i * TAU / 8), 0.3, 1.5 * sin(i * TAU / 8)), 0.22)
	else:
		_wave = 1.0
		Sounds.play(self, "brush", -10.0, 1.2)
	super()
	invite(true)
	invite(true)  # there is room for three
