extends Node3D
## The factory of inventions (docs/references/factory_hall.jpg): the player builds with a finger, belts and arms carry goods, customers come for them, and
## ready inventions are tried out on the field. The rules are in factory/factory_works.gd.

const PITCH := 0.90
const YAW := 0.15
const FIELD := Vector3(0, 0, -400)
const PUT := Color(0.45, 1.0, 0.55, 0.60)
const BAD := Color(1.0, 0.35, 0.30, 0.60)
const CHOSEN := Color(1.0, 0.85, 0.30, 0.65)
## Coins for clearing the field, at most once in so many seconds.
const PRIZE := 8
const PRIZE_EVERY := 45.0

@onready var camera: Camera3D = %Camera
@onready var hud: FactoryHud = %Hud

## build or range
var state := "build"
var works: FactoryWorks
var view: FactoryView
var yard: FactoryYard
var field: FactoryRange
var chosen: FactoryThing
var tool := ""
## The computer plays (tests and pictures).
var robot := false
var _center := Vector2(9.0, 4.0)
var _wide := 20.0
var _goal_center := Vector2(9.0, 4.0)
var _goal_wide := 20.0
var _fingers: Dictionary[int, Vector2] = {}
var _from := Vector2.ZERO
var _moved := false
var _path: Array[Vector2i] = []
var _dragging := false
var _drag_off := Vector2i.ZERO
var _ghost: Node3D
var _ghost_at := Vector2i(-99, -99)
var _saved := 0.0
var _calm := 0.0
var _tip: Dictionary = {}
var _tip_at := 0.0
var _asked := 0.0
var _hum: AudioStreamPlayer
var _prize := 0.0
var _aiming := false
var _news: Array[String] = []
var _shake := 0.0
## The order which the list and the wing are about.
var _focus := 0
## The machine the player has just asked about: the wing helps with this one first.
var _about: FactoryThing
## What each machine says in its bubble, worked out now and then: {thing: {arts, out}}.
var _says: Dictionary[FactoryThing, Dictionary] = {}
var _look_again := 0.0
## A belt pulled right out of a machine, without choosing the belt first.
var _pulling := false


func _ready() -> void:
	ShaderWarm.run()
	Game.music.play("factory_song")
	Game.quality_changed.connect(_on_quality_changed)
	hud.back_pressed.connect(go_back)
	hud.tool_chosen.connect(_on_tool)
	hud.ring_pressed.connect(_on_ring)
	hud.order_pressed.connect(func(i: int) -> void:
		if works.orders[i].is_empty():
			return
		if i == _focus:
			hud.open_recipe(works.orders[i].what)
			return
		Sounds.play(self, "click", -8.0)
		_about = null
		_look_at_order(i))
	hud.step_pressed.connect(_on_step)
	hud.range_pressed.connect(open_range)
	hud.grow_pressed.connect(func() -> void: hud.open_grow(works.hall, works.stars, Save.coins))
	hud.grow_agreed.connect(grow)
	hud.help_pressed.connect(func() -> void:
		_asked = 14.0
		_tip_at = 0.0)
	hud.recipe_chosen.connect(func(what: String) -> void:
		if chosen and chosen.role == "lab":
			works.choose(chosen, what)
			Sounds.play(self, "success", -8.0)
			_unselect())
	hud.invention_chosen.connect(_choose_invention)
	hud.marks.camera = camera
	works = FactoryWorks.new()
	works.guests.assign(Save.penguins if not Save.penguins.is_empty() else ["kaniek"])
	var away := (Time.get_unix_time_from_system() - float(Save.factory.left)) / 60.0 if float(Save.factory.left) > 0.0 else 0.0
	works.read(Save.factory, away)
	works.made.connect(_on_made)
	works.delivered.connect(_on_delivered)
	works.order_done.connect(_on_order_done)
	works.order_came.connect(_on_order_came)
	works.changed.connect(func() -> void: _look_again = 0.0)
	works.unlocked.connect(func(what: Array[String]) -> void: _news.append_array(what))
	view = FactoryView.new()
	add_child(view)
	view.build(works)
	yard = FactoryYard.new()
	add_child(yard)
	var team: Array = Save.penguins.duplicate()
	team.shuffle()
	yard.build(works, team.slice(0, 2 + works.hall))
	_hum = Sounds.loop(self, "factory_hum", -24.0)
	_hum.play()
	hud.fill_row(works.stars)
	hud.show_stars(works.stars)
	_look_at_order(_focus)
	_whole()
	_center = _goal_center
	_wide = _goal_wide
	_look()


