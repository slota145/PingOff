extends Furniture
## The sofa: soft seats that give way, and springs for whoever cannot sit still.

var _seats: Array[Node3D] = []
var _low: Array[float] = [0.0, 0.0]


func setup() -> void:
	_seats = [node("SeatL"), node("SeatR")]


func live(delta: float) -> void:
	for i in 2:
		var who := user_of(sits[i])
		var down := 1.0 if who and who.stance == "sit" else 0.0
		_low[i] = lerpf(_low[i], down, 1.0 - exp(-9.0 * delta))
		_seats[i].scale = Vector3(1.0 + 0.03 * _low[i], 1.0 - 0.22 * _low[i] + 0.02 * sin(time * 2.0) * _low[i], 1.0 + 0.02 * _low[i])


func arrive(who: Resident, _slot: Node3D) -> void:
	Sounds.play(self, "boing", -15.0, 0.7 * who.pitch)


func play() -> void:
	for pillow: String in ["PillowL", "PillowM", "PillowR"]:
		hop(node(pillow), randf_range(0.2, 0.45), randf_range(0.4, 0.6))
	Sounds.play(self, "boing", -10.0, 0.9)
	super()
	invite(true)  # there is room for two
