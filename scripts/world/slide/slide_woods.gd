class_name SlideWoods
extends SlideTheme
## A climate with woods beside the track and white hills beyond the water (mountain, aurora): things keep away from each other.

## Taken places: x = s, y = u, z = radius.
var _taken: Array[Vector3] = []


## What the penguin has passed takes no place any more.
func _forget(from: float) -> void:
	_taken = _taken.filter(func(spot: Vector3) -> bool: return spot.x > from - 20.0)


func _free(s: float, u: float, room: float) -> bool:
	for spot in _taken:
		if Vector2(spot.x - s, spot.y - u).length() < spot.z + room:
			return false
	return true


func _near(node: MultiMeshInstance3D, far: float) -> void:
	if node:
		node.visibility_range_end = far


## Too thin for a shadow.
func _airy(node: GeometryInstance3D) -> void:
	if node:
		node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF


func _one(track: SlideTrack, thing: String, where: Transform3D, to: float) -> MeshInstance3D:
	var node := MeshInstance3D.new()
	node.mesh = mesh(thing)
	node.transform = where
	track.keep(node, to)
	return node


## Woods: groups of trees with a clearing between them, and a few stones.
func _woods(track: SlideTrack, from: float, to: float) -> void:
	var pines: Array[Transform3D] = []
	var small: Array[Transform3D] = []
	var stones: Array[Transform3D] = []
	for way: float in [-1.0, 1.0]:
		var s := maxf(from, -8.0) + track.random.randf_range(0.0, 6.0)
		while s < to:
			var middle := track.random.randf_range(7.4, 9.5)
			for i in track.random.randi_range(3, 5):
				var at := minf(s + track.random.randf_range(-4.5, 4.5), to)
				var u := way * (track.half_at(at) + clampf(middle + track.random.randf_range(-2.4, 2.6), 6.2, track.shore(at, way) - track.half_at(at) - 1.2))
				var size := track.random.randf_range(0.85, 1.6)
				if not _free(at, u, 0.9 * size):
					continue
				_taken.append(Vector3(at, u, 0.8 * size))
				var tree := track.beside(at, u, size)
				tree.basis = tree.basis.scaled(Vector3(1, track.random.randf_range(0.95, 1.25), 1))
				(pines if size > 1.0 else small).append(tree)
			if track.random.randf() < 0.55:
				var at := s + track.random.randf_range(5.0, 9.0)
				var u := way * (track.half_at(at) + track.random.randf_range(2.2, 5.0))
				if at < to and _free(at, u, 1.4):
					_taken.append(Vector3(at, u, 1.2))
					stones.append(track.beside(at, u, track.random.randf_range(0.5, 1.0)))
			s += track.random.randf_range(11.0, 19.0)
	track.plant(mesh("Pine"), pines, to + 8.0)
	track.plant(mesh("Smallpine"), small, to + 8.0)
	if has("Stones"):
		_near(track.plant(mesh("Stones"), stones, to + 8.0), 75.0)


## White hills with little woods beyond the water.
func _hills(track: SlideTrack, from: float, to: float) -> void:
	var all: Array[Transform3D] = []
	for way: float in [-1.0, 1.0]:
		var s := from + track.random.randf_range(0.0, 10.0)
		while s < to:
			var size := track.random.randf_range(0.9, 1.7)
			var at := Vector3(way * track.random.randf_range(32.0, 58.0), -1.0, -s)
			all.append(Transform3D(Basis(Vector3.UP, track.random.randf_range(-0.6, 0.6)).scaled(Vector3(size * 1.25, size * track.random.randf_range(0.8, 1.3), size)), at))
			s += track.random.randf_range(21.0, 34.0)
	_airy(track.plant(mesh("Hill"), all, to + 30.0))