func _on_quality_changed() -> void:
	view.sun.shadow_enabled = Game.shadows()


## The camera sees the whole hall and the customers.
func _whole() -> void:
	_goal_center = Vector2(works.size.x / 2.0 + 3.6, works.size.y / 2.0)
	_goal_wide = maxf(works.size.x + 12.5, works.size.y * 2.25 + 7.5)


func _process(delta: float) -> void:
	delta = minf(delta, 0.1)
	works.step(delta)
	_prize -= delta
	if state == "range":
		field.frame(delta)
		if _aiming and not _fingers.is_empty():
			field.shoot(field.find(_fingers.values()[0]))
	else:
		view.frame(delta)
		yard.frame(delta)
		_marks(delta)
		_center = _center.lerp(_goal_center, 1.0 - exp(-12.0 * delta))
		_wide = lerpf(_wide, _goal_wide, 1.0 - exp(-12.0 * delta))
		_look()
		if not _news.is_empty() and not hud.window_open() and _path.is_empty() and not _dragging:
			var all := _news.duplicate()
			_news.clear()
			hud.open_news(all)
	_saved += delta
	if _saved > 12.0:
		remember()


func _look() -> void:
	var size := get_viewport().get_visible_rect().size
	var half := tan(deg_to_rad(camera.fov) / 2.0)
	var far := _wide / 2.0 / (half * size.x / maxf(size.y, 1.0))
	var way := Vector3(sin(YAW) * cos(PITCH), sin(PITCH), cos(YAW) * cos(PITCH))
	var goal := Vector3(_center.x, 0.0, _center.y)
	camera.position = goal + way * far
	camera.look_at(goal)
	camera.position += camera.basis.y * -0.05 * far  # the row of cards covers the bottom


func remember() -> void:
	_saved = 0.0
	var data := works.written()
	data.left = Time.get_unix_time_from_system()
	data.seen = Save.factory.get("seen", false)
	Save.factory = data
	Save.save_game()


func go_back() -> void:
	if hud.close_window():
		return
	if state == "range":
		close_range()
		return
	remember()
	Game.go(Game.ENCLOSURE)


func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_GO_BACK_REQUEST:
		if is_node_ready() and not hud.close_window():
			go_back.call_deferred()  # nothing can be added to the scene while the news goes round
	elif what in [NOTIFICATION_APPLICATION_PAUSED, NOTIFICATION_WM_CLOSE_REQUEST] and works:
		remember()


# --- what happens in the factory ---

func _on_made(thing: FactoryThing) -> void:
	if state != "build":
		return
	if FactoryBook.INVENTIONS.has(thing.gives):
		Sounds.play(self, "invented", -14.0)


func _on_delivered(what: String, i: int) -> void:
	if i < 0:
		return
	hud.show_order(i, works.orders[i], i == _focus)
	hud.pop_order(i)
	if state == "build":
		Sounds.play(self, "gold_ting", -14.0, 1.0 + 0.06 * int(works.orders[i].get("have", 0)))
		yard.load_up(i)


func _on_order_came(i: int) -> void:
	_look_at_order(_focus)
	if yard.guests[i].is_empty():
		yard.come(i)
	if state == "build":
		Sounds.play(self, ["truck_beep", "husky_howl", "ship_horn"][i], -13.0)


