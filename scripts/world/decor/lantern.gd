extends DecorPiece
## A snow lantern: the candle flickers; after a tap it shines warm and sparks rise from it.

var _flame: Node3D
var _halo: StandardMaterial3D
var _shine := 0.0
var _next := 0.0


func setup() -> void:
	wide = 0.5
	tall = 1.25
	feet = [Vector3(0, 0, 0.36)]
	_flame = node("Flame")
	_halo = (halo(Vector3(0, 0.48, 0.1), 2.0, Color("#ffb84d"), model).mesh as QuadMesh).material as StandardMaterial3D


func live(delta: float) -> void:
	_shine = maxf(0.0, _shine - delta)
	var warm := smoothstep(0.0, 1.0, _shine)
	var flicker := sin(time * 9.0) * 0.5 + sin(time * 15.3) * 0.5
	_flame.scale = Vector3(1.0 - 0.06 * flicker, 1.0 + 0.12 * flicker + 0.35 * warm, 1.0)
	_flame.rotation.z = sin(time * 5.1) * 0.08
	_halo.albedo_color.a = 0.20 + 0.02 * flicker + 0.45 * warm
	if _shine > 0.0:
		_next -= delta
		if _next <= 0.0:
			_next = 0.28
			Puff.burst(decor, home + Vector3(0, 0.75, 0.25), 5, 35.0, 1.1, [Color("#ffb52e"), Color("#ffd76a"), Color("#ff8f3a")].pick_random(), 0.035, 2.0, Vector3.UP, 0.25)


func play() -> void:
	_shine = 3.6
	_next = 0.0
	Sounds.play(self, "power", -12.0, 0.8)
	cheer(2, ["admire", "wave"], 7.5)


func visit() -> void:
	_shine = 1.6
