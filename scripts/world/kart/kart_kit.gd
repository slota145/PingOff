class_name KartKit
extends RefCounted
## Things of the kart race: assets/models/kart/<what>.glb (tools/blender/kart_things.py, kart_powers.py), painted with the colours of their points.

const FILE := "res://assets/models/kart/%s.glb"

static var _shadows: Dictionary[float, Mesh] = {}


static func model(what: String) -> Node3D:
	if ResourceLoader.exists(FILE % what):
		var node: Node3D = (load(FILE % what) as PackedScene).instantiate()
		FootballStadium.painted(node)
		return node
	push_warning("No kart model " + what)
	var spare := MeshInstance3D.new()
	spare.mesh = SlideTheme.common()["Heart"]
	return spare


## The same without shadows: for what floats or lies flat.
static func light(what: String) -> Node3D:
	var node := model(what)
	for part: GeometryInstance3D in node.find_children("*", "GeometryInstance3D", true, false) + ([node] if node is GeometryInstance3D else []):
		part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return node


static func shadow(radius: float) -> Mesh:
	if not _shadows.has(radius):
		_shadows[radius] = SlideTrack._shadow_mesh(radius)
	return _shadows[radius]