func _on_order_done(i: int, coins: int) -> void:
	Save.add_coins(coins)
	Save.progress("coins", coins)
	hud.coins_from(hud.order_place(i), coins)
	hud.star_from(hud.order_place(i))
	_look_at_order(_focus)
	hud.show_stars(works.stars)
	hud.fill_row(works.stars)
	yard.leave(i)
	Sounds.play(self, "success", -6.0)
	if state == "build":
		yard.cheer()
	_calm = 0.0
	_tip_at = 0.0
	remember()


func grow() -> void:
	var price: int = FactoryBook.HALLS[works.hall + 1].price
	if works.hall + 1 >= FactoryBook.HALLS.size() or Save.coins < price:
		return
	Save.add_coins(-price)
	_unselect()
	works.grow()
	view.rebuild()
	for i in 3:
		yard.leave_now(i)
		if not works.orders[i].is_empty():
			yard.come(i)
	for one in yard.workers:
		one.path.clear()
	_whole()
	Sounds.play(self, "fanfare", -4.0)
	hud.shout("FACTORY_BIGGER", Color("#8dff9a"), 1.2)
	remember()


# --- marks and advice ---

## This order from now on, or the first there is.
func _look_at_order(i: int) -> void:
	if works.orders[i].is_empty():
		for k in 3:
			if not works.orders[k].is_empty():
				i = k
				break
	_focus = i
	for k in 3:
		hud.show_order(k, works.orders[k], k == i)
	_look_again = 0.0
	_tip_at = 0.0


## A tap on the list: the missing machine is in the hand at once, or the belt that is missing is shown.
func _on_step(step: Dictionary) -> void:
	_calm = 99.0
	_asked = 14.0
	_tip_at = 0.0
	if int(step.state) == 0:
		if hud.tool != step.kind:
			hud.choose_tool(step.kind)
		return
	hud.choose_tool("")
	var thing := works.maker(step.what)
	if thing == null:
		for one in works.things:
			if one.role == "lab" and one.gives == "":
				thing = one
	if thing == null:
		return
	_select(thing)
	_about = thing if int(step.state) == 1 else null


## Every machine says what it takes: with ticks when it comes, and with an arrow what nobody takes away.
func _listen() -> void:
	_says.clear()
	var gear: Texture2D = load("res://assets/ui/factory_gear.png")
	for thing in works.things:
		if not thing.makes():
			continue
		if thing.gives == "":
			_says[thing] = {"arts": [[gear, "wanted"]], "out": false}
			continue
		var arts: Array = []
		var all := true
		for part: String in thing.needs():
			var comes := works.brings(thing, part)
			all = all and comes
			arts.append([FactoryHud.picture(part), "tick" if comes else "wanted"])
		if not all or thing == chosen and not arts.is_empty():
			_says[thing] = {"arts": arts, "out": false}
		elif works.free_end(thing):
			_says[thing] = {"arts": [[FactoryHud.picture(thing.gives), ""]], "out": true}
	var rows: Array[Dictionary] = []
	if not works.orders[_focus].is_empty():
		rows = works.plan(works.orders[_focus].what)
	if rows.all(func(row: Dictionary) -> bool: return row.steps.all(func(step: Dictionary) -> bool: return int(step.state) == 2)):
		rows = rows.slice(-1)  # everything works: only what comes out
	hud.show_plan(rows, _next_kind())


## The machine on the list which the wing means now.
func _next_kind() -> String:
	match _tip.get("do", ""):
		"build":
			return _tip.what
		"choose":
			return "lab"
		"link":
			var from := works.thing_at(_tip.path[0])
			return from.kind if from and from.makes() else "fish" if works.stars == 0 else ""
	return ""

