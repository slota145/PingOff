class_name Enclosure
extends Node3D
## The ice bay: penguins live here on their own, the player watches, touches and takes care of them.

const WISHES: Array[String] = ["hand", "sponge", "brush", "fish"]
const FISH := preload("res://assets/ui/tool_fish.png")
## Tricks for the player, and what a penguin does for itself.
const SHOWS: Array[String] = ["signature", "signature", "signature", "wave", "dance", "hop", "spin", "flap", "flop"]
const ALONE: Array[String] = ["preen", "scratch", "admire", "sneeze", "slip", "wobble", "stretch"]
## Penguins taken care of come here, close to the camera.
const CARE_SPOT := Vector3(-2.3, 0, 1.0)

@onready var camera: Camera3D = %Camera
@onready var hud: Hud = %Hud
@onready var _sun: DirectionalLight3D = %Sun

var map := BayMap.new()
var residents: Array[Resident] = []
var care: Care
var egg: EggShow
var _camera_rest: Transform3D
var _next_wish := 2.0
var _next_prank := 14.0
var _slide_user: Resident
var _camera_tween: Tween


func _ready() -> void:
	_camera_rest = camera.transform
	Resident.wishes_shown = true
	Game.quality_changed.connect(_on_quality_changed)
	_on_quality_changed()
	for mesh: MeshInstance3D in $Bay.find_children("*", "MeshInstance3D"):
		if mesh.name == "Island":
			(mesh.mesh.surface_get_material(0) as StandardMaterial3D).vertex_color_use_as_albedo = true
	for i in Save.out.size():
		_add(Save.out[i], map.random_place(1 if i % 2 == 0 else 0))
	care = Care.new()
	care.enclosure = self
	add_child(care)
	egg = EggShow.new()
	egg.enclosure = self
	add_child(egg)
	hud.tool_chosen.connect(_on_tool_chosen)
	hud.back_pressed.connect(go_back)
	hud.egg_pressed.connect(open_egg)
	hud.slide_pressed.connect(open_slide)
	hud.herd_changed.connect(refresh_herd)
	hud.set_care(null)
	var waves := Sounds.loop(self, "bay", -8.0)
	waves.play()


func _add(species: String, at: Vector3) -> Resident:
	var who := Resident.new()
	who.species = species
	who.pitch = Catalog.PITCH[species]
	who.touch_height = (float(Penguin.SHAPES[species]["head_z"]) + float(Penguin.SHAPES[species]["head"])) / 2.0
	add_child(who)
	who.position = at
	who.rotation.y = randf_range(-0.8, 0.8)
	who.bored.connect(plan)
	residents.append(who)
	return who


func resident(species: String) -> Resident:
	for who in residents:
		if who.species == species:
			return who
	return null


## Penguins sent to the igloo disappear in a cloud of snow, invited ones come out of one.
func refresh_herd() -> void:
	for who: Resident in residents.duplicate():
		if not who.species in Save.out:
			drops(who.position + Vector3(0, 0.6, 0), 40)
			if who == _slide_user:
				_slide_user = null
			residents.erase(who)
			who.queue_free()
	for species in Save.out:
		if resident(species) == null:
			var who := _add(species, _free_place(randi() % 2))
			drops(who.position + Vector3(0, 0.6, 0), 40)
			who.steps.append({"trick": "hop"})


func _process(delta: float) -> void:
	if egg.active:
		return
	_next_wish -= delta
	if _next_wish <= 0.0:
		_next_wish = randf_range(7.0, 13.0)
		_new_wish()
	_next_prank -= delta
	if _next_prank <= 0.0 and care.who == null:
		_next_prank = randf_range(20.0, 32.0)
		if randf() < 0.5:
			chase()
		else:
			push_into_water()
	_keep_apart(delta)


## Penguins on the ice do not walk through each other, and swimmers keep their distance too.
func _keep_apart(delta: float) -> void:
	for a in residents:
		for b in residents:
			if a == b or a.held or a.swimming() != b.swimming() or (a.away and not a.swimming()) or (b.away and not b.swimming()):
				continue
			var gap := a.position - b.position
			gap.y = 0.0
			if gap.length() < 0.95:
				a.position += (gap.normalized() if gap.length() > 0.01 else Vector3.RIGHT) * delta * 0.8


