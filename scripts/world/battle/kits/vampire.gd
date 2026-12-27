extends BattleKit
## The vampire penguin: his throw and his star are in the tables. Here only the friendly lilac cloud that he is during the star; the bats
## flutter around it, as on the medal.

var _cloud: MeshInstance3D
var _size := 0.0
var _time := 0.0


func ready() -> void:
	var parts: Array[Array] = []
	for one: Array in [[0.0, 0.0, 0.0, 0.62], [-0.62, -0.10, 0.0, 0.44], [0.62, -0.10, 0.0, 0.44], [-0.32, 0.36, -0.08, 0.44], [0.34, 0.32, -0.08, 0.46], [0.02, 0.50, -0.12, 0.42], [-0.30, -0.26, 0.05, 0.42], [0.32, -0.26, 0.05, 0.42], [0.0, -0.10, -0.45, 0.48]]:
		parts.append([BattleMeshes._ball(one[3]), Vector3(one[0], one[1], one[2]), Vector3.ONE, Color("#cdb4f7")])
	for s: float in [-1.0, 1.0]:
		parts.append([BattleMeshes._ball(0.085), Vector3(0.20 * s, 0.12, 0.60), Vector3(0.85, 1.2, 0.5), Color("#3b2d5c")])
		parts.append([BattleMeshes._ball(0.030), Vector3(0.20 * s + 0.03, 0.16, 0.645), Vector3.ONE, Color("#ffffff")])
		parts.append([BattleMeshes._ball(0.09), Vector3(0.36 * s, -0.04, 0.54), Vector3(1.1, 0.7, 0.5), Color("#ff9fc0")])
	parts.append([BattleMeshes._ball(0.10), Vector3(0, -0.07, 0.62), Vector3(1.1, 0.75, 0.4), Color("#7a3358")])
	_cloud = piece(BattleMeshes.put_together(parts))


func show(delta: float) -> void:
	_time += delta
	var on := me.flying() and me.playing() and not battle.over
	_size = move_toward(_size, 1.0 if on else 0.0, delta * 6.0)
	_cloud.visible = _size > 0.02
	if _cloud.visible:
		_cloud.position = Vector3(me.at.x, 2.0 * smoothstep(0.0, 1.0, _size) + 0.10 * sin(_time * 5.0), me.at.y + 0.45)
		_cloud.basis = Basis(Vector3.RIGHT, -0.55) * Basis(Vector3.BACK, 0.08 * sin(_time * 4.0)) * Basis.from_scale(Vector3(1.1, 1.0, 1.0) * 1.05 * _size)