func _marks(delta: float) -> void:
	_calm += delta
	_asked = maxf(0.0, _asked - delta)
	var bubbles: Array[Dictionary] = []
	for i in 3:
		if not works.orders[i].is_empty() and yard.here(i):
			bubbles.append({"at": yard.bubble(i), "arts": [[FactoryHud.picture(works.orders[i].what), ""]], "big": true})
	_look_again -= delta
	if _look_again <= 0.0:
		_look_again = 0.6
		_listen()
	for thing in _says:
		bubbles.append({"at": FactoryView.spot(thing) + Vector3(0, 2.5, 0), "arts": _says[thing].arts, "out": _says[thing].out, "big": false})
	hud.marks.bubbles = bubbles
	var next := works.hall + 1 < FactoryBook.HALLS.size()
	var tried := not works.made_all.is_empty()
	hud.set_badges(next and works.stars >= int(FactoryBook.HALLS[mini(works.hall + 1, 3)].stars) and Save.coins >= int(FactoryBook.HALLS[mini(works.hall + 1, 3)].price),
		tried and not Save.factory.seen, next, tried)
	if chosen:
		hud.move_ring(camera.unproject_position(FactoryView.spot(chosen) + Vector3(0, 0.6, 0)))
	_tip_at -= delta
	if _tip_at <= 0.0:
		_tip_at = 1.0
		_tip = {}
		if (_calm > (2.5 if works.stars < 6 else 9.0) or _asked > 0.0) and not hud.window_open() and _path.is_empty() and not _dragging:
			if _about and not _about in works.things:
				_about = null
			if _about:
				_tip = works.advice_for(_about)
				if _tip.is_empty():
					_about = null
			if tool != "" and not works.orders[_focus].is_empty():  # the right machine is in the hand: where to put it
				for row in works.plan(works.orders[_focus].what):
					for step: Dictionary in row.steps:
						if step.kind == tool and int(step.state) == 0:
							_tip = {"do": "build", "what": tool}
			for k in 3:
				var order := works.orders[(_focus + k) % 3]
				if _tip.is_empty() and not order.is_empty():
					_tip = works.advice(order.what)
	_show_tip()


## The wing shows the next step: which card, where to pull a belt, which machine wants a recipe.
func _show_tip() -> void:
	var marks := hud.marks
	marks.way = PackedVector3Array()
	hud.wing.tap = Vector2.INF
	marks.tap = Vector2.INF
	var card := ""
	if _tip.is_empty() or hud.window_open():
		hud.pulse("")
		return
	match _tip.do:
		"build":
			if tool == _tip.what:
				var free := _free_place(_tip.what)
				if free.x >= 0:
					marks.tap = camera.unproject_position(Vector3(free.x + 1.0, 0.1, free.y + 1.0))
			else:
				card = _tip.what
		"choose":
			var lab: FactoryThing = _tip.thing
			marks.tap = camera.unproject_position(FactoryView.spot(lab) + Vector3(0, 0.8, 0))
			if chosen == lab:
				marks.tap = Vector2.INF
		"link":
			var from := works.thing_at(_tip.path[0])
			if tool == "belt" or tool == "" and from and from.makes() and works.free_end(from) and from != chosen:
				var way := PackedVector3Array()
				for cell: Vector2i in _tip.path:
					way.append(Vector3(cell.x + 0.5, 0.3, cell.y + 0.5))
				marks.way = way
			else:
				card = "belt"
	var there := hud.pulse(card)
	if card != "" and there != Vector2.INF:
		hud.wing.tap = there  # over the cards


func _free_place(kind: String) -> Vector2i:
	var best := Vector2i(-1, -1)
	var most := -INF
	for x in range(0, works.size.x - 4):
		for y in range(1, works.size.y - 2):
			var at := Vector2i(x, y)
			if not works.fits(kind, at):
				continue
			var room := 0.0  # with some room on every side
			for thing in works.things:
				room -= 6.0 if thing.middle().distance_to(Vector2(at) + Vector2.ONE) < 3.4 else 0.0
			room -= Vector2(at).distance_to(Vector2(works.size) / 2.0) * 0.3
			if room > most:
				most = room
				best = at
	return best


