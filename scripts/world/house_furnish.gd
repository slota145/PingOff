class_name HouseFurnish
extends Node3D
## Furnishing a room: pieces go with the finger and land on the nearest free place. Trying a piece or a pattern from the shop belongs here too.
## Whatever happens, nothing is lost: a piece without a place goes back where it was, or into the box.

const GOOD := Color(0.35, 1.0, 0.45, 0.7)
const LIFT := 0.45

var house: House
var active := false
## The chosen piece ("" = none) and whether it is only being tried.
var chosen := ""
## What is being tried from the shop: a piece or a pattern ("wall_fish"); "" = nothing.
var trying := ""
## Furnishing has begun only for this try, and ends with it.
var _short := false
var _held := false
var _moved := false
var _from := Vector2.ZERO
var _grip := Vector2.ZERO
var _goal: Dictionary = {}
var _asked: Dictionary = {}
var _mark: MeshInstance3D
var _paint: StandardMaterial3D
var _sparkle := 0.0


func _ready() -> void:
	_mark = MeshInstance3D.new()
	_mark.mesh = PlaneMesh.new()
	_paint = StandardMaterial3D.new()
	_paint.albedo_color = GOOD
	_paint.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	_paint.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	_mark.material_override = _paint
	_mark.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_mark.hide()
	add_child(_mark)


func start() -> void:
	if active or house.changing or not house.is_open():
		return
	active = true
	Sounds.play(self, "dress", -8.0)
	for who in house.residents:
		who.stop()
	house.hud.refresh()


## Everything is in the save already; penguins come back in.
func stop() -> void:
	if not active:
		return
	cancel()
	_held = false
	_moved = false
	_settle()
	choose("")
	active = false
	house.plan.refresh()
	for who in house.residents:
		who.stop()
	house.hud.refresh()


## Penguins look on from both sides of the igloo.
func watch(who: Resident) -> void:
	var i := house.residents.find(who)
	var side := -1.0 if i % 2 == 0 else 1.0
	var place := Vector3(side * (6.55 + 0.15 * (i / 2)), 0, 0.2 + 1.35 * (i / 2))
	if who.position.distance_to(place) > 0.1:
		who.steps.append({"jump": place, "high": 2.2, "time": randf_range(0.7, 0.95)})
	who.steps.append({"face": -side * 0.8})
	if randf() < 0.3:
		who.steps.append({"trick": ["wave", "hop", "flap", "stretch"].pick_random()})
	who.steps.append({"wait": randf_range(1.0, 3.0)})


func piece() -> Furniture:
	return house.pieces.get(chosen)


func choose(id: String) -> void:
	chosen = id
	_mark.visible = id != "" and piece() != null
	if id != "" and piece():
		_goal = piece().place.duplicate()
		_show_mark()
	house.hud.show_piece(id)


func _process(delta: float) -> void:
	if not active or chosen == "" or piece() == null:
		return
	_sparkle += delta
	_paint.albedo_color.a = 0.62 + 0.18 * sin(_sparkle * 5.0)
	house.hud.follow_piece(house.camera.unproject_position(piece().global_position + Vector3(0, piece().box.end.y + 0.1, 0)))


# --- the finger ---

func grab(at: Vector2) -> void:
	if trying != "" and not house.pieces.has(trying):  # looking at a pattern
		return
	var under := house.piece_at(at)
	if under == null or trying != "" and under.id != trying:
		if trying == "":
			choose("")
		return
	choose(under.id)
	_held = true
	_moved = false
	_from = at
	_grip = _point(at) - Vector2(under.place.x, under.place.z)
	under.press()


func drag(at: Vector2) -> void:
	if not _held or piece() == null or not _moved and at.distance_to(_from) < 14.0:
		return
	if not _moved:
		_moved = true
		piece().clear()
		Sounds.play(self, "jump", -14.0, 1.2)
	var to := _point(at) - _grip
	var wanted := {"room": house.room, "x": to.x, "z": to.y, "turn": _goal.turn}
	# the piece itself goes with the finger, a little above the floor
	piece().transform = HousePlan.spot(chosen, wanted)
	if HousePlan.layer(chosen) != "wall":
		piece().position.y = LIFT
	wanted.x = snappedf(to.x, 0.05)
	wanted.z = snappedf(to.y, 0.05)
	if wanted == _asked:
		return
	_asked = wanted
	var place := house.plan.nearest(chosen, wanted)
	if not place.is_empty():
		_goal = place
	_show_mark()
	house.hud.show_box_open(house.hud.over_box(at))


func drop(at: Vector2) -> void:
	if not _held:
		return
	_held = false
	if not _moved or piece() == null:
		return
	_moved = false
	_asked = {}
	house.hud.show_box_open(false)
	if trying == "" and house.hud.over_box(at):
		put_away()
		return
	_settle()
	Sounds.play(self, "egg_land", -14.0, 1.3)


## The chosen piece lands on its place.
func _settle() -> void:
	var what := piece()
	if what == null:
		return
	house.plan.places[chosen] = _goal.duplicate()
	if trying == "":
		Save.place_furniture(chosen, _goal)
	what.place = _goal.duplicate()
	var to := HousePlan.spot(chosen, _goal)
	var fall := what.create_tween().set_parallel()
	fall.tween_property(what, "position", to.origin, 0.22).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	fall.tween_property(what, "quaternion", to.basis.get_rotation_quaternion(), 0.22)
	_show_mark()


