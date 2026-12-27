extends Screen
## Main menu. The update bar appears only when there is something to say (and only in an exported game).

@onready var _bay: MenuBay = %Bay
@onready var _update_bar: Control = %UpdateBar
@onready var _update_note: Label = %UpdateNote
@onready var _update_button: Button = %UpdateButton
@onready var _update_progress: ProgressBar = %UpdateProgress

var _overlay: Screen


func _ready() -> void:
	Game.music.play("menu_song")
	%Play.pressed.connect(_on_play)
	%Options.pressed.connect(_open.bind(Game.OPTIONS))
	%Changelog.pressed.connect(_open.bind(Game.INFO))
	_update_button.pressed.connect(_on_update_pressed)
	Game.fetch.state_changed.connect(_on_update_state)
	_refresh()
	if Updater.enabled and Game.fetch.state == "idle":
		Game.fetch.check()


func _process(_delta: float) -> void:
	if Game.fetch.state in ["downloading", "waiting"]:
		_update_progress.value = Game.fetch.progress()
		if Game.fetch.state == "downloading" and Game.fetch.needed > 0:
			_update_note.text = tr("UPDATE_LEFT") % maxi(1, ceili(Game.fetch.left()))


## Android back button: closes the open window, then the game.
func go_back() -> void:
	if is_instance_valid(_overlay):
		_overlay.go_back()
	else:
		get_tree().quit()


func _on_play() -> void:
	Game.go(Game.ENCLOSURE)


func _open(path: String) -> void:
	_overlay = (load(path) as PackedScene).instantiate()
	_overlay.connect("closed", _on_overlay_closed)
	add_child(_overlay)
	%Ui.hide()


func _on_overlay_closed() -> void:
	_overlay = null
	%Ui.show()
	_refresh()


func _refresh() -> void:
	%Version.text = Game.version_label()
	_on_update_state(Game.fetch.state)


func _on_update_pressed() -> void:
	match Game.fetch.state:
		"available":
			Game.fetch.download()
		"ready":
			get_tree().quit()  # the new pack loads on the next start
		"need_full":
			OS.shell_open(Updater.APK_URL)
		"error":
			Game.fetch.check()


func _on_update_state(state: String) -> void:
	_update_bar.visible = Updater.enabled and state not in ["idle", "checking", "up_to_date"]
	_update_button.visible = state not in ["downloading", "waiting"]
	_update_progress.visible = state in ["downloading", "waiting"]
	match state:
		"available":
			_update_note.text = "UPDATE_AVAILABLE"
			_update_button.text = "UPDATE_DOWNLOAD"
		"downloading":
			_update_note.text = "UPDATE_DOWNLOADING"
		"waiting":
			_update_note.text = "UPDATE_WAITING"
		"ready":
			_update_note.text = "UPDATE_READY"
			_update_button.text = "UPDATE_CLOSE_GAME"
			Sounds.play(self, "success")
			_bay.kaniek.trick("hop")
		"need_full":
			_update_note.text = "UPDATE_NEED_FULL"
			_update_button.text = "UPDATE_GET_FULL"
		"error":
			_update_note.text = "UPDATE_ERROR"
			_update_button.text = "UPDATE_RETRY"
