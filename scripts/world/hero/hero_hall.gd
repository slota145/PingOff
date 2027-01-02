class_name HeroHall
extends HeroCity
## Only a flat floor: for the robots that stand in the base.

const FLOOR := 0.21


func _block(_i: int, _j: int) -> void:
	pass


func _park() -> void:
	pass


func _bay() -> void:
	pass


func ground(_x: float, _z: float, _top: float) -> float:
	return FLOOR


func ray(_from: Vector3, _to: Vector3) -> Array:
	return []
