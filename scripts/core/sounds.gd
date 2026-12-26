class_name Sounds
extends RefCounted
## Plays the clips from assets/sounds (made in PixelLab, see tools/sounds/convert.py).

const FOLDER := "res://assets/sounds/%s.ogg"


static func play(parent: Node, clip: String, volume_db := 0.0, pitch := 1.0) -> void:
	var player := AudioStreamPlayer.new()
	player.stream = load(FOLDER % clip)
	player.volume_db = volume_db
	player.pitch_scale = pitch
	player.finished.connect(player.queue_free)
	parent.add_child(player)
	player.play()


## An endless sound; the owner starts and stops it.
static func loop(parent: Node, clip: String, volume_db := 0.0) -> AudioStreamPlayer:
	var player := AudioStreamPlayer.new()
	var stream: AudioStreamOggVorbis = (load(FOLDER % clip) as AudioStreamOggVorbis).duplicate()
	stream.loop = true
	player.stream = stream
	player.volume_db = volume_db
	if clip in Music.TUNES:
		player.add_to_group(Music.TUNE_GROUP)
	parent.add_child(player)
	return player
