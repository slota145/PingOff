class_name WearHead
extends RefCounted
## TODO (helper): how clothes of this part sit on every penguin.


static func fits(_species: String, id: String) -> bool:
	return ResourceLoader.exists("res://assets/models/wear/%s.glb" % id)


## Puts the model on the penguin: returns the node, already a child of a part of the penguin.
static func put(who: Penguin, id: String) -> Node3D:
	var cloth := Wear.model(id)
	who.part("Head").add_child(cloth)
	return cloth
