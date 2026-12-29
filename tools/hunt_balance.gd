extends SceneTree
## Plays rounds of "each alone", "two of us" and "three of us" on the big maps of the snowball battle without pictures: how a child does, how long they take.
## godot --headless --path . -s res://tools/hunt_balance.gd -- [solo|duo|trio|all] [meadow|...|all] [rounds] [level 0-10|-] [little|child] [seed]


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	(load("res://tools/hunt_sim.gd") as GDScript).new().run(OS.get_cmdline_user_args())
	quit()
