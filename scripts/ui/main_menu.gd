extends Screen
## Main menu. The update bar appears only when there is something to say (and only in an exported game).

@onready var _bay: MenuBay = %Bay
@onready var _bubble: Control = %Bubble
@onready var _update_bar: Control = %UpdateBar
@onready var _update_note: Label = %UpdateNote
@onready var _update_button: Button = %UpdateButton
@onready var _update_progress: ProgressBar = %UpdateProgress

var _overlay: Screen
var _bubble_time := 0.0


func _ready() -> void:
	%Play.pressed.connect(_on_play)
	%Options.pressed.connect(_open.bind(Game.OPTIONS))
	%Changelog.pressed.connect(_open.bind(Game.INFO))
	_update_button.pressed.connect(_on_update_pressed)
	Updater.state_changed.connect(_on_update_state)
	_bubble.hide()
	_refresh()
	if Updater.enabled and Updater.state == "idle":
		Updater.check()


func _process(delta: float) -> void:
	_bubble_time -= delta
	if _bubble.visible and _bubble_time <= 0.0:
		_bubble.hide()
	if Updater.state == "downloading":
		_update_progress.value = Updater.progress()


## Android back button: closes the open window, then the game.
func go_back() -> void:
	if is_instance_valid(_overlay):
		_overlay.go_back()
	else:
		get_tree().quit()


## No enclosure yet: Kaniek explains himself.
func _on_play() -> void:
	_bay.kaniek.trick("wobble")
	_bay.kaniek.quack()
	_bubble_time = 5.0
	_bubble.show()
	_bubble.pivot_offset = _bubble.size * Vector2(0.7, 1.0)
	_bubble.scale = Vector2(0.4, 0.4)
	create_tween().tween_property(_bubble, "scale", Vector2.ONE, 0.45).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)


func _open(path: String) -> void:
	_bubble.hide()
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
	_on_update_state(Updater.state)


func _on_update_pressed() -> void:
	match Updater.state:
		"available":
			Updater.download()
		"ready":
			get_tree().quit()  # the new pack loads on the next start
		"need_full":
			OS.shell_open(Updater.APK_URL)
		"error":
			Updater.check()


func _on_update_state(state: String) -> void:
	_update_bar.visible = Updater.enabled and state not in ["idle", "checking", "up_to_date"]
	_update_button.visible = state != "downloading"
	_update_progress.visible = state == "downloading"
	match state:
		"available":
			_update_note.text = "UPDATE_AVAILABLE"
			_update_button.text = "UPDATE_DOWNLOAD"
		"downloading":
			_update_note.text = "UPDATE_DOWNLOADING"
		"ready":
			_update_note.text = "UPDATE_READY"
			_update_button.text = "UPDATE_CLOSE_GAME"
			Sounds.play(self, "ready")
			_bay.kaniek.trick("hop")
		"need_full":
			_update_note.text = "UPDATE_NEED_FULL"
			_update_button.text = "UPDATE_GET_FULL"
		"error":
			_update_note.text = "UPDATE_ERROR"
			_update_button.text = "UPDATE_RETRY"
