class_name OptionsScreen
extends Screen
## Options over the main menu: language, graphics quality, volume and updates.

signal closed
## The way to the title screen; only the bay shows it.
signal menu_pressed

## For the author's tests: so many taps on the version number open a field for the secret word.
const SECRET_TAPS := 5
const SECRET := "rynna"
## This word switches the counter of pictures a second on and off (smooth.gd).
const COUNTER := "klatki"

## Set before it is opened.
var menu := false
var _taps := 0
var _secret: LineEdit

@onready var _language: OptionButton = %Language
@onready var _quality: OptionButton = %Quality
@onready var _aim: OptionButton = %FloeAim
@onready var _buzz: OptionButton = %Buzz
@onready var _kart: OptionButton = %KartHelp
@onready var _volume: HSlider = %Volume
@onready var _music: HSlider = %Music
@onready var _update_note: Label = %UpdateNote
@onready var _check: Button = %CheckUpdates
@onready var _version: Label = %Version


func _ready() -> void:
	(%Box as Control).reparent(make_window("MENU_OPTIONS"), false)
	%Menu.visible = menu
	%Menu.pressed.connect(func() -> void:
		Game.save_settings()
		menu_pressed.emit())
	for code: String in Game.LANGUAGES:
		_language.add_item(Game.LANGUAGES[code])
		_language.set_item_metadata(-1, code)
		if code == Game.language():
			_language.select(_language.item_count - 1)
	_language.item_selected.connect(_on_language_selected)
	for preset: String in Game.QUALITY:
		_quality.add_item("QUALITY_" + preset.to_upper())
		_quality.set_item_metadata(-1, preset)
		if preset == Game.quality():
			_quality.select(_quality.item_count - 1)
	_quality.item_selected.connect(_on_quality_selected)
	for how in FloeAim.WAYS:
		_aim.add_item("AIM_" + how.to_upper())
		_aim.set_item_metadata(-1, how)
		if how == Game.floe_aim():
			_aim.select(_aim.item_count - 1)
	_aim.item_selected.connect(func(index: int) -> void:
		Game.set_floe_aim(_aim.get_item_metadata(index))
		Game.save_settings())
	for how: String in ["YES", "NO"]:
		_buzz.add_item(how)
		_kart.add_item(how)
	_kart.select(0 if Game.kart_help() else 1)
	_kart.item_selected.connect(func(index: int) -> void:
		Game.set_kart_help(index == 0)
		Game.save_settings())
	_buzz.select(0 if Game.buzz() else 1)
	_buzz.item_selected.connect(func(index: int) -> void:
		Game.set_buzz(index == 0)
		Game.save_settings()
		Buzz.go(60))
	_volume.value = Game.volume()
	_volume.value_changed.connect(Game.set_volume)
	_volume.drag_ended.connect(_on_volume_drag_ended)
	_music.value = Game.music_volume()
	_music.value_changed.connect(Game.set_music_volume)
	_check.pressed.connect(Game.fetch.check)
	_version.mouse_filter = Control.MOUSE_FILTER_STOP
	_version.custom_minimum_size.y = 56
	_version.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	_version.gui_input.connect(_on_version_input)
	Game.fetch.state_changed.connect(_refresh.unbind(1))
	_refresh()


func go_back() -> void:
	Game.save_settings()  # the volume may have been changed with keys
	closed.emit()
	queue_free()


func _on_language_selected(index: int) -> void:
	Game.set_language(_language.get_item_metadata(index))
	Game.save_settings()
	_refresh()


func _on_quality_selected(index: int) -> void:
	Game.set_quality(_quality.get_item_metadata(index))
	Game.save_settings()


## A click to hear how loud it is now.
func _on_volume_drag_ended(_changed: bool) -> void:
	Sounds.play(Game, "click", -6.0)


func _on_version_input(event: InputEvent) -> void:
	var tap := event as InputEventMouseButton
	if tap == null or not tap.pressed or tap.button_index != MOUSE_BUTTON_LEFT or is_instance_valid(_secret):
		return
	_taps += 1
	if _taps < SECRET_TAPS:
		return
	_taps = 0
	_secret = LineEdit.new()
	_secret.name = "Secret"
	_secret.max_length = 12
	_secret.alignment = HORIZONTAL_ALIGNMENT_CENTER
	_secret.custom_minimum_size = Vector2(360, 84)
	add_child(_secret)
	_secret.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP)  # above the keyboard of the phone
	_secret.offset_top = 16
	_secret.offset_bottom = 100
	_secret.text_changed.connect(_on_secret_changed)
	_secret.grab_focus()


## No need to confirm: the right word works at once.
func _on_secret_changed(text: String) -> void:
	var word := text.strip_edges().to_lower()
	if word != SECRET and word != COUNTER:
		return
	_secret.release_focus()
	_secret.queue_free()
	_secret = null
	if word == COUNTER:
		Game.smooth.count(not Game.smooth.counts())
		Game.settings.set_value("tests", "counter", Game.smooth.counts())
		Game.save_settings()
		return
	Save.open_everything()
	Sounds.play(Game, "fanfare", -6.0)
	if menu:  # the bay as it is now, with everything in it
		Game.go(Game.ENCLOSURE)


func _refresh() -> void:
	_version.text = Game.version_label()
	_check.disabled = not Updater.enabled or Game.fetch.state in ["checking", "downloading", "waiting", "ready"]
	if not Updater.enabled:
		_update_note.text = tr("UPDATE_ONLY_EXPORTED")
		return
	match Game.fetch.state:
		"checking":
			_update_note.text = tr("UPDATE_CHECKING")
		"up_to_date":
			_update_note.text = tr("UPDATE_UP_TO_DATE")
		"available", "downloading", "waiting", "ready", "need_full":
			_update_note.text = tr("UPDATE_SEE_MENU")
		"error":
			_update_note.text = tr("UPDATE_ERROR")
		_:
			_update_note.text = ""