# --- what penguins do on their own ---

## A bored penguin gets something to do.
func plan(who: Resident) -> void:
	who.away = false
	if who == _slide_user:  # something stopped it on the way to the slide
		_slide_user = null
	if egg.active:
		egg.join(who)
		return
	var land := map.land_at(who.position)
	var roll := randf()
	if roll < 0.34:
		_walk_to(who, _free_place(land), "stand", 1.0)
		who.steps.append({"wait": randf_range(0.8, 3.0)})
	elif roll < 0.46:
		_walk_to(who, _free_place(land), "belly", 2.6)
		who.steps.append({"wait": 0.5})
	elif roll < 0.60:
		_show_off(who)
	elif roll < 0.70:
		who.steps.append({"wait": randf_range(6.0, 11.0), "stance": "nap", "eyes": "sleep"})
		who.steps.append({"trick": "stretch"})
	elif roll < 0.84 and land == 1 and _slide_user == null:
		_slide_down(who)
	else:
		_walk_to(who, map.banks[land][0], "stand", 1.1)
		_swim(who, land, randi() % 2)


## Shows the player something, mostly turned to him; or minds its own feathers.
func _show_off(who: Resident) -> void:
	var what: String = SHOWS.pick_random() if randf() < 0.65 else ALONE.pick_random()
	if what in SHOWS:
		who.steps.append({"face": randf_range(-0.25, 0.25)})
	who.steps.append({"trick": what})
	who.steps.append({"wait": randf_range(0.5, 1.5)})


func _walk_to(who: Resident, to: Vector3, stance: String, speed: float) -> void:
	who.steps.append({"way": map.way(who.position, to), "stance": stance, "speed": speed})


func _free_place(land: int) -> Vector3:
	for i in 8:
		var place := map.random_place(land)
		if care.who != null and place.distance_to(CARE_SPOT) < 3.6:
			continue
		if residents.all(func(other: Resident) -> bool: return other.position.distance_to(place) > 1.2):
			return place
	return map.banks[land][0]


func _slide_down(who: Resident) -> void:
	_slide_user = who
	_walk_to(who, map.climb[0], "stand", 1.3)
	who.steps.append({"call": func() -> void: who.away = true})
	who.steps.append({"way": map.climb, "speed": 0.9})
	who.steps.append({"trick": "flap"})
	who.steps.append({"call": func() -> void:
		Sounds.play(self, "slide", -6.0)
		who.quack()})
	who.steps.append({"way": map.slide, "stance": "belly", "speed": 4.6, "eyes": "happy"})
	who.steps.append({"call": func() -> void: _slide_user = null})
	_in_water(who, randi() % 2)


## From the bank into the water, a few laps, and out on the chosen side.
func _swim(who: Resident, from: int, out: int) -> void:
	who.steps.append({"call": func() -> void: who.away = true})
	who.steps.append({"jump": map.banks[from][1], "high": 0.9})
	_in_water(who, out)


func _in_water(who: Resident, out: int) -> void:
	who.steps.append({"call": func() -> void: splash(who.position)})
	var laps := PackedVector3Array()
	for i in randi_range(2, 4):
		laps.append(Vector3(randf_range(0.6, 2.7), map.water, randf_range(-0.1, 0.9)))
	who.steps.append({"way": laps, "stance": "swim", "speed": 1.5})
	if randf() < 0.6:
		who.steps.append({"wait": randf_range(4.0, 8.0), "stance": "float", "eyes": "happy"})
	who.steps.append({"way": PackedVector3Array([map.banks[out][1]]), "stance": "swim", "speed": 1.5})
	who.steps.append({"jump": map.banks[out][0], "high": 0.8})
	who.steps.append({"call": func() -> void:
		who.away = false
		Sounds.play(self, "shake", -12.0, who.pitch)
		drops(who.position + Vector3(0, 0.6, 0), 14)})
	who.steps.append({"trick": "shake"})


