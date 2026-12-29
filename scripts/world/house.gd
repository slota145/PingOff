class_name House
extends Node3D
## Inside the igloo: one room at a time, its furniture, and the penguins that are not out in the bay.

const MOST := 6
## So many are at home even when all are out: they come for a visit.
const LEAST := 3
const SHOWS: Array[String] = ["signature", "signature", "wave", "dance", "hop", "spin", "flap"]
const ALONE: Array[String] = ["preen", "scratch", "admire", "sneeze", "wobble", "stretch"]
## The camera: tilt, the point it looks at and how far away it is; living and furnishing.
const TILT := 23.5
const VIEW := Vector2(1.60, 23.4)
const VIEW_FURNISH := Vector2(0.75, 26.6)
## The snow around and the sky; the ground of the model fades into it.
const SKY := Color("#dbe8f3")
const DUSK := Color(0.44, 0.49, 0.66)
const DAY := Color(0.80, 0.88, 1.0)
const EVENING := Color(0.44, 0.46, 0.78)

@onready var camera: Camera3D = %Camera
@onready var hud: HouseHud = %Hud
@onready var _sun: DirectionalLight3D = %Sun
@onready var _world: Environment = (%Env as WorldEnvironment).environment

var plan := HousePlan.new()
var room := "living"
## Everything standing in this room.
var pieces: Dictionary[String, Furniture] = {}
## The same penguins go from room to room with the player; none is deleted while the house is open.
var residents: Array[Resident] = []
var furnish: HouseFurnish
var evening := false
## Between two rooms: no touching.
var changing := false
var _model: Node3D
var _paper: Dictionary[String, StandardMaterial3D] = {}
var _window: ShaderMaterial
var _ground: StandardMaterial3D
var _lantern: Node3D
var _lamp: OmniLight3D
var _glow: MeshInstance3D
var _swing := 0.15
var _gust := 0.0
var _flow := 0.0
var _dark := 0.0
var _time := 0.0
var _view := VIEW
var _finger := Vector2.INF
## Going out: the next scene is on its way.
var _gone := false


func _ready() -> void:
	Resident.wishes_shown = false
	Game.quality_changed.connect(_on_quality_changed)
	_on_quality_changed()
	room = Save.room_now if Save.room_now in Save.rooms else "living"
	Save.room_now = room
	_build_shell()
	furnish = HouseFurnish.new()
	furnish.house = self
	add_child(furnish)
	show_look(Save.look_of(room))
	_fill_room()
	for species in _dwellers():
		_add(species)
	hud.setup(self)
	hud.back_pressed.connect(go_back)
	hud.room_pressed.connect(_on_arrow)
	Save.save_game()
	Game.music.play("home_song")
	_place_camera()


# --- the room ---

func _build_shell() -> void:
	_model = (load("res://assets/models/house/room.glb") as PackedScene).instantiate()
	add_child(_model)
	for mesh: MeshInstance3D in _model.find_children("*", "MeshInstance3D"):
		mesh.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		if mesh.name in ["Wall", "Floor"]:
			var paper := StandardMaterial3D.new()
			paper.vertex_color_use_as_albedo = true
			if mesh.name == "Wall":
				paper.albedo_color = Color(1.16, 1.16, 1.14)  # the sun hardly reaches it
			mesh.material_override = paper
			_paper[str(mesh.name).to_lower()] = paper
			continue
		if mesh.name == "Pane":
			_window = ShaderMaterial.new()
			_window.shader = load("res://assets/shaders/window_snow.gdshader")
			mesh.material_override = _window
			continue
		for i in mesh.mesh.get_surface_count():
			var look := mesh.mesh.surface_get_material(i) as StandardMaterial3D
			look.vertex_color_use_as_albedo = true
			if look.resource_name == "blocks":
				look.albedo_texture = load("res://assets/house/blocks.jpg")
			elif look.resource_name == "paint_glow":
				look.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
				if mesh.name == "Ground":  # gets darker in the evening, the lantern does not
					_ground = look.duplicate()
					mesh.set_surface_override_material(i, _ground)
	_lantern = _model.find_child("Lantern", true, false)
	_glow = Furniture.halo(Vector3(0, -float(HousePlan.ROOM.lantern[3]), 0.1), 3.2, Color(1.0, 0.76, 0.36, 0.38), _lantern)
	_lamp = OmniLight3D.new()
	_lamp.light_color = Color("#ffc46b")
	_lamp.omni_range = 4.6
	_lamp.position = Vector3(0, -float(HousePlan.ROOM.lantern[3]) - 0.3, 0.5)
	_lantern.add_child(_lamp)


