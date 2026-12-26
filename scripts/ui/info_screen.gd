class_name InfoScreen
extends Screen
## "What's new" over the main menu: shows docs/CHANGELOG.md (written in Polish).

signal closed


func _ready() -> void:
	var bbcode := MarkdownDoc.load_bbcode(Game.CHANGELOG_PATH)
	%Text.text = bbcode if not bbcode.is_empty() else tr("INFO_MISSING")
	%Back.pressed.connect(go_back)


func go_back() -> void:
	closed.emit()
	queue_free()