func _free_friends() -> Array[Resident]:
	return residents.filter(func(who: Resident) -> bool: return not who.away and not who.held)


## One penguin runs away with a fish, another runs after it.
func chase() -> bool:
	var friends := _free_friends()
	friends.shuffle()
	for thief in friends:
		for owner_ in friends:
			var land := map.land_at(thief.position)
			if thief == owner_ or map.land_at(owner_.position) != land:
				continue
			thief.stop()
			owner_.stop()
			var way := PackedVector3Array()
			var from := thief.position
			for i in 5:
				var to := map.random_place(land)
				way.append_array(map.way(from, to))
				from = to
			var fish := Sprite3D.new()
			fish.texture = FISH
			fish.pixel_size = 0.0032
			fish.billboard = BaseMaterial3D.BILLBOARD_ENABLED
			thief.part("Jaw").add_child(fish)
			fish.position = Vector3(0, 0, 0.16)
			thief.carried = fish
			thief.steps.append({"way": way, "speed": 2.5, "eyes": "happy"})
			thief.steps.append({"call": fish.queue_free})
			thief.steps.append({"trick": "flop"})
			var after := map.way(owner_.position, thief.position)
			after.append_array(way)
			owner_.steps.append({"call": owner_.quack})
			owner_.steps.append({"trick": "flap"})
			owner_.steps.append({"way": after, "speed": 2.35})
			owner_.steps.append({"trick": "wobble"})
			return true
	return false


## The classic: one admires the sea, the other comes from behind...
func push_into_water() -> bool:
	var friends := _free_friends()
	friends.shuffle()
	for dreamer in friends:
		for joker in friends:
			var land := map.land_at(dreamer.position)
			if dreamer == joker or map.land_at(joker.position) != land:
				continue
			dreamer.stop()
			joker.stop()
			var edge := map.banks[land][0]
			var out := (map.banks[land][1] - edge).normalized()
			_walk_to(dreamer, edge, "stand", 1.3)
			dreamer.steps.append({"way": PackedVector3Array([edge + Vector3(out.x, 0, out.z) * 0.15])})
			dreamer.steps.append({"wait": 30.0})
			var behind := edge - Vector3(out.x, 0, out.z) * 2.0
			_walk_to(joker, behind, "stand", 1.0)
			joker.steps.append({"wait": 1.8})
			joker.steps.append({"way": PackedVector3Array([edge - Vector3(out.x, 0, out.z) * 0.75]), "speed": 3.2})
			joker.steps.append({"call": func() -> void:
				if dreamer.held or dreamer.position.distance_to(edge) > 1.0:
					return
				dreamer.stop()
				dreamer.quack()
				_swim(dreamer, land, land)})
			joker.steps.append({"trick": "flop"})
			return true
	return false


# --- wishes ---

func _new_wish() -> void:
	var wishing := residents.filter(func(who: Resident) -> bool: return who.wish != "").size()
	var free := _free_friends().filter(func(who: Resident) -> bool: return who.wish == "")
	if wishing >= (2 if residents.size() < 7 else 3) or free.is_empty():
		return
	# Kaniek asks first, and first of all for a caress
	var who: Resident = residents[0] if Save.love.is_empty() and residents[0] in free else free.pick_random()
	who.make_wish("hand" if Save.love.is_empty() else WISHES.pick_random())


# --- the player ---

func _unhandled_input(event: InputEvent) -> void:
	if care.who != null or egg.active:
		return
	var click := event as InputEventMouseButton
	if click == null or not click.pressed or click.button_index != MOUSE_BUTTON_LEFT:
		return
	var from := camera.project_ray_origin(click.position)
	var direction := camera.project_ray_normal(click.position)
	var nearest: Resident = null
	for who in residents:
		# the bubble counts too: children aim at it
		var bubble := who.wish != "" and camera.unproject_position(who.bubble.global_position).distance_to(click.position) < 48.0
		if (bubble or who.hit(camera, click.position) or not who.touch_point(from, direction).is_empty()) \
				and (nearest == null or who.position.z > nearest.position.z):
			nearest = who
	if nearest:
		start_care(nearest, nearest.wish if nearest.wish != "" else "hand")


