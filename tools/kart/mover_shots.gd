extends SceneTree
## Pictures of what is new on a track: tools/kart/mover_shots.gd -- <folder> <track> [movers|cut|way1|way2|finale ...]: every mover from behind, the drive over all side roads (or one of them, 0 = the shortcut), the last lap.

var _out := ""
var _where := ""
var _game: Node


func _initialize() -> void:
	_go.call_deferred()


func _go() -> void:
	var args := OS.get_cmdline_user_args()
	_out = args[0]
	_where = args[1]
	var what := args.slice(2) if args.size() > 2 else PackedStringArray(["movers", "cut", "finale"])
	DirAccess.make_dir_recursive_absolute(_out)
	var save := root.get_node("Save")
	save.path = "user://screenshot_kart_new_%s.json" % _where
	save.kart.tracks = load("res://scripts/world/kart/kart_shape.gd").TRACKS.keys()
	seed(3)
	load("res://scripts/world/kart.gd").where = _where
	root.disable_3d = true  # only the pictures are drawn
	change_scene_to_file("res://scenes/kart.tscn")
	await process_frame
	await process_frame
	_game = current_scene
	_game.start()
	while _game.state != "run":
		await process_frame
	var me: RefCounted = _game.me
	var track: RefCounted = _game.track
	for who in _game.race.racers:
		if who != me:
			who.s = -500.0 - who.index * 9.0
	if "movers" in what:
		for mover in _game.race.movers:
			for i in 400:  # wait until it is on the road
				if absf(mover.u) < 3.5 and mover.size > 0.9:
					break
				_game.race.time += 0.05
				mover.go(_game.race.time)
			_put(mover.s - 13.0, mover.u + 2.5)
			await _run(3, 0.0)
			await _shot("mover_%d_%s" % [mover.index, mover.kind])
			me.speed = 24.0
			_put(mover.s - 6.0, mover.u)
			for i in 40:
				if me.bumped > 0.0 or me.boost > 1.0:
					break
				_put(mover.s - 6.0 + i * 0.5, mover.u)
				await process_frame
			await _run(4, 0.0)
			await _shot("mover_%d_hit" % mover.index)
			me.bumped = 0.0
			me.power = ""
	for k: int in track.sides.size():
		var road: RefCounted = track.sides[k]
		if not ("cut" in what or "way%d" % k in what):
			continue
		_put(road.from - 14.0, 0.0)
		me.speed = 24.0
		_game.robot = true
		var next: float = me.s
		while me.s < road.to:
			me.planned = Vector2i(0, k + 1)
			me.sly = true
			await process_frame
			if me.s > next:
				next = me.s + 15.0
				await _shot("way%d_%04d" % [k, int(me.s)])
		_game.robot = false
	if "finale" in what:
		me.cut = 0
		_put(track.long - 8.0, 0.0)
		me.speed = 26.0
		_game.robot = true
		var next: float = track.long + 6.0
		while me.s < track.long * 1.55:
			await process_frame
			if me.s > next:
				next = me.s + 45.0
				await _shot("last_%04d" % int(me.s))
	quit()


func _put(s: float, u: float) -> void:
	var me: RefCounted = _game.me
	me.s = s
	me.u = clampf(u, -6.0, 6.0)
	me.turn = 0.0
	me.way = 0.0
	me.high = 0.0
	me.cut = 0
	me.spun = 0.0


func _run(frames: int, steer: float) -> void:
	for i in frames:
		_game.hud.pad.gas = true
		_game.hud.pad.steer = steer
		await process_frame


func _shot(what: String) -> void:
	root.disable_3d = false
	for i in 3:
		await process_frame
	root.get_texture().get_image().save_png("%s/%s_%s.png" % [_out, _where, what])
	root.disable_3d = true
