class_name FloeImpBrain
extends FloeMatchBot
## Thinks for a small snowman of the king: waddles about, looks for a penguin and throws. It wants nothing that lies on the snow.


func _find(_game: FloeRound, _reach: float) -> Dictionary:
	return {}


func _cover(_game: FloeRound) -> Vector2:
	return Vector2.INF
