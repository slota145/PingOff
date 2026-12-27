class_name PenguinRig
extends RefCounted
## One model of a penguin with its moving parts sorted out: the full one, or its light twin (tools/blender/light.py) for many penguins
## at once, seen from about 6 m and farther. Both have the same names, places and turns, so penguin.gd moves either of them.

const FULL := "res://assets/models/penguin_%s.glb"
const LIGHT := "res://assets/models/light/penguin_%s.glb"
const SIDES: Array[String] = ["L", "R"]
const PARTS: Array[String] = ["Body", "Head", "EyeL", "EyeR", "HappyL", "HappyR", "Jaw", "WingL", "WingR", "FootL", "FootR"]
## Parts on which things may hang (clothes, something to hold).
const HOOKS: Array[String] = ["Body", "Head", "Jaw", "WingL", "WingR", "FootL", "FootR"]

## The materials all light penguins share: solid (see the shader) and glass.
static var _looks: Array[Material] = []

var model: Node3D
var parts: Dictionary[String, Node3D] = {}
var wing: Array[Node3D] = []
var foot: Array[Node3D] = []
var eye: Array[Node3D] = []
var happy: Array[Node3D] = []
var eye_rest: Array[Transform3D] = []
var happy_rest: Array[Transform3D] = []
var sways: Array[PenguinSway] = []
var spins: Array[Node3D] = []
var flames: Array[Node3D] = []
var flaps: Array[Node3D] = []
var flap_rest: Array[Basis] = []
var holds: Array[Node3D] = []
var hold_rest: Array[Basis] = []
var props: Array[Node3D] = []
var prop_states := PackedStringArray()

## A ghost: its own parts are not drawn, only what others have hung on them.
var _ghost := false
var _layers: Dictionary[MeshInstance3D, int] = {}


static func has_light(species: String) -> bool:
	return ResourceLoader.exists(LIGHT % species)


func _init(species: String, light: bool) -> void:
	model = (load((LIGHT if light else FULL) % species) as PackedScene).instantiate()
	if light:
		_paint(model)
	for part in PARTS:
		parts[part] = model.find_child(part, true, false) as Node3D
	for side in SIDES:
		wing.append(parts["Wing" + side])
		foot.append(parts["Foot" + side])
		eye.append(parts["Eye" + side])
		happy.append(parts["Happy" + side])
		eye_rest.append(eye[-1].transform)
		happy_rest.append(happy[-1].transform)
	for node: Node3D in model.find_children("Sway*", "Node3D", true, false):
		sways.append(PenguinSway.new(node))
	for node: Node3D in model.find_children("Spin*", "Node3D", true, false):
		spins.append(node)
	for node: Node3D in model.find_children("Flame*", "Node3D", true, false):
		flames.append(node)
	for node: Node3D in model.find_children("*Prop*", "Node3D", true, false):
		var states := node.name.get_slice("Prop", 1).left(6)
		if states.is_valid_int() or states[0].is_valid_int():
			props.append(node)
			prop_states.append(states)
			node.scale = Vector3.ONE  # tiny in the bare model
	for node: Node3D in model.find_children("Flap*", "Node3D", true, false):
		flaps.append(node)
		flap_rest.append(node.basis)
	for node: Node3D in model.find_children("Hold*", "Node3D", true, false):
		holds.append(node)
		hold_rest.append(node.basis)


## Gives the meshes of a light model the shared materials (once: the meshes are shared too).
static func _paint(light: Node3D) -> void:
	if _looks.is_empty():
		for shader: String in ["penguin_light", "penguin_light_glass"]:
			var look := ShaderMaterial.new()
			look.shader = load("res://scripts/world/%s.gdshader" % shader)
			_looks.append(look)
	for node: MeshInstance3D in light.find_children("*", "MeshInstance3D", true, false):
		for i in node.mesh.get_surface_count():
			var was := node.mesh.surface_get_material(i)
			if not was in _looks and not (was and was.resource_name == "picture"):  # (a checked shirt keeps its own)
				node.mesh.surface_set_material(i, _looks[1 if was and was.resource_name == "glass" else 0])


## The swinging goes on where the other model has stopped.
func take_over(other: PenguinRig) -> void:
	for sway in sways:
		for before in other.sways:
			if before.node.name == sway.node.name:
				sway.take_over(before)


# --- the full model while the light one is seen: it may still carry clothes ---

## Is this node a part of the model, not something hung on it by others?
func owns(node: Node) -> bool:
	return node.owner == model


## What others have hung on the parts.
func carries() -> bool:
	for hook in HOOKS:
		for child in parts[hook].get_children():
			if not owns(child):
				return true
	return false


## How many things hang on the parts (to notice a change cheaply).
func count() -> int:
	var out := 0
	for hook in HOOKS:
		out += parts[hook].get_child_count()
	return out


## Draws only what others have hung on it; with nothing there it is simply hidden.
func ghost(on: bool) -> void:
	model.visible = not on or carries()
	if on == _ghost:
		return
	_ghost = on
	if on:
		_layers.clear()
		for node: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
			if owns(node):
				_layers[node] = node.layers
				node.layers = 0
	else:
		for node: Variant in _layers:
			if is_instance_valid(node):
				(node as MeshInstance3D).layers = _layers[node]
		_layers.clear()


## The clothes of this model hide something of its own (a hat, a scarf) that is melted into the light one.
func bared() -> bool:
	for hook: String in ["Body", "Head"]:
		var node := parts[hook] as MeshInstance3D
		var own := node.get_meta("own", node.mesh) as Mesh
		if own == node.mesh:
			continue
		var left: Array[String] = []
		for i in node.mesh.get_surface_count():
			left.append(_name_of(node.mesh, i))
		for i in own.get_surface_count():
			if not _name_of(own, i) in left and not _name_of(own, i).begins_with("tuft"):
				return true
	for sway in sways:
		if owns(sway.node) and not sway.node.visible:
			return true
	return false


func _name_of(mesh: Mesh, surface: int) -> String:
	var look := mesh.surface_get_material(surface)
	return look.resource_name.get_slice("#", 0) if look else ""