## Patterns on the walls and the floor: {wall, floor}.
func show_look(look: Dictionary) -> void:
	for part: String in ["wall", "floor"]:
		_paper[part].albedo_texture = load("res://assets/house/%s_%s.jpg" % [part, look[part]])


## Takes the furniture of the last room away and brings that of this one.
func _fill_room() -> void:
	for id: String in pieces.keys():
		remove_piece(id)
	plan.places.clear()
	if is_open():
		for id in Save.pieces_in(room):
			if Catalog.FURNITURE[id].on == "rug" or plan.places.size() < Catalog.ROOM_PIECES:
				_put_saved(id)
	plan.refresh()


## A piece from the save. When it does not fit any more (sizes have changed), it finds a place near by.
func _put_saved(id: String) -> void:
	if not ResourceLoader.exists("res://assets/models/house/%s.glb" % id):
		return
	var piece := add_piece(id, Save.furniture[id])
	var where := plan.nearest(id, Save.furniture[id])
	if where.is_empty():
		remove_piece(id)
		var box := Save.furniture[id].duplicate()
		box.room = ""
		Save.furniture[id] = box
		return
	if not plan.fits(id, Save.furniture[id]):
		Save.furniture[id] = where
	else:
		where = Save.furniture[id]
	piece.stand(where)
	plan.places[id] = where


## A piece in the room, not yet in the plan.
func add_piece(id: String, where: Dictionary) -> Furniture:
	var piece := Furniture.make(id, self)
	pieces[id] = piece
	add_child(piece)
	piece.stand(where)
	plan.tall[id] = piece.box.end.y
	return piece


## Penguins get up first: nobody remembers a piece that is gone.
func remove_piece(id: String) -> void:
	var piece: Furniture = pieces.get(id)
	pieces.erase(id)
	plan.places.erase(id)
	if piece == null:
		return
	piece.clear()
	for who in residents:
		if who.toy == id:
			who.stop()
	piece.hide()
	piece.process_mode = Node.PROCESS_MODE_DISABLED
	piece.queue_free()


func is_open() -> bool:
	return room in Save.rooms


func _on_arrow(side: int) -> void:
	var all := Catalog.ROOMS.keys()
	go_to(all[posmod(all.find(room) + side, all.size())])


## Another room, behind a white flash. A room not bought yet can be seen, dark and empty.
func go_to(id: String) -> void:
	if changing or id == room:
		return
	changing = true
	_finger = Vector2.INF
	furnish.stop()
	Sounds.play(self, "glide", -12.0, 1.3)
	hud.flash_in(0.16)
	await get_tree().create_timer(0.17, false).timeout
	if _gone or not is_inside_tree():
		return
	room = id
	if is_open():
		Save.room_now = id
		Save.save_game()
	show_look(Save.look_of(room))
	_fill_room()
	for who in residents:
		who.stop()
		_set_home(who, is_open())
	_dark = 1.0 if not is_open() else 0.0
	hud.refresh()
	hud.show_name()
	hud.flash(Color.WHITE, 0.4)
	changing = false


## The room is bought: the lights go on.
func buy_room() -> bool:
	if not Save.buy_room(room):
		hud.too_poor()
		return false
	Save.room_now = room
	Save.save_game()
	Sounds.play(self, "buy", -3.0)
	Sounds.play(self, "fanfare", -5.0)
	Sounds.play(self, "cheer", -6.0)
	for i in Toys.NOTES.size():
		Puff.burst(self, Vector3(-3.0 + i * 6.0 / Toys.NOTES.size(), 1.0, randf_range(-1.0, 1.5)), 20, 50.0, 7.5, Toys.NOTES[i], 0.06, 1.5)
	_fill_room()
	for who in residents:
		_set_home(who, true)
		who.steps.append({"trick": "hop"})
	hud.refresh()
	return true


# --- penguins ---

## Who is at home: those not out in the bay first, then visitors.
func _dwellers() -> Array[String]:
	var home := Save.penguins.filter(func(species: String) -> bool: return not species in Save.out)
	home.shuffle()
	var out: Array[String] = []
	out.assign(home.slice(0, MOST))
	var guests := Save.out.duplicate()
	guests.shuffle()
	while out.size() < LEAST and not guests.is_empty():
		out.append(guests.pop_back())
	return out


func _add(species: String) -> void:
	var who := Resident.new()
	who.species = species
	who.pitch = Catalog.PITCH[species]
	who.snow = Save.snow(species)
	who.touch_height = (float(Penguin.SHAPES[species]["head_z"]) + float(Penguin.SHAPES[species]["head"])) / 2.0
	add_child(who)
	who.rotation.y = randf_range(-0.8, 0.8)
	who.bored.connect(plan_for)
	Wear.dress(who, Save.worn(species))
	residents.append(who)
	_set_home(who, true)


