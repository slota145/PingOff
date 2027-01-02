class_name Music
extends Node
## The music behind the scenes (a child of Game, so it goes on while the scenes change). It gets quieter when something in the world plays
## its own tune, and falls silent for an egg. The songs come from PixelLab as loops without a seam. No bus and no filter of its own on purpose:
## with them the thread of the sound crashed once in a test.

## Loudness of every song.
const SONGS: Dictionary[String, float] = {"menu_song": -15.0, "island_song": -20.0, "slide_song": -18.0, "race_song": -18.0, "floe_song": -19.0, "boss_song": -19.0, "football_song": -20.0, "kart_song": -20.0, "sea_song": -20.0, "factory_song": -21.0, "flock_song": -20.0, "hugs_song": -20.0, "hero_song": -20.0, "mech_song": -14.0, "base_song": -20.0, "foe_song": -18.0, "site_song": -21.0, "sea_battle_song": -18.0, "kraken_song": -17.0, "home_song": -22.0, "lobby_song": -19.0, "trail_song": -19.0, "battle_song": -17.0}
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
var _deep := false
var _quick := false
var _loud := 0.0


func _init() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS


## From now on this song; the last one fades away. The same song just goes on.
func play(what: String) -> void:
	hush = false
	under_water(false)
	hurry(false)
	song = what
	if what == "" or _players.has(what):
		return
	var player := Sounds.loop(self, what, SILENT)
	player.play()
	_players[what] = player


## Quieter for so many seconds: somebody plays an instrument.
func make_room(seconds: float) -> void:
	_room = maxf(_room, seconds)


## Deep and slow, as one hears it under water.
func under_water(on: bool) -> void:
	_deep = on


## A little quicker: the last lap.
func hurry(on: bool) -> void:
	_quick = on


## Loudness of the music alone, 0..1.
func set_loudness(value: float) -> void:
	_loud = linear_to_db(value) if value > 0.0 else SILENT * 2.0


## How loud this song wants to be now.
func goal(what: String) -> float:
	if what != song or hush or _loud <= SILENT:
		return SILENT
	return maxf(SILENT, float(SONGS[what]) + _loud - (14.0 if _room > 0.0 or _tune_near() else 0.0) - (5.0 if _deep else 0.0))


func _process(delta: float) -> void:
	_room -= delta
	for what: String in _players.keys():
		var player := _players[what]
		# up quickly from the silence, then gently
		player.volume_db = move_toward(player.volume_db, goal(what), delta * FADE)
		player.pitch_scale = move_toward(player.pitch_scale, 0.72 if _deep else 1.10 if _quick else 1.0, delta * 0.5)
		if what != song and player.volume_db <= SILENT:
			_players.erase(what)
			player.queue_free()


func _tune_near() -> bool:
	for tune: AudioStreamPlayer in get_tree().get_nodes_in_group(TUNE_GROUP):
		if tune.playing and tune.volume_db > -32.0:
			return true
	return false