# --- fingers ---

func _ground(at: Vector2, high := 0.0) -> Vector2:
	var from := camera.project_ray_origin(at)
	var way := camera.project_ray_normal(at)
	var t := (high - from.y) / minf(way.y, -0.01)
	return Vector2(from.x + way.x * t, from.z + way.z * t)


func _cell(at: Vector2, high := 0.0) -> Vector2i:
	return Vector2i(_ground(at, high).floor())


## The thing under the finger: belts are half a metre high, machines more.
func _under(at: Vector2) -> FactoryThing:
	for high: float in [1.3, 0.7, 0.35, 0.0]:
		var thing := works.thing_at(_cell(at, high))
		if thing and (high < 0.5 or thing.size > 1 and high > 1.0 or high < 1.0 and thing.role in ["arm", "chest", "maker", "lab", "tunnel", "tunnel_out"]):
			return thing
	return null


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventScreenTouch:
		if event.pressed:
			_fingers[event.index] = event.position
			_press(event.position)
		else:
			var last := _fingers.size() == 1 and _fingers.has(event.index)
			_fingers.erase(event.index)
			if last:
				_release(event.position)
	elif event is InputEventScreenDrag and _fingers.has(event.index):
		var before := _fingers[event.index]
		_fingers[event.index] = event.position
		_drag(event.index, before, event.position)


func _press(at: Vector2) -> void:
	_calm = 0.0
	if state == "range":
		_aiming = true
		return
	if _fingers.size() > 1:  # two fingers always move the view
		_stop_stroke()
		_moved = true
		return
	_from = at
	_moved = false
	_pulling = false
	if tool in ["", "trash"] or not works:
		if chosen and tool == "":
			var under := _under(at)
			if under == chosen and chosen.role != "plate":
				_dragging = true
				_drag_off = chosen.at - _cell(at, 0.5)
				return
		if tool == "":
			var from := _under(at)
			if from and from.makes() and works.free_end(from):  # its things have nowhere to go: a belt can be pulled right out of it
				_pulling = true
				_path = [_cell_of(from, at)]
		if tool == "trash":
			_throw_away(_under(at))
		return
	if tool in ["belt", "tunnel"]:
		var under := _under(at)
		var cell := _cell_of(under, at) if under and under.size > 1 and tool == "belt" else _cell(at, 0.2)
		if works.inside(cell):
			_path = [cell]
			_show_path()
	else:
		_show_ghost(at)


func _drag(index: int, before: Vector2, now: Vector2) -> void:
	if state == "range":
		return
	_calm = 0.0
	if _fingers.size() > 1:
		var other := Vector2.INF
		for k in _fingers:
			if k != index:
				other = _fingers[k]
		var was := maxf(before.distance_to(other), 20.0)
		_goal_wide = clampf(_goal_wide * was / maxf(now.distance_to(other), 20.0), 9.0, works.size.x + 16.0)
		_pan((before - now) * 0.5)
		return
	if now.distance_to(_from) > 14.0:
		_moved = true
	if _dragging and chosen:
		_show_move(now)
	elif tool == "trash":
		_throw_away(_under(now))
	elif (tool in ["belt", "tunnel"] or _pulling) and not _path.is_empty():
		_stretch(_cell(now, 0.2))
	elif tool != "":
		_show_ghost(now)
	elif _moved:
		_pan(before - now)


func _pan(by: Vector2) -> void:
	var scale_ := _wide / get_viewport().get_visible_rect().size.x
	_goal_center += Vector2(by.x, by.y / sin(PITCH)).rotated(-YAW) * scale_
	_goal_center = _goal_center.clamp(Vector2(1, 0), Vector2(works.size) + Vector2(6, 1))
	_center = _goal_center


## The tile of this big thing that is nearest to the finger.
func _cell_of(thing: FactoryThing, at: Vector2) -> Vector2i:
	return _cell(at, 0.2).clamp(thing.at, thing.at + Vector2i.ONE * (thing.size - 1))


