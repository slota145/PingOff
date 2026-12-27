extends "res://tests/test_base.gd"
## Project skeleton: phone settings, autoloads, export, translations.

const LOCALES := ["pl", "en"]


func run() -> void:
	_smooth()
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
	_names()
	_check_translations()


## Two scripts with one class name break each other, and Godot tells it only when they are used.
func _names() -> void:
	var seen: Dictionary[String, String] = {}
	var twice: Array[String] = []
	var folders: Array[String] = ["res://scripts"]
	while not folders.is_empty():
		var folder: String = folders.pop_back()
		for one in DirAccess.get_directories_at(folder):
			folders.append(folder.path_join(one))
		for file in DirAccess.get_files_at(folder):
			if not file.ends_with(".gd"):
				continue
			var first := FileAccess.get_file_as_string(folder.path_join(file)).split("\n")
			for line in first.slice(0, 12):
				if line.begins_with("class_name "):
					var name := line.get_slice(" ", 1).strip_edges()
					if seen.has(name):
						twice.append("%s: %s and %s" % [name, seen[name], file])
					seen[name] = file
	check(seen.size() > 50 and twice.is_empty(), "every class has its own name %s" % [twice])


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


## A slow phone gets a less sharp 3D picture, but only if that helps.
func _smooth() -> void:
	var smooth: Node = game.smooth
	var on: bool = smooth.active
	smooth.set_process(false)
	smooth.active = true
	var seconds := func(time: float, rate: Callable) -> void:
		while time > 0.0:
			var delta: float = 1.0 / float(rate.call())
			smooth.watch(delta)
			time -= delta
	seconds.call(20.0, func() -> float: return 60.0)
	check(smooth.sharpness == 1.0, "a fast phone: as sharp as can be")
	seconds.call(20.0, func() -> float: return 60.0 - 40.0 * (smooth.sharpness - 0.65))
	check(smooth.sharpness < 0.95 and smooth.sharpness >= smooth.LEAST and is_equal_approx(root.scaling_3d_scale, smooth.sharpness), "a slow one: less sharp until it is smooth")
	smooth._scene = smooth
	seconds.call(120.0, func() -> float: return 60.0)
	check(is_equal_approx(smooth.sharpness, 1.0), "sharp again in a lighter scene")
	smooth._before = 0.0
	seconds.call(30.0, func() -> float: return 30.0)
	check(is_equal_approx(smooth.sharpness, 1.0), "where it does not help, the picture stays nice")
	smooth.active = on
	smooth.set_process(true)
