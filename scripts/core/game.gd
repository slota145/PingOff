extends Node
## Game-wide state (autoload "Game"): settings, language, version.

signal quality_changed

const MAIN_MENU := "res://scenes/main_menu.tscn"
const ENCLOSURE := "res://scenes/enclosure.tscn"
const SLIDE := "res://scenes/slide.tscn"
const BATTLE := "res://scenes/battle.tscn"
const RACE := "res://scenes/race.tscn"
const FLOE := "res://scenes/floe.tscn"
const TRAIL := "res://scenes/trail.tscn"
const FOOTBALL := "res://scenes/football.tscn"
const KART := "res://scenes/kart.tscn"
const KART_BALLOONS := "res://scenes/kart_balloons.tscn"
const KART_SHOP := "res://scenes/kart_shop.tscn"
const SEA := "res://scenes/sea.tscn"
const FACTORY := "res://scenes/factory.tscn"
const FLOCK := "res://scenes/flock.tscn"
const SITE := "res://scenes/site.tscn"
const HUGS := "res://scenes/hugs.tscn"
const HERO := "res://scenes/hero.tscn"
const HERO_BASE := "res://scenes/hero_base.tscn"
const HOUSE := "res://scenes/house.tscn"
const OPTIONS := "res://scenes/options.tscn"
const INFO := "res://scenes/info_screen.tscn"

## Document shown in the "What's new" window (packed into exports, see export_presets.cfg).
const CHANGELOG_PATH := "res://docs/CHANGELOG.md"

## Languages in Options (code: name in that language, deliberately not translated).
const LANGUAGES := {"pl": "Polski", "en": "English"}
## Graphics quality presets (Options).
const QUALITY := {
	"low": {"shadows": false, "msaa": Viewport.MSAA_DISABLED},
	"medium": {"shadows": true, "msaa": Viewport.MSAA_DISABLED},
	"high": {"shadows": true, "msaa": Viewport.MSAA_4X},
}

var settings_path := "user://settings.cfg"
var settings := ConfigFile.new()
var _going := false
var music := Music.new()
var smooth := Smooth.new()
## New versions of the game (it goes on in every scene).
var fetch := UpdateFetch.new()


## To another scene, after everything of this moment is done: the back button of the phone comes while the tree is busy, and then it cannot be
## changed. A second wish in the same moment is ignored.
func go(scene: String) -> void:
	if _going:
		return
	_going = true
	(func() -> void:
		_going = false
		get_tree().change_scene_to_file(scene)).call_deferred()


func _ready() -> void:
	if Updater.pack_loaded:
		reload_translations()
		# the engine has taken the theme of the installed build
		get_tree().root.theme = ResourceLoader.load("res://ui/theme.tres", "", ResourceLoader.CACHE_MODE_REPLACE_DEEP) as Theme
	Ice.dress(get_tree().root.theme if get_tree().root.theme else ThemeDB.get_project_theme())
	add_child(music)
	add_child(smooth)
	add_child(fetch)
	load_settings()
	get_tree().node_added.connect(_on_node_added)


## Every button in the game clicks.
func _on_node_added(node: Node) -> void:
	if node is BaseButton:
		(node as BaseButton).pressed.connect(func() -> void: Sounds.play(self, "click", -6.0))


## Loads the translations again, from the downloaded update pack: the engine loads them at start, before the
## Updater mounts the pack, so texts added after the installed build would show as raw keys.
func reload_translations() -> void:
	var fresh: Array[Translation] = []
	for path: String in ProjectSettings.get_setting("internationalization/locale/translations", PackedStringArray()):
		var t := ResourceLoader.load(path, "", ResourceLoader.CACHE_MODE_REPLACE) as Translation
		if t:
			fresh.append(t)
	if fresh.is_empty():
		return
	TranslationServer.clear()
	for t in fresh:
		TranslationServer.add_translation(t)


## The newest heading of the changelog ("## 0.3.0 – ..."): unlike project.godot it comes with every update pack.
func version() -> String:
	for line in FileAccess.get_file_as_string(CHANGELOG_PATH).split("\n"):
		if line.begins_with("## "):
			return line.substr(3).get_slice(" ", 0)
	return "0.0.0"


## "Version 0.1.0 (build 42)" in the current language.
func version_label() -> String:
	if Updater.build > 0:
		return tr("VERSION_BUILD") % [version(), Updater.build]
	return tr("VERSION") % version()


func load_settings() -> void:
	settings = ConfigFile.new()
	settings.load(settings_path)  # a missing file just means defaults
	set_language(str(settings.get_value("game", "language", default_language())))
	set_quality(quality())
	Buzz.on = buzz()
	set_volume(volume())
	set_music_volume(music_volume())
	smooth.count(bool(settings.get_value("tests", "counter", false)))


func save_settings() -> void:
	settings.save(settings_path)


func language() -> String:
	return TranslationServer.get_locale().substr(0, 2)


func set_language(code: String) -> void:
	if not LANGUAGES.has(code):
		code = default_language()
	TranslationServer.set_locale(code)
	settings.set_value("game", "language", code)


## Polish, whatever the phone says: the game is made for a Polish player.
static func default_language() -> String:
	return "pl"


## How one aims in "the last one on the floe": help, auto or hand (FloeAim.WAYS).
func floe_aim() -> String:
	var how := str(settings.get_value("game", "floe_aim", FloeAim.WAYS[0]))
	return how if how in FloeAim.WAYS else FloeAim.WAYS[0]


func set_floe_aim(how: String) -> void:
	settings.set_value("game", "floe_aim", how if how in FloeAim.WAYS else FloeAim.WAYS[0])


## Do the karts follow bends a little by themselves?
func kart_help() -> bool:
	return bool(settings.get_value("game", "kart_help", false))


func set_kart_help(on: bool) -> void:
	settings.set_value("game", "kart_help", on)


## Does the phone tremble at hits (Buzz)?
func buzz() -> bool:
	return bool(settings.get_value("game", "buzz", true))


func set_buzz(on: bool) -> void:
	settings.set_value("game", "buzz", on)
	Buzz.on = on


func quality() -> String:
	var q := str(settings.get_value("graphics", "quality", default_quality()))
	return q if QUALITY.has(q) else default_quality()


func set_quality(q: String) -> void:
	settings.set_value("graphics", "quality", q if QUALITY.has(q) else default_quality())
	get_tree().root.msaa_3d = QUALITY[quality()]["msaa"]
	quality_changed.emit()


func shadows() -> bool:
	return QUALITY[quality()]["shadows"]


## Phones start with the light preset.
static func default_quality() -> String:
	return "low" if OS.has_feature("mobile") else "high"


## Loudness of the whole game, 0..1.
func volume() -> float:
	return clampf(float(settings.get_value("sound", "volume", 0.8)), 0.0, 1.0)


func set_volume(value: float) -> void:
	settings.set_value("sound", "volume", clampf(value, 0.0, 1.0))
	AudioServer.set_bus_volume_db(0, linear_to_db(maxf(volume(), 0.001)))
	AudioServer.set_bus_mute(0, volume() <= 0.0)


## Loudness of the music alone, 0..1.
func music_volume() -> float:
	return clampf(float(settings.get_value("sound", "music", 0.8)), 0.0, 1.0)


func set_music_volume(value: float) -> void:
	settings.set_value("sound", "music", clampf(value, 0.0, 1.0))
	music.set_loudness(music_volume())