## The line grows tile by tile, and comes back the same way.
func _stretch(to: Vector2i) -> void:
	to = to.clamp(Vector2i.ZERO, works.size - Vector2i.ONE)
	var guard := 0
	while _path[-1] != to and guard < 60:
		guard += 1
		var way := to - _path[-1]
		var step := Vector2i(signi(way.x), 0) if absi(way.x) >= absi(way.y) else Vector2i(0, signi(way.y))
		var next := _path[-1] + step
		if _path.size() > 1 and _path[-2] == next:
			_path.pop_back()
		elif next in _path:
			_path.resize(_path.find(next) + 1)
		else:
			_path.append(next)
			Sounds.play(self, "click", -22.0, 1.0 + 0.03 * _path.size())
	_show_path()


func _show_path() -> void:
	var tiles: Dictionary[Vector2i, Color] = {}
	if tool == "tunnel":
		var dug := works.tunnel_line(_path)
		if dug.is_empty():
			for cell in _path:
				tiles[cell] = BAD
		else:
			var here: Vector2i = dug[0]
			while here != dug[1]:
				tiles[here] = Color(1, 1, 1, 0.35)
				here += FactoryBook.WAYS[dug[2]]
			tiles[dug[0]] = PUT
			tiles[dug[1]] = PUT
		view.mark(tiles)
		return
	for cell in _path:
		tiles[cell] = Color(1, 1, 1, 0.35)
	for step: Array in works.line(_path):
		tiles[step[1]] = PUT if step[0] == "belt" else CHOSEN
	view.mark(tiles)


func _release(at: Vector2) -> void:
	_aiming = false
	if state == "range":
		return
	if _dragging:
		_dragging = false
		view.mark({})
		if _moved and chosen:
			var to := _cell(at, 0.5) + _drag_off
			if works.move(chosen, to):
				Sounds.play(self, "build", -8.0)
				_select(chosen)
			else:
				Sounds.play(self, "quack_2", -10.0, 0.8)
				_select(chosen)
			return
	if _pulling:
		_pulling = false
		if _moved and _path.size() > 1:
			_build_path()
		else:
			_path.clear()
			view.mark({})
			_select(_under(at))
	elif tool == "belt":
		_build_path()
	elif tool == "tunnel":
		_dig()
	elif tool == "":
		if not _moved:
			_select(_under(at))
	elif tool != "trash" and _ghost_at.x > -50:
		_build(tool, _ghost_at)


func _stop_stroke() -> void:
	_path.clear()
	_pulling = false
	_dragging = false
	_hide_ghost()
	if chosen:
		view.mark(_tiles_of(chosen))
	else:
		view.mark({})


func _pay(price: int) -> bool:
	if Save.coins < price:
		hud.too_poor()
		return false
	Save.add_coins(-price)
	return true


func _build_path() -> void:
	var path := _path.duplicate()
	_path.clear()
	view.mark({})
	if path.size() == 1:
		var old := works.thing_at(path[0])
		if old and old.role == "belt":
			works.turn(old)
			Sounds.play(self, "click", -6.0)
			return
		if old:
			return
	var new := works.draw(path, _pay)
	if not new.is_empty():
		Sounds.play(self, "build", -7.0, 1.1)
	_tip_at = 0.3
	remember()


func _dig() -> void:
	var path := _path.duplicate()
	_path.clear()
	view.mark({})
	if path.is_empty():
		return
	if works.tunnel_line(path).is_empty():
		Sounds.play(self, "quack_2", -10.0, 0.8)
	elif works.dig(path, _pay):
		Sounds.play(self, "build", -5.0, 0.8)
		_tip_at = 0.3
		remember()


## Where a thing of this size stands when the finger is here.
func _place_for(kind: String, at: Vector2) -> Vector2i:
	var size := FactoryBook.size_of(kind)
	return Vector2i((_ground(at, 0.2) - Vector2.ONE * (size - 1) / 2.0).floor()).clamp(Vector2i.ZERO, works.size - Vector2i.ONE * size)


