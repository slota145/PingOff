class_name Music
extends Node
## The music behind the scenes (a child of Game, so it goes on while the scenes change). It gets quieter when something in the world plays
## its own tune, and falls silent for an egg. The songs come from PixelLab as loops without a seam.

const BUS := &"Music"
## Loudness of every song.
const SONGS: Dictionary[String, float] = {"menu_song": -15.0, "island_song": -20.0, "slide_song": -18.0, "home_song": -22.0, "lobby_song": -19.0, "battle_song": -17.0}
## Sounds in the world that are music themselves.
const TUNES: Array[String] = ["radio", "carousel", "band", "ukulele"]
const TUNE_GROUP := &"tunes"
const SILENT := -60.0
const FADE := 45.0

## Set by the scene: nothing but the show.
var hush := false
var song := ""
var _room := 0.0
var _players: Dictionary[String, AudioStreamPlayer] = {}
var _muffle := AudioEffectLowPassFilter.new()


func _init() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	if AudioServer.get_bus_index(BUS) < 0:
		AudioServer.add_bus()
		AudioServer.set_bus_name(AudioServer.bus_count - 1, BUS)
	_muffle.cutoff_hz = 700.0
	var bus := AudioServer.get_bus_index(BUS)
	AudioServer.add_bus_effect(bus, _muffle)
	AudioServer.set_bus_effect_enabled(bus, 0, false)


## From now on this song; the last one fades away. The same song just goes on.
func play(what: String) -> void:
	hush = false
	under_water(false)
	song = what
	if what == "" or _players.has(what):
		return
	var player := Sounds.loop(self, what, SILENT)
	player.bus = BUS
	player.play()
	_players[what] = player


## Quieter for so many seconds: somebody plays an instrument.
func make_room(seconds: float) -> void:
	_room = maxf(_room, seconds)


func under_water(on: bool) -> void:
	AudioServer.set_bus_effect_enabled(AudioServer.get_bus_index(BUS), 0, on)


## Loudness of the music alone, 0..1.
static func set_loudness(value: float) -> void:
	var bus := AudioServer.get_bus_index(BUS)
	AudioServer.set_bus_volume_db(bus, linear_to_db(maxf(value, 0.001)))
	AudioServer.set_bus_mute(bus, value <= 0.0)


func _process(delta: float) -> void:
	_room -= delta
	for what: String in _players.keys():
		var player := _players[what]
		var goal := SILENT
		if what == song and not hush:
			goal = SONGS[what] - (14.0 if _room > 0.0 or _tune_near() else 0.0)
		# up quickly from the silence, then gently
		player.volume_db = move_toward(player.volume_db, goal, delta * FADE)
		if what != song and player.volume_db <= SILENT:
			_players.erase(what)
			player.queue_free()


func _tune_near() -> bool:
	for tune: AudioStreamPlayer in get_tree().get_nodes_in_group(TUNE_GROUP):
		if tune.playing and tune.volume_db > -32.0:
			return true
	return false