## In the room, or out of sight (the room is not bought yet).
func _set_home(who: Resident, here: bool) -> void:
	who.visible = here
	who.process_mode = Node.PROCESS_MODE_INHERIT if here else Node.PROCESS_MODE_DISABLED
	who.position = _free_place() if here else Vector3(0, -60, 0)


func _free_place() -> Vector3:
	var place := Vector3.ZERO
	for i in 10:
		place = plan.random_place()
		if residents.all(func(other: Resident) -> bool: return other.position.distance_to(place) > 1.2):
			break
	return place


## The nearest one with nothing better to do; those playing somewhere else only when there is nobody else.
func free_friend(to: Vector3) -> Resident:
	var best: Resident = null
	var nearest := INF
	for who in residents:
		if not who.visible or who.away:
			continue
		var far := who.position.distance_to(to) + (0.0 if who.toy == "" else 20.0)
		if far < nearest:
			nearest = far
			best = who
	return best


## A bored penguin gets something to do.
func plan_for(who: Resident) -> void:
	who.away = false
	who.toy = ""
	who.stance = "stand"
	if furnish.active:
		furnish.watch(who)
		return
	if who.position.y > 0.02 or not plan.is_free(who.position):  # on a piece, or something has been put on its head
		var down := plan.free_near(who.position)
		who.steps.append({"jump": down, "high": 0.6, "time": 0.5})
		return
	var roll := randf()
	if roll < 0.55 and not pieces.is_empty():
		var free: Array = pieces.values().filter(func(piece: Furniture) -> bool: return piece.free_slot() != null)
		if not free.is_empty() and (free.pick_random() as Furniture).invite(false, who):
			return
	if roll < 0.80:
		var belly := randf() < 0.12
		var way := plan.way(who.position, _free_place())
		if not way.is_empty():
			who.steps.append({"way": way, "stance": "belly" if belly else "stand", "speed": 2.2 if belly else 1.0})
		who.steps.append({"wait": randf_range(0.8, 3.0)})
	elif roll < 0.93:
		var what: String = SHOWS.pick_random() if randf() < 0.6 else ALONE.pick_random()
		who.steps.append({"face": randf_range(-0.3, 0.3)})
		who.steps.append({"trick": what})
		who.steps.append({"wait": randf_range(0.5, 1.5)})
	else:
		who.steps.append({"wait": randf_range(5.0, 9.0), "stance": "nap", "eyes": "sleep"})
		who.steps.append({"trick": "stretch"})


## Those with nothing to do show that they like it.
func cheer(count: int) -> void:
	for who in residents:
		if count > 0 and who.visible and not who.away and who.toy == "":
			count -= 1
			who.stop()
			who.steps.append({"wait": randf_range(0.0, 0.3), "eyes": "happy"})
			who.steps.append({"trick": ["hop", "flap"].pick_random()})


## Penguins on the floor do not walk through each other.
func _keep_apart(delta: float) -> void:
	for a in residents:
		if a.away or not a.on_ground():
			continue
		for b in residents:
			if a == b or b.away and b.position.y > 0.3:
				continue
			var gap := a.position - b.position
			gap.y = 0.0
			if gap.length() < 0.9:
				var to := a.position + (gap.normalized() if gap.length() > 0.01 else Vector3.RIGHT) * delta * 0.7
				if plan.is_free(to):
					a.position = to


# --- every frame ---

func _process(delta: float) -> void:
	_time += delta
	_swing = move_toward(_swing, 0.02, delta * 0.10)
	_lantern.rotation = Vector3(_swing * 0.6 * sin(_time * 1.9), 0, _swing * sin(_time * 2.2))
	_gust = move_toward(_gust, 0.0, delta * 0.6)
	_flow += delta * (1.0 + 7.0 * _gust)
	_window.set_shader_parameter("flow", _flow)
	var night := 1.0 if evening else 0.0
	_dark = lerpf(_dark, maxf(night, 0.0 if is_open() else 1.6), 1.0 - exp(-4.0 * delta))
	_window.set_shader_parameter("dark", minf(_dark, 1.0))
	var tint := Color.WHITE.lerp(DUSK, minf(_dark, 1.0))
	_ground.albedo_color = tint
	_world.background_color = (SKY.srgb_to_linear() * tint.srgb_to_linear()).linear_to_srgb()
	_world.ambient_light_color = DAY.lerp(EVENING, minf(_dark, 1.0))
	_world.ambient_light_energy = 0.62 - 0.12 * _dark
	_sun.light_energy = maxf(0.0, 0.72 - 0.42 * _dark)
	var lit := (1.0 + 0.9 * _dark if is_open() else 0.0) * (1.0 + 0.03 * sin(_time * 7.0))
	_lamp.light_energy = 0.9 * lit
	_glow.visible = is_open()
	_glow.scale = Vector3.ONE * (0.8 + 0.25 * lit)
	_keep_apart(delta)
	var goal := VIEW_FURNISH if furnish.active else VIEW
	if not _view.is_equal_approx(goal):
		_view = _view.lerp(goal, 1.0 - exp(-6.0 * delta))
		_place_camera()