func _show_ghost(at: Vector2) -> void:
	var to := _place_for(tool, at)
	if to == _ghost_at:
		return
	_ghost_at = to
	if _ghost == null:
		_ghost = FactoryKit.model({"fork": "splitter"}.get(tool, tool), false)
		add_child(_ghost)
	_ghost.position = Vector3(to.x, 0.12, to.y) + Vector3(0.5, 0, 0.5) * FactoryBook.size_of(tool)
	if FactoryBook.KINDS[tool].role == "arm":
		_ghost.rotation.y = -works.best_way(to, FactoryBook.KINDS[tool].reach) * PI / 2.0
	var tiles: Dictionary[Vector2i, Color] = {}
	var good := works.fits(tool, to) or _on_belt(to)
	for x in FactoryBook.size_of(tool):
		for y in FactoryBook.size_of(tool):
			tiles[to + Vector2i(x, y)] = PUT if good else BAD
	view.mark(tiles)


## A fork may be put right on a belt.
func _on_belt(at: Vector2i) -> bool:
	var thing := works.thing_at(at)
	return tool == "fork" and thing != null and thing.role == "belt"


func _hide_ghost() -> void:
	if _ghost:
		_ghost.queue_free()
		_ghost = null
	_ghost_at = Vector2i(-99, -99)


func _build(kind: String, at: Vector2i) -> void:
	_hide_ghost()
	view.mark({})
	var old := works.thing_at(at)
	if old and old.kind == kind and old.role == "arm":
		works.turn(old)
		Sounds.play(self, "click", -6.0)
		return
	if not works.fits(kind, at) and not _on_belt(at):
		Sounds.play(self, "quack_2", -10.0, 0.8)
		return
	if not _pay(FactoryBook.KINDS[kind].price):
		return
	if old:
		works.take(old)
	var way := works.best_way(at, FactoryBook.KINDS[kind].get("reach", 1)) if FactoryBook.KINDS[kind].role == "arm" else 0
	var thing := works.put(kind, at, way)
	Sounds.play(self, "build", -5.0)
	_tip_at = 0.4
	if thing.size > 1:  # one at a time
		hud.choose_tool("")
	if thing.role == "lab":
		_select(thing)
		_choose_recipe()
	remember()


func _throw_away(thing: FactoryThing) -> void:
	if thing == null or thing.role == "plate":
		return
	Save.add_coins(FactoryBook.KINDS["tunnel" if thing.role == "tunnel_out" else thing.kind].price)
	view_puff(FactoryView.spot(thing))
	works.take(thing)
	Sounds.play(self, "poof", -8.0, randf_range(0.9, 1.2))
	if chosen == thing:
		_unselect()
	_tip_at = 0.5


func view_puff(at: Vector3) -> void:
	var puff := FactoryView.smoke()
	puff.position = at + Vector3(0, 0.4, 0)
	puff.one_shot = true
	puff.preprocess = 0.0
	puff.lifetime = 0.6
	puff.explosiveness = 0.9
	puff.spread = 80.0
	view.add_child(puff)
	puff.emitting = true
	puff.finished.connect(puff.queue_free)


func _tiles_of(thing: FactoryThing) -> Dictionary[Vector2i, Color]:
	var tiles: Dictionary[Vector2i, Color] = {}
	for cell in thing.cells():
		tiles[cell] = CHOSEN
	return tiles


func _show_move(at: Vector2) -> void:
	var to := _cell(at, 0.5) + _drag_off
	var tiles: Dictionary[Vector2i, Color] = {}
	var good := works.fits(chosen.kind, to, chosen)
	for x in chosen.size:
		for y in chosen.size:
			tiles[to + Vector2i(x, y)] = PUT if good else BAD
	view.mark(tiles)
	hud.hide_ring()
	_calm = 0.0


