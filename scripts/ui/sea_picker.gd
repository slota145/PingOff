class_name SeaPicker
extends PenguinPicker
## The list of penguins for the crew: everybody shows what they do on board; who is on board already is darker.

var aboard: Array = []


func _decorate(on: Button, species: String) -> void:
	var job := Hud.picture_of(load("res://assets/ui/sea_%s.png" % SeaCrew.ICONS[SeaCrew.job(species)]), 46)
	job.size = Vector2.ONE * 46
	job.position = Vector2(CARD.x - 50, 2)
	on.add_child(job)
	if species in aboard and species != now:
		on.modulate = Color(0.75, 0.82, 0.92)