func _place_camera() -> void:
	var tilt := deg_to_rad(TILT)
	camera.transform = Transform3D(Basis(Vector3.RIGHT, -tilt), Vector3(0, _view.x, 0) + Vector3(0, sin(tilt), cos(tilt)) * _view.y)


# --- the player ---

func _unhandled_input(event: InputEvent) -> void:
	if changing or not is_open():
		_finger = Vector2.INF
		return
	var click := event as InputEventMouseButton
	if click and click.button_index != MOUSE_BUTTON_LEFT:
		return
	if furnish.active:
		var move := event as InputEventMouseMotion
		if click:
			if click.pressed:
				furnish.grab(click.position)
			else:
				furnish.drop(click.position)
		elif move:
			furnish.drag(move.position)
		return
	if click and click.pressed:
		_finger = click.position
	elif click and _finger != Vector2.INF:
		if click.position.distance_to(_finger) < 48.0:
			tap(click.position)
		_finger = Vector2.INF


func tap(at: Vector2) -> void:
	var from := camera.project_ray_origin(at)
	var direction := camera.project_ray_normal(at)
	var who := _touched_penguin(from, direction, at)
	if who:
		_pet(who)
		return
	var piece := piece_at(at)
	if piece:
		piece.press()
		piece.play()
		return
	if camera.unproject_position(_lantern.to_global(Vector3(0, -float(HousePlan.ROOM.lantern[3]), 0))).distance_to(at) < 60.0:
		_swing = 0.45
		evening = not evening
		Sounds.play(self, "crystal", -10.0, 0.8 if evening else 1.1)
		return
	if camera.unproject_position(HousePlan.spot("shelf", {"x": HousePlan.ROOM.window[0], "z": HousePlan.ROOM.window[1], "turn": 0}).origin).distance_to(at) < 66.0:
		_gust = 1.0
		Sounds.play(self, "glide", -9.0, 0.8)
		cheer(2)


func _touched_penguin(from: Vector3, direction: Vector3, at: Vector2) -> Resident:
	var best: Resident = null
	var nearest := INF
	for who in residents:
		if not who.visible or who.touch_point(from, direction).is_empty() and (who.away or not who.hit(camera, at)):
			continue
		var far := from.distance_to(who.position)
		if far < nearest:
			nearest = far
			best = who
	return best


## Something nice: a trick, or a giggle when it is just sitting or lying somewhere.
func _pet(who: Resident) -> void:
	MenuBay.hearts(self, who, 4)
	if who.away:
		who.quack()
		if who.stance == "sit":
			who.trick(["wave", "flap"].pick_random())
		return
	who.stop()
	who.steps.append({"face": 0.0})
	who.steps.append({"trick": SHOWS.pick_random()})
	who.steps.append({"wait": 0.6, "eyes": "happy"})
	who.quack()


## The piece under the finger; rugs only when nothing stands there.
func piece_at(at: Vector2) -> Furniture:
	var from := camera.project_ray_origin(at)
	var direction := camera.project_ray_normal(at)
	var best: Furniture = null
	var nearest := INF
	for id in pieces:
		var far := pieces[id].touched(from, direction) + (100.0 if Catalog.FURNITURE[id].on == "rug" else 0.0)
		if far < nearest:
			nearest = far
			best = pieces[id]
	return best


# --- leaving ---

func go_back() -> void:
	if not is_inside_tree() or _gone:
		return
	if hud.close_window():
		return
	if furnish.active:
		furnish.stop()
		return
	_gone = true
	Save.save_game()
	Game.go(Game.ENCLOSURE)


func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_GO_BACK_REQUEST:
		if is_node_ready() and not hud.close_window():
			go_back.call_deferred()  # nothing can be added to the scene while the news goes round
	elif what == NOTIFICATION_APPLICATION_PAUSED:
		Save.save_game()


func _on_quality_changed() -> void:
	_sun.shadow_enabled = Game.shadows()
