extends SceneTree
## Plays many rounds of the snowball battle without pictures and prints how strong everybody is and how a child would do.
## Run after changing battle_styles.gd: godot --headless --path . -s res://tools/battle_balance.gd -- [rounds] [all|species|child] [seed] [arena]


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	var args := OS.get_cmdline_user_args()
	seed(int(args[2]) if args.size() > 2 else 11)
	var from := Time.get_ticks_msec()
	(load("res://tools/battle_sim.gd") as GDScript).new().run(int(args[0]) if args.size() > 0 else 60, args[1] if args.size() > 1 else "all", int(args[3]) if args.size() > 3 else 0)
	print("%.1f s" % ((Time.get_ticks_msec() - from) / 1000.0))
	quit()