func _on_tool(what: String) -> void:
	tool = what
	_stop_stroke()
	_unselect()
	_tip_at = 0.0


func _select(thing: FactoryThing) -> void:
	if thing == null or thing.role == "plate":
		_unselect()
		return
	if thing == chosen and thing.role == "lab":
		_choose_recipe()
		return
	chosen = thing
	_look_again = 0.0
	if thing.makes():  # the wing shows what this one needs
		_about = thing
		_asked = 14.0
		_tip_at = 0.0
	Sounds.play(self, "click", -10.0)
	view.mark(_tiles_of(thing))
	var buttons: Array[String] = []
	if thing.role in ["belt", "arm"]:
		buttons.append("rotate")
	if thing.role == "lab" or thing.makes():
		buttons.append("gear")
	buttons.append("trash")
	hud.show_ring(buttons, camera.unproject_position(FactoryView.spot(thing) + Vector3(0, 0.6, 0)))
	if thing.role == "lab" and thing.gives == "":
		_choose_recipe()


func _unselect() -> void:
	chosen = null
	_look_again = 0.0
	hud.hide_ring()
	view.mark({})


func _on_ring(what: String) -> void:
	if chosen == null:
		return
	match what:
		"rotate":
			works.turn(chosen)
			Sounds.play(self, "click", -4.0)
		"gear":
			if chosen.role == "lab":
				_choose_recipe()
			else:
				hud.open_recipe(chosen.gives)
		"trash":
			_throw_away(chosen)


func _choose_recipe() -> void:
	var all: Array[String] = []
	for what in FactoryBook.INVENTIONS:
		if works.stars >= FactoryBook.INVENTIONS[what]:
			all.append(what)
	var asked: Array[String] = []
	for order in works.orders:
		if not order.is_empty():
			asked.append(order.what)
	hud.open_choice(all, chosen.gives, asked)


# --- the field ---

func _inventions() -> Array[String]:
	var all: Array[String] = []
	for what in FactoryBook.INVENTIONS:
		if works.made_all.has(what):
			all.append(what)
	return all


func open_range() -> void:
	var all := _inventions()
	if all.is_empty() or state == "range":
		return
	_unselect()
	hud.choose_tool("")
	state = "range"
	Save.factory.seen = true
	view.hide()
	yard.hide()
	yard.process_mode = Node.PROCESS_MODE_DISABLED
	if field == null:
		field = FactoryRange.new()
		field.position = FIELD
		add_child(field)
		field.build(camera, Save.penguins.pick_random() if not Save.penguins.is_empty() else "kaniek")
		field.cleared.connect(_on_cleared)
	field.show()
	camera.position = FIELD + Vector3(0.7, 4.1, 7.0)
	camera.look_at(FIELD + Vector3(0.3, -0.1, -7.0))
	camera.fov = 41.0
	hud.show_build(false)
	_choose_invention(all[-1])
	hud.shout("FACTORY_TRY", Color("#ffe14a"), 1.0)


func _choose_invention(what: String) -> void:
	field.choose(what)
	hud.fill_shelf(_inventions(), what)
	Sounds.play(self, "click", -8.0)


func close_range() -> void:
	state = "build"
	_aiming = false
	field.hide()
	view.show()
	yard.show()
	yard.process_mode = Node.PROCESS_MODE_INHERIT
	camera.fov = 34.0
	hud.show_build(true)
	for i in 3:  # who came or left in the meantime
		yard.leave_now(i)
		if not works.orders[i].is_empty():
			yard.come(i, true)
	_look()


func _on_cleared() -> void:
	hud.shout("FACTORY_ALL", Color("#8dff9a"), 1.2)
	Sounds.play(self, "fanfare", -4.0)
	if _prize <= 0.0:
		_prize = PRIZE_EVERY
		Save.add_coins(PRIZE)
		hud.coins_from(get_viewport().get_visible_rect().size * Vector2(0.5, 0.45), PRIZE)
