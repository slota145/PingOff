class_name FactoryWindow
extends Screen
## Any window of the factory: it closes and that is all.


func go_back() -> void:
	if not is_queued_for_deletion():
		Sounds.play(get_parent(), "click", -8.0)
		queue_free()
