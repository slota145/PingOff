class_name Sounds
extends RefCounted
## Plays the clips from assets/sounds (made by tools/sounds/make_sounds.py).

const FOLDER := "res://assets/sounds/%s.ogg"


static func play(parent: Node, clip: String, volume_db := 0.0, pitch := 1.0) -> void:
	var player := AudioStreamPlayer.new()
	player.stream = load(FOLDER % clip)
	player.volume_db = volume_db
	player.pitch_scale = pitch
	player.finished.connect(player.queue_free)
	parent.add_child(player)
	player.play()
