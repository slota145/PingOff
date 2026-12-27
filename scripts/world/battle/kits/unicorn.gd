extends BattleKit
## The unicorn penguin: her throw and her star are in the tables. Here only the ring of rainbow stars that flies around her during the star,
## as on the medal.

const COLORS: Array[Color] = [Color("#ff8fb8"), Color("#ffb067"), Color("#ffe066"), Color("#8be39a"), Color("#7fd0ff"), Color("#8fa6ff"), Color("#c59bff"), Color("#ff9fe0")]
const LONG := 1.9

var _stars: Array[MeshInstance3D] = []
var _age := 9.0
var _was := false


func ready() -> void:
	var mesh := BattleMeshes.star_shape(0.36, 0.12)
	for color in COLORS:
		var look := BattleMeshes.paint(true).duplicate() as StandardMaterial3D
		look.albedo_color = color
		_stars.append(piece(mesh, look))


func show(delta: float) -> void:
	var up := me.leap > 0.0
	if up and not _was:
		_age = 0.0
	_was = up
	_age += delta
	var on := _age < LONG and me.playing() and not battle.over
	for i in _stars.size():
		var star := _stars[i]
		star.visible = on
		if not on:
			continue
		var turn := i * TAU / _stars.size() + _age * 3.4
		var wide := 1.35 * smoothstep(0.0, 0.3, _age) + 1.6 * smoothstep(LONG - 0.5, LONG, _age)
		star.position = actor.position + actor.penguin.position + Vector3(cos(turn) * wide, 0.75 + 0.25 * sin(turn + 0.8), sin(turn) * wide)
		star.basis = Basis(Vector3.RIGHT, -0.7) * Basis(Vector3.BACK, 0.4 * sin(_age * 6.0 + i)) * Basis.from_scale(Vector3.ONE * maxf(0.01, smoothstep(0.0, 0.25, _age) * (1.0 - smoothstep(LONG - 0.35, LONG, _age))))
