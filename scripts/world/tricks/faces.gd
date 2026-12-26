extends RefCounted
## Signature tricks of: adelie, chef, sleepy, rich, goofy.


## Fills the trick of this species; false = not one of this family. size = 1 for a penguin as tall as Kaniek.
static func make(m: PenguinMove, species: String, size: float, body: Vector3) -> bool:
	match species:
		_: return false
	return true
