extends "res://tests/test_base.gd"
## Project skeleton: phone settings, autoloads, export, translations.

const LOCALES := ["pl", "en"]


func run() -> void:
	check(ProjectSettings.get_setting("display/window/handheld/orientation") == DisplayServer.SCREEN_SENSOR_LANDSCAPE,
		"phone held horizontally")
	check(ProjectSettings.get_setting("application/config/quit_on_go_back") == false, "Android back button does not quit at once")
	var autoloads: Array = []
	for prop in ProjectSettings.get_property_list():
		if str(prop.name).begins_with("autoload/"):
			autoloads.append(str(prop.name).trim_prefix("autoload/"))
	check(not autoloads.is_empty() and autoloads[0] == "Updater", "Updater is the first autoload")

	var presets := ConfigFile.new()
	check(presets.load("res://export_presets.cfg") == OK, "export_presets.cfg readable")
	check(presets.get_value("preset.0", "platform") == "Android", "Android preset")
	for file: String in ["build_info.json", game.CHANGELOG_PATH.trim_prefix("res://")]:
		check(str(presets.get_value("preset.0", "include_filter")).contains(file), "export packs %s" % file)
	check(RegEx.create_from_string("^\\d+\\.\\d+\\.\\d+$").search(game.version()) != null, "the version comes from the changelog (%s)" % game.version())
	check(presets.get_value("preset.0.options", "version/name") == str(ProjectSettings.get_setting("application/config/version")),
		"Android version name matches the project version")
	check(presets.get_value("preset.0.options", "permissions/internet") == true, "Android may use the internet")
	_check_translations()


## Every key has every language; every key used in scenes and scripts exists.
func _check_translations() -> void:
	var rows := FileAccess.open("res://translations/strings.csv", FileAccess.READ)
	check(Array(rows.get_csv_line()) == ["keys"] + LOCALES, "translation columns")
	var keys := {}
	var complete := true
	while not rows.eof_reached():
		var line := rows.get_csv_line()
		if line.size() < 2:
			continue
		keys[line[0]] = true
		complete = complete and line.size() == 3 and not "" in Array(line)
	check(complete, "every key translated to every language")
	var pattern := RegEx.create_from_string("\"((?:GAME|MENU|OPTIONS|QUALITY|UPDATE|VERSION|INFO|BACK)(?:_[A-Z_]+)?)\"")
	var missing := {}
	for path: String in _files("res://scenes", "tscn") + _files("res://scripts", "gd"):
		for m in pattern.search_all(FileAccess.get_file_as_string(path)):
			if not keys.has(m.get_string(1)) and not m.get_string(1).ends_with("_"):
				missing[m.get_string(1)] = path
	check(missing.is_empty(), "keys used in the game exist in the translations %s" % str(missing))
	# after an update pack is mounted the translations are loaded again (texts newer than the install)
	game.reload_translations()
	for locale: String in LOCALES:
		TranslationServer.set_locale(locale)
		check(tr("MENU_PLAY") != "MENU_PLAY", "translations load again from the pack: %s" % locale)


func _files(dir: String, ext: String) -> Array:
	var out: Array = []
	for sub in DirAccess.get_directories_at(dir):
		out += _files(dir.path_join(sub), ext)
	for file in DirAccess.get_files_at(dir):
		if file.get_extension() == ext:
			out.append(dir.path_join(file))
	return out
