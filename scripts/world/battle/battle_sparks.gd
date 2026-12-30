class_name BattleSparks
extends FloeSparks
## The sparks a penguin has won with its level: they fly behind the player's snowballs, burst where these land, and in a big cloud with the superpower.
## The little pictures are the same as in the last one on the ice floe. In the lobby follow() is called by hand.

const BIG := 0.8

var battle: BattleRound
var _last: Dictionary[int, Vector3] = {}


func _process(delta: float) -> void:
	var camera := get_viewport().get_camera_3d()
	if smoke == "" or camera == null:
		return
	if battle:
		var now: Dictionary[int, Vector3] = {}
		for shot in battle.shots:
			if shot.alive and shot.owner.index == 0 and not shot.soft:
				var at := Vector3(shot.at.x, shot.height, shot.at.y)
				now[shot.born] = at
				follow(shot.born, at)
		for born in _last:
			if not now.has(born):
				_left_at.erase(born)
				burst(_last[born], 5, 0.7)
		_last = now
	_show_bits(camera.global_position, delta)


func follow(id: int, at: Vector3) -> void:
	if not _left_at.has(id):
		_left_at[id] = at
		return
	var way := at - _left_at[id]
	for i in mini(6, int(way.length() / 0.42)):
		_left_at[id] += way.normalized() * 0.42
		_leave(_left_at[id] + Vector3(randf_range(-0.1, 0.1), randf_range(-0.1, 0.1), randf_range(-0.1, 0.1)), way.normalized() * 0.5, randf_range(0.4, 0.7), BIG)


func forget(id: int) -> void:
	_left_at.erase(id)


func burst(at: Vector3, count: int, big := 1.0) -> void:
	for i in count:
		var side := Vector2.from_angle(randf() * TAU)
		var way := Vector3(side.x, randf_range(0.0, 0.9), side.y)
		_leave(at + Vector3(side.x, 0, side.y) * 0.5 * big, way.normalized() * randf_range(2.4, 5.2) * big, randf_range(0.6, 1.1), BIG)
