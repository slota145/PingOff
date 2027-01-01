class_name Wear
extends RefCounted
## Clothes from eggs on any penguin. Models: assets/models/wear/<id>.glb (tools/blender/wear_head.py, wear_body.py). How they sit on heads and
## faces: wear_head.gd, on necks and backs: wear_body.gd.


## Can this penguin have it on? Some have a hat or a cape of their own that leaves no room.
static func fits(species: String, id: String) -> bool:
	return WearHead.fits(species, id) if _on_head(id) else WearBody.fits(species, id)


static func _on_head(id: String) -> bool:
	return slot(id) in ["face", "head"]


## Where a thing is worn; what is in no egg (the crown of a hero) sits on the head.
static func slot(id: String) -> String:
	return Catalog.THINGS[id].slot if Catalog.THINGS.has(id) else "head"


## Puts exactly these things on (and takes off the rest). The penguin must be in the scene already.
static func dress(who: Penguin, ids: Array) -> void:
	if not who.ready_to_dress():
		return  # a light penguin wears nothing
	for id: String in who.clothes.keys():
		if not id in ids:
			who.release(who.clothes[id])
			who.clothes[id].queue_free()
			who.clothes.erase(id)
	for id: String in ids:
		if who.clothes.has(id) or not fits(who.species, id):
			continue
		var cloth: Node3D = WearHead.put(who, id) if _on_head(id) else WearBody.put(who, id)
		who.clothes[id] = cloth
		who.adopt(cloth)


static func model(id: String) -> Node3D:
	return (load("res://assets/models/wear/%s.glb" % id) as PackedScene).instantiate()