## A tool tapped with nobody chosen: goes to the penguin that wishes for it, or to Kaniek.
func _on_tool_chosen(tool: String) -> void:
	if care.who != null:
		care.choose(tool)
		return
	var who := residents[0]
	for other in residents:
		if other.wish == tool:
			who = other
	start_care(who, tool)


## The big egg button.
func open_egg() -> void:
	if care.who != null or egg.active:
		return
	var prize := Save.buy_egg()
	if prize.is_empty():
		hud.too_poor()
		return
	Resident.wishes_shown = false
	hud.set_show(true)
	egg.start(prize)


## The belly slide button.
func open_slide() -> void:
	if care.who != null or egg.active:
		return
	Save.save_game()
	get_tree().change_scene_to_file(Game.SLIDE)


## Called by the show when the player has admired the new penguin.
func egg_finished() -> void:
	Resident.wishes_shown = true
	hud.set_show(false)
	move_camera(_camera_rest, 34.0)
	refresh_herd()


func start_care(who: Resident, tool: String) -> void:
	if who == _slide_user:
		_slide_user = null
	who.stop()
	who.quack()
	# the others make room with great leaps
	for other in residents:
		if other != who and not other.away and other.position.distance_to(CARE_SPOT) < 3.6:
			other.stop()
			other.steps.append({"jump": map.random_place(0), "high": 2.2, "time": 0.9})
	var spot := CARE_SPOT
	spot.y = map.height_at(spot)
	care.start(who, spot, tool)
	var far := 2.0 + who.tall() * 1.45
	var at := spot + Vector3(0, who.tall() * 0.62 + 0.25, far)
	move_camera(Transform3D(Basis.IDENTITY, at).looking_at(spot + Vector3(0, who.tall() * 0.47, 0)), 40.0)
	Resident.wishes_shown = false
	hud.set_care(who)


## Android back button and the arrow: from care to the enclosure, from the enclosure to the menu.
func go_back() -> void:
	if egg.active:
		egg.finish()
	elif care.who != null:
		care.finish()
		Resident.wishes_shown = true
		hud.set_care(null)
		move_camera(_camera_rest, 34.0)
	else:
		Save.save_game()
		get_tree().change_scene_to_file(Game.MAIN_MENU)


func move_camera(to: Transform3D, fov: float, time := 0.8) -> void:
	if _camera_tween:
		_camera_tween.kill()
	_camera_tween = create_tween().set_parallel().set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN_OUT)
	_camera_tween.tween_property(camera, "transform", to, time)
	_camera_tween.tween_property(camera, "fov", fov, time)


## Coins for care: more when the penguin wished for just that.
func reward(who: Resident, tool: String) -> void:
	var wished := who.wish == tool
	if wished:
		who.make_wish("")
		_next_wish = maxf(_next_wish, 4.0)
	var coins := 10 if wished else 3
	Save.add_love(who.species)
	Save.add_coins(coins)
	Save.save_game()
	Sounds.play(self, "success", -6.0)
	hud.coins_from(camera.unproject_position(who.global_position + Vector3(0, who.tall() * 0.6, 0)), coins)
	hud.refresh_love(who)


func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_GO_BACK_REQUEST:
		if not hud.close_window():
			go_back()
	elif what == NOTIFICATION_APPLICATION_PAUSED:
		Save.save_game()


# --- water ---

func splash(at: Vector3) -> void:
	Sounds.play(self, "splash", -9.0, randf_range(0.9, 1.1))
	drops(Vector3(at.x, map.water + 0.1, at.z), 30)


func drops(at: Vector3, amount: int, spread := 40.0, speed := 3.4, color := Color("#dff8ff")) -> void:
	Puff.burst(self, at, amount, spread, speed, color)


func _on_quality_changed() -> void:
	_sun.shadow_enabled = Game.shadows()
