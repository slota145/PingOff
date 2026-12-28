extends SceneTree
## Pictures of how it drives: tools/kart/drive_shots.gd -- <folder> [track] [car]: drift with every colour of sparks, the tracks of the tyres, tricks, wind.

var out_ := ""
var game: Node


func _initialize() -> void:
	_go.call_deferred()


func _go() -> void:
	var args := OS.get_cmdline_user_args()
	out_ = args[0]
	DirAccess.make_dir_recursive_absolute(out_)
	var save := root.get_node("Save")
	save.path = "user://screenshot_kart_drive.json"
	save.kart.cars = [args[2]] if args.size() > 2 else []
	save.kart.car = args[2] if args.size() > 2 else "red"
	save.kart.tracks = load("res://scripts/world/kart/kart_shape.gd").TRACKS.keys()
	root.disable_3d = true
	change_scene_to_file("res://scenes/kart.tscn")
	await process_frame
	await process_frame
	game = current_scene
	if args.size() > 1:
		game.choose_track(args[1])
	game.start()
	while game.state != "run":
		await process_frame
	var me: KartRacer = game.me
	for who: KartRacer in game.race.racers:
		if who != me:
			who.s = -300.0 - who.index * 9.0
	# into the longest bend with the drift held
	var best := 0.0
	var from := 40.0
	for s in range(40, int(game.track.long) - 60, 4):
		var sum := 0.0
		for k in 10:
			sum += game.track.bend_at(s + k * 5.0)
		if absf(sum) > absf(best):
			best = sum
			from = s
	me.s = from - 12.0
	me.u = signf(best) * 2.0
	me.speed = 25.0
	for glow in [1, 2, 3]:
		while me.glow() < glow:
			_hold(signf(best), true)
			await process_frame
			if me.u * signf(best) < -5.0:
				me.u = 0.0
			if me.drift == 0:
				me.speed = 25.0
		await _shot("drift_%d" % glow)
	_hold(0.0, false)
	for i in 6:
		_hold(0.0, false)
		await process_frame
	await _shot("drift_push")
	for trick in 3:
		me.s = game.track.ramps[0] - 4.0
		me.u = 0.0
		me.turn = 0.0
		me.way = 0.0
		me.speed = 26.0
		while not me.flying:
			_hold(0.0, false)
			await process_frame
		await _shot("air_%d" % trick)
		game.hop()
		for i in 8:
			await process_frame
		await _shot("trick_%d" % trick)
		while me.flying:
			await process_frame
	var other: KartRacer = game.race.racers[1]
	me.s = 30.0
	me.boost = 0.0
	me.draft = 0.0
	for i in 26:
		me.u = 0.0
		me.turn = 0.0
		me.way = 0.0
		other.s = me.s + 8.0
		other.u = 0.0
		other.speed = me.speed
		_hold(0.0, false)
		await process_frame
	await _shot("wind")
	quit()


func _hold(steer: float, slip: bool) -> void:
	game.hud.pad.gas = true
	game.hud.pad._late = 1.0
	game.hud.pad.steer = steer
	if slip and game.hud.pad._on_drift.is_empty():
		game.hud.pad._on_drift.append(5)
	elif not slip:
		game.hud.pad._on_drift.clear()


func _shot(what: String) -> void:
	root.disable_3d = false
	await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png("%s/%s.png" % [out_, what])
	root.disable_3d = true
