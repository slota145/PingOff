extends Furniture
## The doll house: somebody very small lives there.

var _lamps: Array[Node3D] = []
var _halos: Array[MeshInstance3D] = []
var _flag: Node3D
var _doll: Node3D
var _home: Transform3D
var _walk: Tween
var _party := 0.0
var _peek := 3.0


func setup() -> void:
	stay = Vector2(5.0, 8.0)
	_flag = node("Flag")
	_doll = node("Doll")
	_home = _doll.transform
	for i in 2:
		_lamps.append(node("Lamp%d" % i))
		_halos.append(halo(Vector3.ZERO, 0.55, Color(1.0, 0.86, 0.45, 0.45), _lamps[i]))


func live(delta: float) -> void:
	_flag.rotation.y = 0.25 * sin(time * 1.7) + 0.10 * sin(time * 4.3)
	for i in 2:
		var bright := 1.0 + 0.06 * sin(time * 9.0 + i * 2.0)
		if time < _party:
			bright = 1.5 if int(time * 6.0) % 2 == i else 0.35
		_halos[i].scale = Vector3.ONE * bright
	if not _out():  # looks out now and then
		_peek -= delta
		if _peek < -1.4:
			_peek = randf_range(2.5, 5.0)
		_doll.transform = _home.translated_local(Vector3(0, 0, 0.10 * smoothstep(0.0, 0.3, minf(-_peek, _peek + 1.4)))) if _peek < 0.0 else _home


func _out() -> bool:
	return _walk != null and _walk.is_valid()


## Out of the tunnel, a bow, a turn, and home again.
func _go_out() -> void:
	if _out():
		return
	_doll.transform = _home
	var way := _home.basis.z
	_walk = _doll.create_tween()
	var at := _home.origin
	for i in 3:
		var to := at + way * 0.17
		_walk.tween_property(_doll, "position", at.lerp(to, 0.5) + Vector3(0, 0.09, 0), 0.10).set_ease(Tween.EASE_OUT)
		_walk.tween_property(_doll, "position", to, 0.10).set_ease(Tween.EASE_IN)
		at = to
	_walk.tween_callback(func() -> void:
		Sounds.play(self, "quack_1", -9.0, 2.1)
		twinkle(at + Vector3(0, 0.4, 0), 0.12))
	_walk.tween_property(_doll, "scale", Vector3(1.8, 1.5, 1.8), 0.15).set_trans(Tween.TRANS_BACK)
	_walk.tween_property(_doll, "scale", Vector3(1.6, 1.6, 1.6), 0.15)
	_walk.tween_property(_doll, "position", at + Vector3(0, 0.30, 0), 0.20).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_QUAD)
	_walk.parallel().tween_property(_doll, "rotation:y", _doll.rotation.y + TAU, 0.42)
	_walk.tween_property(_doll, "position", at, 0.20).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD)
	_walk.tween_interval(0.7)
	_walk.tween_property(_doll, "scale", Vector3.ONE, 0.2)
	_walk.tween_property(_doll, "position", _home.origin, 0.5)


func arrive(who: Resident, _slot: Node3D) -> void:
	who.trick("admire")
	_go_out()


func at_work(who: Resident, _slot: Node3D, t: float, delta: float) -> void:
	who.lean.x = 0.16 * smoothstep(1.4, 2.0, t)  # looks in
	if fmod(t, 2.9) < delta and t > 1.0:
		who.trick("wave")
		_go_out()


func leave(who: Resident, _slot: Node3D) -> void:
	who.lean = Vector2.ZERO


func play() -> void:
	_party = time + 2.4
	_go_out()
	Sounds.play(self, "crystal", -10.0, 1.4)
	hop(_flag, 0.12)
	super()