## Where the finger points: on the floor (x, z), or for things on the wall (angle, height).
func _point(at: Vector2) -> Vector2:
	var from := house.camera.project_ray_origin(at)
	var way := house.camera.project_ray_normal(at)
	if HousePlan.layer(chosen) != "wall":
		var hit := from + way * (-from.y / minf(way.y, -0.05))
		return Vector2(hit.x, hit.z)
	var t := 14.0
	while t < 42.0:  # out through the wall at the back
		var p := from + way * t
		if p.z < 0.0 and Vector2(p.x, p.z).length() > HousePlan.wide(maxf(p.y, 0.0)):
			return Vector2(atan2(p.x, -p.z), p.y)
		t += 0.1
	var end := from + way * 30.0
	return Vector2(atan2(end.x, -end.z), end.y)


func _show_mark() -> void:
	if piece() == null:
		_mark.hide()
		return
	var size: Vector2 = Catalog.FURNITURE[chosen].size
	(_mark.mesh as PlaneMesh).size = size
	var spot := HousePlan.spot(chosen, _goal)
	if HousePlan.layer(chosen) == "wall":
		_mark.transform = spot * Transform3D(Basis(Vector3.RIGHT, PI / 2.0), Vector3(0, 0, 0.06))
	else:
		_mark.transform = spot.translated(Vector3(0, 0.02 if HousePlan.layer(chosen) == "floor" else 0.012, 0))
	_mark.show()


# --- the buttons ---

## A turn by 45 degrees; when there is no room for it, the next one.
func turn() -> void:
	if piece() == null or _held:
		return
	for step in range(1, 8):
		var wanted := _goal.duplicate()
		wanted.turn = (int(_goal.turn) + step) % 8
		var place := house.plan.nearest(chosen, wanted)
		if not place.is_empty():
			_goal = place
			break
	piece().clear()
	_settle()
	Sounds.play(self, "click", -6.0, 1.2)


## Into the box.
func put_away() -> void:
	if piece() == null or trying != "":
		return
	var id := chosen
	var where := _goal.duplicate()
	where.room = ""
	Puff.burst(house, piece().position + Vector3(0, 0.4, 0), 26, 70.0, 3.0, Color.WHITE, 0.07)
	_held = false
	choose("")
	house.remove_piece(id)
	Save.place_furniture(id, where)
	Sounds.play(self, "chest", -12.0, 1.3)
	house.hud.fill_strip()


## Out of the box. True = it stands in the room.
func take_out(id: String) -> bool:
	if not active or trying != "" or not Save.furniture.has(id) or house.pieces.has(id):
		return false
	var place := _new_place(id)
	if place.is_empty():
		return false
	Save.place_furniture(id, place)
	_bring(id, place)
	Sounds.play(self, "egg_land", -12.0, 1.3)
	house.hud.fill_strip()
	return true


## Out of the box right under the finger.
func pull_out(id: String, at: Vector2) -> void:
	if not take_out(id):
		house.hud.no_room(id)
		return
	_held = true
	_moved = true
	_from = at
	_grip = Vector2.ZERO
	drag(at)


func _new_place(id: String) -> Dictionary:
	if house.pieces.size() >= Catalog.ROOM_PIECES:
		return {}
	if not house.plan.tall.has(id):
		var model := Furniture.load_model(id)
		house.plan.tall[id] = Furniture.box_of(model).end.y
		model.free()
	return house.plan.free_place(id, house.room)


func _bring(id: String, place: Dictionary) -> void:
	var new := house.add_piece(id, place)
	house.plan.places[id] = place.duplicate()
	new.pop()
	choose(id)


# --- the shop ---

## Shows a piece or a pattern in the room before it is paid.
func attempt(what: String) -> void:
	var short := not active
	start()
	if not active:
		return
	cancel()
	_short = short
	trying = what
	if Catalog.FURNITURE.has(what):
		var place := _new_place(what)
		if not place.is_empty():
			_bring(what, place)
	else:
		choose("")
		_show_pattern(what)
	Sounds.play(self, "jump", -12.0, 1.1)
	house.hud.show_offer(what)


func _show_pattern(pattern: String) -> void:
	var look := Save.look_of(house.room).duplicate()
	look[pattern.get_slice("_", 0)] = pattern.get_slice("_", 1)
	house.show_look(look)


## Puts on a pattern the player already has.
func wear_pattern(pattern: String) -> void:
	Save.use_pattern(house.room, pattern)
	house.show_look(Save.look_of(house.room))
	Sounds.play(self, "brush", -8.0)


## The green tick: paid.
func buy() -> void:
	if trying == "":
		return
	var what := trying
	if Catalog.FURNITURE.has(what):
		var place := _goal.duplicate() if house.pieces.has(what) else {"room": "", "x": 0.0, "z": 0.0, "turn": 0}
		if not Save.buy_furniture(what, place):
			house.hud.too_poor()
			return
	else:
		if not Save.buy_pattern(what):
			house.hud.too_poor()
			return
		Save.use_pattern(house.room, what)
	trying = ""
	Sounds.play(house, "buy", -3.0)
	Sounds.play(house, "confetti", -7.0)
	var middle := piece().position if piece() else Vector3(0, 0, 0.5)
	for color in Toys.NOTES:
		Puff.burst(house, middle + Vector3(0, 0.8, 0), 10, 55.0, 6.0, color, 0.05, 1.4)
	house.hud.show_offer("")
	if house.pieces.has(what):  # and somebody tries it at once
		stop()
		house.pieces[what].play()
	elif Catalog.FURNITURE.has(what):  # the room is full: it waits in the box
		house.hud.fill_strip()
	elif _short:
		stop()


## The red cross.
func refuse() -> void:
	cancel()
	Sounds.play(self, "click", -6.0, 0.8)
	if _short:
		stop()


## Back to how it was.
func cancel() -> void:
	if trying == "":
		return
	var what := trying
	trying = ""
	_held = false
	if house.pieces.has(what):
		choose("")
		house.remove_piece(what)
	house.show_look(Save.look_of(house.room))
	house.hud.show_offer("")
