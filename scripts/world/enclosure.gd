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

var map: BayMap
var residents: Array[Resident] = []
var care: Care
var egg: EggShow
var toys: Toys
var treasure: Treasure
var island: Island
var tracks: Tracks
var minis: Array[Mini] = []
var pets: Array[Pet] = []
var _pets_away: Dictionary[String, Pet] = {}
var decor: Decor
## Penguins in the igloo that have been in the bay today.
var _asleep: Dictionary[String, Resident] = {}
## The camera goes along with this penguin (out of the cannon).
var follow: Resident
## Something is just arriving from the shop: no touching.
var building := false
var _land: Node3D
## Where the camera looks, left and right, and where it is going.
var _pan := 0.0
var _pan_goal := 0.0
## The same into the depth (z): the big island has three rows.
var _deep := 0.0
var _deep_goal := 0.0
var _finger := Vector2.INF
var _dragging := false
var _camera_rest: Transform3D
var _next_wish := 2.0
## The fish under the finger has been eaten: the next one has to be taken from the button.
var _fish_gone := false
var _hungry: Resident
var _next_prank := 14.0
var _slide_user: Resident
var _camera_tween: Tween


func _ready() -> void:
	_camera_rest = camera.transform
	Resident.wishes_shown = true
	Game.quality_changed.connect(_on_quality_changed)
	_on_quality_changed()
	map = BayMap.new(Save.bay)
	_land = _make_land()
	island = Island.new()
	island.enclosure = self
	add_child(island)
	island.setup()
	_show_shore()
	tracks = Tracks.new()
	tracks.enclosure = self
	add_child(tracks)
	for i in Save.out.size():
		var at := map.random_place(1 if i % 2 == 0 else 0)
		if i > 0 and not island.places.is_empty() and randf() < 0.5:
			at = (island.places.values().pick_random() as Place).map.random_place(0)
		_add(Save.out[i], at)
	care = Care.new()
	care.enclosure = self
	add_child(care)
	egg = EggShow.new()
	egg.enclosure = self
	add_child(egg)
	refresh_snow()
	toys = Toys.new()
	toys.enclosure = self
	add_child(toys)
	decor = Decor.new()
	decor.enclosure = self
	add_child(decor)
	refresh_pets()
	Save.new_day()
	treasure = Treasure.new()
	treasure.enclosure = self
	add_child(treasure)
	hud.treasure_pressed.connect(func() -> void: treasure.show_place())
	hud.tool_chosen.connect(_on_tool_chosen)
	hud.fish_dragged.connect(_on_fish)
	hud.wear_chosen.connect(_on_wear)
	hud.back_pressed.connect(go_back)
	hud.egg_pressed.connect(open_egg)
	hud.game_chosen.connect(open_game)
	hud.house_pressed.connect(open_house)
	hud.menu_pressed.connect(to_menu)
	hud.herd_changed.connect(refresh_herd)
	hud.bay_bought.connect(grow)
	hud.toy_bought.connect(new_toy)
	hud.toy_chosen.connect(show_toy)
	hud.look_pressed.connect(look)
	hud.place_chosen.connect(show_place)
	hud.number_pressed.connect(func() -> void: care.show_number())
	hud.set_care(null)
	_invite_home()
	if not Save.sorry:
		_say_sorry()
	var waves := Sounds.loop(self, "bay", -8.0)
	waves.play()
	Game.music.play("island_song")


## Once, after the update: coins for those lost on the slide.
func _say_sorry() -> void:
	Save.sorry = true
	if Save.eggs == 0:
		return
	Save.add_coins(Save.SORRY)
	Save.save_game()
	await get_tree().create_timer(1.2, false).timeout
	Sounds.play(self, "success", -4.0)
	hud.coins_from(get_viewport().get_visible_rect().size / 2.0, Save.SORRY)


## The model of the bay in its present size.
func _make_land() -> Node3D:
	var land: Node3D = (load(BayMap.file(mini(Save.bay, 2), ".glb")) as PackedScene).instantiate()
	for mesh: MeshInstance3D in land.find_children("*", "MeshInstance3D"):
		if mesh.name == "Island":
			(mesh.mesh.surface_get_material(0) as StandardMaterial3D).vertex_color_use_as_albedo = true
	add_child(land)
	return land


func _show_shore() -> void:
	var water: ShaderMaterial = (($Sea as MeshInstance3D).mesh as PlaneMesh).material
	if island.places.is_empty():
		water.set_shader_parameter("shore", load(BayMap.file(map.bay, "_shore.png")))
		water.set_shader_parameter("size", Vector2.ONE * map.shore_size)
	else:
		water.set_shader_parameter("shore", island.shore())
		water.set_shader_parameter("size", Vector2(Island.SHORE) * Island.DOT)


func _add(species: String, at: Vector3) -> Resident:
	if _asleep.has(species):
		var back := _asleep[species]
		_asleep.erase(species)
		back.process_mode = Node.PROCESS_MODE_INHERIT
		back.position = at
		back.show()
		back.snow = Save.snow(species)
		Wear.dress(back, Save.worn(species))
		residents.append(back)
		return back
	var who := Resident.new()
	who.species = species
	who.pitch = Catalog.PITCH[species]
	who.snow = Save.snow(species)
	who.showing.connect(_admire)
	who.touch_height = (float(Penguin.SHAPES[species]["head_z"]) + float(Penguin.SHAPES[species]["head"])) / 2.0
	add_child(who)
	who.position = at
	who.rotation.y = randf_range(-0.8, 0.8)
	who.bored.connect(plan)
	Wear.dress(who, Save.worn(species))
	residents.append(who)
	return who


## After an egg or a change in the herd: snow stars, and the tiny ones that belong to them.
func refresh_snow() -> void:
	for mini: Mini in minis.duplicate():
		if not is_instance_valid(mini.who) or not mini.who in residents:
			drops(mini.position + Vector3(0, 0.3, 0), 20)
			minis.erase(mini)
			if is_instance_valid(mini.who):
				mini.who.mini = null
			mini.queue_free()
	for who in residents:
		who.snow = Save.snow(who.species)
		if who.snow >= 3 and who.mini == null:
			var mini := Mini.new()
			mini.species = who.species
			mini.pitch = who.pitch
			mini.who = who
			mini.enclosure = self
			who.mini = mini
			minis.append(mini)
			add_child(mini)
			Wear.dress(mini, Save.worn(who.species))


## Every animal friend of the player lives here; the fresh one jumps out of the place of the egg.
func refresh_pets(fresh := "") -> void:
	var here := Save.out_things("pet")
	for pet: Pet in pets.duplicate():
		if not pet.id in here:
			_pet_away(pet)
	for id in Save.owned("pet"):
		if not id in here:
			continue
		if _pets_away.has(id):  # back from its rest
			var pet := _pets_away[id]
			_pets_away.erase(id)
			pets.append(pet)
			pet.process_mode = Node.PROCESS_MODE_INHERIT
			pet.show()
			if not pet.swimmer:
				pet.position = map.free_near(pet.position)
			drops(pet.position + Vector3(0, 0.4, 0), 40)
		elif not pets.any(func(pet: Pet) -> bool: return pet.id == id):
			var pet := Pet.make(id, self)
			pets.append(pet)
			add_child(pet)
			if id == fresh:
				pet.arrive(EggShow.SPOT)


## The player has put an animal away: like the penguins it is only out of sight, never deleted.
func _pet_away(pet: Pet) -> void:
	pets.erase(pet)
	drops(pet.position + Vector3(0, 0.4, 0), 40)
	var buddy := pet as Buddy
	if buddy:
		buddy.begin("idle", 1.0)
	for who in toys.users(pet.id):
		who.stop()
		if not who.held:
			who.steps.append({"jump": map.free_near(who.position), "high": 0.6})
	pet.hide()
	pet.process_mode = Node.PROCESS_MODE_DISABLED
	_pets_away[pet.id] = pet


## Changed in the wardrobe.
func redress(species: String) -> void:
	var who := resident(species)
	if who:
		Wear.dress(who, Save.worn(species))
		if who.mini:
			Wear.dress(who.mini, Save.worn(species))


## A big number: those around turn to it and cheer.
func _admire(star: Penguin) -> void:
	if care.who != null or egg.active or building:
		return
	for other in _free_friends(true):
		var to := star.position - other.position
		if other != star and to.length() < 4.5 and not other.busy and not other.steps.is_empty() and other.steps[0].has("way"):
			other.stop()
			other.steps.append({"face": atan2(to.x, to.z)})
			other.steps.append({"trick": ["hop", "flap"].pick_random()})
			other.steps.append({"trick": "hop"})


## The map of the land under this point.
func ground(at: Vector3) -> BayMap:
	var place := island.at(at)
	return place.map if place else map


func resident(species: String) -> Resident:
	for who in residents:
		if who.species == species:
			return who
	return null


## Penguins sent to the igloo disappear in a cloud of snow, invited ones come out of one.
## Out of sight, but never deleted while the bay lives: a toy, a place or a friend may still remember it, and on a phone touching a deleted
## penguin closes the whole game.
func _to_igloo(who: Resident) -> void:
	residents.erase(who)
	who.stop()
	who.make_wish("")
	who.held = false
	who.bubble.hide()
	who.hide()
	who.position = Vector3(0, -60, 0)
	who.process_mode = Node.PROCESS_MODE_DISABLED
	_asleep[who.species] = who


func refresh_herd() -> void:
	for who: Resident in residents.duplicate():
		if not who.species in Save.out:
			drops(who.position + Vector3(0, 0.6, 0), 40)
			if who == _slide_user:
				_slide_user = null
			_to_igloo(who)
	for species in Save.out:
		if resident(species) == null:
			var who := _add(species, _free_place(randi() % 2))
			drops(who.position + Vector3(0, 0.6, 0), 40)
			who.steps.append({"trick": "hop"})
	refresh_snow()
	refresh_pets()
	var things := Save.out_things("decor")
	if things.size() != decor.pieces.size() or things.any(func(id: String) -> bool: return not decor.pieces.has(id)):
		decor.choose()


func _process(delta: float) -> void:
	_move_view(delta)
	var middle := looking_at()
	for who in residents:
		who.unseen = not island.places.is_empty() and not who.held and who.position.distance_to(middle) > 19.0
	if egg.active or building:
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


## Penguins on the ice do not walk through each other (nor through somebody playing), and swimmers keep their distance too.
func _keep_apart(delta: float) -> void:
	for a in residents:
		for b in residents:
			if a == b or a.held or a.swimming() != b.swimming() or (a.away and not a.swimming()) or (b.away and not b.swimming() and absf(a.position.y - b.position.y) > 0.3):
				continue
			var gap := a.position - b.position
			gap.y = 0.0
			if gap.length() < 0.95:
				a.position += (gap.normalized() if gap.length() > 0.01 else Vector3.RIGHT) * delta * 0.8


# --- what penguins do on their own ---

## A bored penguin gets something to do.
func plan(who: Resident) -> void:
	who.away = false
	who.toy = ""
	if who == _slide_user:  # something stopped it on the way to the slide
		_slide_user = null
	if egg.active and island.at(who.position) == null:
		egg.join(who)
		return
	var place := island.at(who.position)
	if place:
		_plan_in_place(who, place)
		return
	if randf() < 0.22 and _travel(who):
		return
	var land := map.land_at(who.position)
	var toy := toys.tempting(land) if care.who == null else ""
	if toy != "" and randf() < 0.35:
		toys.invite(who, toy)
		return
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


## On the big island: play here, look round, or go somewhere else.
func _plan_in_place(who: Resident, place: Place) -> void:
	var roll := randf()
	if roll < 0.45 and place.tempting():
		place.invite(who)
	elif roll < 0.60 and _travel(who):
		pass
	elif roll < 0.82:
		var belly := randf() < 0.3
		who.steps.append({"way": place.map.way(who.position, place.map.random_place(0)), "stance": "belly" if belly else "stand", "speed": 2.4 if belly else 1.0})
		who.steps.append({"wait": randf_range(0.5, 2.5)})
	elif roll < 0.94:
		_show_off(who)
	else:
		who.steps.append({"wait": randf_range(6.0, 11.0), "stance": "nap", "eyes": "sleep"})
		who.steps.append({"trick": "stretch"})


## A walk to another place, or back to the bay. False = there is nowhere to go.
func _travel(who: Resident) -> bool:
	var goals := island.reachable(who.position)
	if goals.is_empty():
		return false
	if island.at(who.position) and randf() < 0.4:  # home
		var home := island.way(who.position, _free_place(randi() % 2))
		if not home.is_empty():
			who.steps.append({"way": home, "speed": 1.3})
			return true
	var place := island.places[goals[mini(randi() % goals.size(), randi() % goals.size())]]  # rather the near ones
	who.steps.append({"way": island.way(who.position, place.map.random_place(0)), "speed": 1.3})
	who.steps.append({"call": func() -> void:
		if place.tempting() and randf() < 0.7:
			place.invite(who)})
	return true


## Shows the player something, mostly turned to him; or minds its own feathers.
func _show_off(who: Resident) -> void:
	var what: String = SHOWS.pick_random() if randf() < 0.65 else ALONE.pick_random()
	if what in SHOWS:
		who.steps.append({"face": randf_range(-0.25, 0.25)})
	who.steps.append({"trick": what})
	who.steps.append({"wait": randf_range(0.5, 1.5)})


func _walk_to(who: Resident, to: Vector3, stance: String, speed: float) -> void:
	who.steps.append({"way": island.way(who.position, to), "stance": stance, "speed": speed})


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
		laps.append(Vector3(randf_range(map.laps.position.x, map.laps.end.x), map.water, randf_range(map.laps.position.y, map.laps.end.y)))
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


## Those in the bay with nothing better to do; with everywhere also those on the big island.
func _free_friends(everywhere := false) -> Array[Resident]:
	return residents.filter(func(who: Resident) -> bool:
		return not who.away and not who.held and who.toy == "" and (everywhere or island.at(who.position) == null))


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
				if not is_instance_valid(dreamer) or dreamer.held or dreamer.position.distance_to(edge) > 1.0:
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
	var free := _free_friends(true).filter(func(who: Resident) -> bool: return who.wish == "")
	if wishing >= (2 if residents.size() < 7 else 3 if residents.size() < 11 else 4) or free.is_empty():
		return
	# Kaniek asks first, and first of all for a caress
	var who: Resident = residents[0] if Save.love.is_empty() and residents[0] in free else free.pick_random()
	var wants := WISHES.filter(who.needs)
	if Save.love.is_empty():
		who.make_wish("hand")
	elif not wants.is_empty():
		who.make_wish(wants.pick_random())


# --- the player ---

## A tap touches, a drag looks around the bay (when it has grown).
func _unhandled_input(event: InputEvent) -> void:
	if care.who != null or egg.active or building:
		_finger = Vector2.INF
		return
	var click := event as InputEventMouseButton
	if click and click.button_index == MOUSE_BUTTON_LEFT:
		if click.pressed:
			_finger = click.position
			_dragging = false
		elif _finger != Vector2.INF:
			_finger = Vector2.INF
			if not _dragging:
				tap(click.position)
	var move := event as InputEventMouseMotion
	if move and _finger != Vector2.INF:
		_dragging = _dragging or move.position.distance_to(_finger) > 24.0
		if _dragging:
			follow = null
			var metre := camera.unproject_position(Vector3(_pan + 1.0, 0, _deep)).x - camera.unproject_position(Vector3(_pan, 0, _deep)).x
			_pan_goal = clampf(_pan_goal - move.relative.x / metre, _pan_limit(-1), _pan_limit(1))
			_deep_goal = clampf(_deep_goal - move.relative.y / metre * 1.5, _deep_limit(-1), _deep_limit(1))


func tap(at: Vector2) -> void:
	if toys.pop_at(camera, at):
		return
	for mini in minis:
		if mini.visible and mini.hit(camera, at):
			mini.poke()
			MenuBay.hearts(self, mini, 3)
			return
	var from := camera.project_ray_origin(at)
	var direction := camera.project_ray_normal(at)
	var nearest: Resident = null
	for who in residents:
		if who.away and who.toy != "":  # let it play
			continue
		# the bubble counts too: children aim at it
		var bubble := who.wish != "" and camera.unproject_position(who.bubble.global_position).distance_to(at) < 48.0
		if (bubble or who.hit(camera, at) or not who.touch_point(from, direction).is_empty()) \
				and (nearest == null or who.position.z > nearest.position.z):
			nearest = who
	if nearest:
		start_care(nearest, nearest.wish if nearest.wish != "" else "hand")
		return
	for pet in pets:
		if pet.hit(camera, at):
			pet.poke()
			return
	if treasure.at_point(camera, at):
		treasure.dig()
		return
	var toy := toys.at_point(camera, at)
	if toy != "":
		toys.play(toy)
		return
	var thing := decor.at_point(camera, at)
	if thing != "":
		decor.play(thing)
		return
	for id in island.places:
		if island.places[id].hit(camera, at):
			island.places[id].play()
			return
	if _igloo_at(at):
		open_house()


# --- the ice house in the igloo ---

const IGLOO := Vector3(4.6, 0.55, -2.4)

## A picture above the igloo until the player has been inside.
var _invitation: Sprite3D


func _invite_home() -> void:
	if Save.room_now != "":
		return
	_invitation = Sprite3D.new()
	_invitation.texture = load("res://assets/ui/wish_house.png")
	_invitation.pixel_size = 0.0052
	_invitation.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	_invitation.no_depth_test = true
	_invitation.position = IGLOO + Vector3(0, 2.1, 0)
	add_child(_invitation)
	var sway := _invitation.create_tween().set_loops()
	sway.tween_property(_invitation, "position:y", IGLOO.y + 2.25, 0.7).set_trans(Tween.TRANS_SINE)
	sway.tween_property(_invitation, "position:y", IGLOO.y + 2.05, 0.7).set_trans(Tween.TRANS_SINE)


func _igloo_at(at: Vector2) -> bool:
	if _invitation and camera.unproject_position(_invitation.position).distance_to(at) < 62.0:
		return true
	var middle := camera.unproject_position(IGLOO)
	return middle.distance_to(at) < maxf(56.0, middle.distance_to(camera.unproject_position(IGLOO + camera.basis.x * 1.45)))


## A tap on the igloo goes inside.
func open_house() -> void:
	if care.who != null or egg.active or building or treasure.digging:
		return
	building = true  # no more touching
	Save.save_game()
	Sounds.play(self, "click", -4.0)
	hud.flash_in(0.28)
	move_camera(Transform3D(camera.basis, IGLOO + camera.basis.z * 4.6), camera.fov, 0.3)
	await get_tree().create_timer(0.3, false).timeout
	if is_inside_tree():
		Game.go(Game.HOUSE)


# --- looking around ---

## How far the camera may go to the left (-1) or to the right (1).
func _pan_limit(side: int) -> float:
	var end := minf(0.0, map.left + 8.6) if side < 0 else maxf(0.0, map.right - 8.6)
	for id in island.places:
		end = minf(end, island.places[id].position.x) if side < 0 else maxf(end, island.places[id].position.x)
	return end


## How far it may go to the back (-1) or to the front (1).
func _deep_limit(side: int) -> float:
	var end := 0.0
	for id in island.places:
		end = minf(end, island.places[id].position.z) if side < 0 else maxf(end, island.places[id].position.z)
	return end


## The point in the middle of the view.
func looking_at() -> Vector3:
	return Vector3(_pan, 0, _deep)


## The arrows at the edges of the screen: one bay further.
func look(side: int) -> void:
	follow = null
	_pan_goal = clampf(_pan_goal + side * 8.0, _pan_limit(-1), _pan_limit(1))


## The camera goes there.
func look_at_place(x: float) -> void:
	follow = null
	_deep_goal = 0.0
	_pan_goal = clampf(x, _pan_limit(-1), _pan_limit(1))


func rest_view() -> Transform3D:
	# before something tall the camera steps back and looks up a little
	var up := 0.0
	for id in island.places:
		var place := island.places[id]
		var near := 1.0 - smoothstep(2.0, 9.0, Vector2(place.position.x - _pan, place.position.z - _deep).length())
		up = maxf(up, near * clampf((place.tall - 3.0) / 4.0, 0.0, 1.3))
	var there := _camera_rest.translated(Vector3(_pan, 0, _deep) + _camera_rest.basis.z * 2.8 * up)
	return there.rotated_local(Vector3.RIGHT, deg_to_rad(5.5) * up)


func _move_view(delta: float) -> void:
	hud.show_arrows(_pan_goal - _pan_limit(-1) > 1.5, _pan_limit(1) - _pan_goal > 1.5)
	if care.who != null or egg.active or treasure.digging or (_camera_tween and _camera_tween.is_running()):
		return
	if follow:
		if is_instance_valid(follow) and follow.toy != "":
			_pan_goal = clampf(follow.position.x, _pan_limit(-1), _pan_limit(1))
		else:
			follow = null
	_pan = lerpf(_pan, _pan_goal, 1.0 - exp(-(4.0 if follow else 9.0) * delta))
	_deep = lerpf(_deep, _deep_goal, 1.0 - exp(-9.0 * delta))
	camera.transform = rest_view()


# --- from the shop ---

## From the map: the camera flies there (over the whole island, but not for long).
func show_place(id: String) -> void:
	follow = null
	var to := Catalog.place_middle(id) if id != "bay" else Vector3.ZERO
	_pan_goal = clampf(to.x, _pan_limit(-1), _pan_limit(1))
	_deep_goal = clampf(to.z, _deep_limit(-1), _deep_limit(1))


## A new place of the big island comes out of the sea, and then its bridges.
func _grow_place() -> void:
	building = true
	hud.set_show(true)
	Resident.wishes_shown = false
	var id := Catalog.step_name(Save.bay)
	var place := island.add(id)
	place.position.y = -9.0
	show_place(id)
	var middle := Catalog.place_middle(id)
	move_camera(_camera_rest.translated(Vector3(middle.x, 1.6, middle.z + 2.4)), 36.0, 1.3)
	await get_tree().create_timer(1.3, false).timeout
	_pan = _pan_goal
	_deep = _deep_goal
	Sounds.play(self, "rise", 0.0)
	var up := create_tween()
	up.tween_property(place, "position:y", 0.0, 3.0).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	for i in 14:
		var a := randf() * TAU
		drops(middle + Vector3(cos(a) * 5.4, map.water + 0.2, sin(a) * 4.6), 34, 35.0, 6.5)
		camera.h_offset = randf_range(-0.07, 0.07)
		camera.v_offset = randf_range(-0.07, 0.07)
		await get_tree().create_timer(0.2, false).timeout
	camera.h_offset = 0.0
	camera.v_offset = 0.0
	await get_tree().create_timer(0.25, false).timeout
	island.refresh_ways()
	_show_shore()
	for bridge in island.bridges_of(id):  # they fall into place one after another
		var there := bridge.position
		bridge.position.y += 5.0
		bridge.create_tween().tween_property(bridge, "position", there, 0.5).set_trans(Tween.TRANS_BOUNCE).set_ease(Tween.EASE_OUT)
		Sounds.play(self, "egg_land", -10.0, 1.4)
	Sounds.play(self, "fanfare", -4.0)
	Sounds.play(self, "cheer", -4.0)
	for i in 10:
		drops(middle + Vector3(-4.0 + i * 0.9, 1.0, randf_range(1.0, 3.0)), 22, 50.0, 8.0, Toys.NOTES[i % Toys.NOTES.size()])
	refresh_herd()
	place.play()
	await get_tree().create_timer(3.0, false).timeout
	_built()


## A new piece of land comes out of the sea.
func grow() -> void:
	if Save.bay > 2:
		_grow_place()
		return
	building = true
	hud.set_show(true)
	Resident.wishes_shown = false
	var side := 1 if Save.bay == 1 else -1
	var old := _land
	_land = _make_land()  # inside the old one until it is up
	_land.position.y = -3.6
	var new_map := BayMap.new(Save.bay)
	_pan_goal = side * 7.6
	_pan = _pan_goal
	_deep_goal = 0.0
	_deep = 0.0
	var back := _camera_rest.translated(Vector3(_pan, 1.6, 2.4))
	move_camera(back, 36.0, 1.1)
	await get_tree().create_timer(1.0, false).timeout
	Sounds.play(self, "rise", 0.0)
	var up := create_tween()
	up.tween_property(_land, "position:y", 0.0, 3.0).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	for i in 14:
		var at := Vector3(side * randf_range(8.5, 16.0), 0, randf_range(-3.5, 3.2))
		drops(Vector3(at.x, map.water + 0.2, at.z), 34, 35.0, 6.5)
		camera.h_offset = randf_range(-0.07, 0.07)
		camera.v_offset = randf_range(-0.07, 0.07)
		await get_tree().create_timer(0.2, false).timeout
	camera.h_offset = 0.0
	camera.v_offset = 0.0
	await get_tree().create_timer(0.25, false).timeout
	map = new_map
	_show_shore()
	old.queue_free()
	toys.refresh()
	decor.refresh()
	treasure.settle()
	Sounds.play(self, "fanfare", -4.0)
	Sounds.play(self, "cheer", -4.0)
	for i in 10:
		drops(Vector3(side * (8.5 + i * 0.8), 1.0, randf_range(-3.0, 2.0)), 22, 50.0, 8.0, Toys.NOTES[i % Toys.NOTES.size()])
	refresh_herd()
	# the bravest ones look at it at once
	var brave := _free_friends()
	brave.shuffle()
	for who: Resident in brave.slice(0, 4):
		who.stop()
		var to := map.free_near(Vector3(side * randf_range(9.5, 13.0), 0, randf_range(-2.0, 1.8)))
		who.steps.append({"jump": to, "high": 3.0, "time": 1.2})
		who.steps.append({"face": randf_range(-0.3, 0.3)})
		who.steps.append({"trick": ["dance", "hop", "flap", "spin"].pick_random()})
	await get_tree().create_timer(3.0, false).timeout
	_built()


## A toy falls from the sky, and somebody tries it at once.
func new_toy(toy: String) -> void:
	building = true
	hud.set_show(true)
	look_at_place(Catalog.TOYS[toy].at.x)
	await get_tree().create_timer(0.7, false).timeout
	toys.drop(toy)
	for who in residents:  # nobody stands where it falls
		if not who.away and not map.is_free(who.position):
			who.stop()
			who.steps.append({"jump": map.free_near(who.position), "high": 0.8})
	await get_tree().create_timer(1.7, false).timeout
	_built()
	toys.play(toy)


func treasure_finished() -> void:
	_built()


func _built() -> void:
	building = false
	Resident.wishes_shown = true
	hud.set_show(false)
	move_camera(rest_view(), 34.0)


## Tapped in the shop: where is it?
func show_toy(toy: String) -> void:
	look_at_place(Catalog.TOYS[toy].at.x)
	toys.play(toy)


## A tool tapped with nobody chosen: goes to the penguin that wishes for it, or to Kaniek; on the big island to the nearest one.
func _on_tool_chosen(tool: String) -> void:
	if care.who != null:
		care.choose(tool)
		return
	var who := residents[0]
	var here := residents.filter(func(other: Resident) -> bool: return other.position.distance_to(looking_at()) < 8.0 and not other.away)
	if not island.places.is_empty() and not here.is_empty() and not who in here:
		who = here.pick_random()
	for other in residents:
		if other.wish == tool and (island.places.is_empty() or other in here):
			who = other
	start_care(who, tool)


## A fish pulled out of its button: carried under the finger to any penguin, close up or in the bay.
func _on_fish(at: Vector2, held: bool) -> void:
	if egg.active or building:
		hud.hide_tool()
		return
	if care.who != null:
		care.carry_fish(at, held)
		return
	if not _fish_gone:
		var near: Resident = null
		var nearest := 150.0
		for who in residents:
			var far := camera.unproject_position(who.beak_position()).distance_to(at)
			if not who.away and not who.held and far < nearest:
				near = who
				nearest = far
		if _hungry != near:
			_forget_fish()
			_hungry = near
		if near:
			near.beak = 1.0
			var offset := (at - camera.unproject_position(near.beak_position())) / 200.0
			near.watch = Vector2(clampf(offset.x, -0.6, 0.6), clampf(-offset.y, -0.4, 0.4))
			if nearest < 60.0 or not held:
				_eat(near)
				_fish_gone = true
	if held and not _fish_gone:
		hud.carry("fish", at)
	else:
		hud.hide_tool()
	if not held:
		_fish_gone = false
		_forget_fish()


func _forget_fish() -> void:
	if is_instance_valid(_hungry) and not _hungry.held:
		_hungry.beak = 0.0
		_hungry.watch = Vector2.INF
	_hungry = null


## One fish in passing: enough for a hungry penguin.
func _eat(who: Resident) -> void:
	_forget_fish()
	var wished := who.wish == "fish"
	who.stop()
	who.steps.append({"trick": "hop"})
	Sounds.play(self, "munch", -5.0, who.pitch)
	MenuBay.hearts(self, who, 3)
	who.cared["fish"] = Time.get_ticks_msec() / 1000.0
	if wished:
		reward(who, "fish")
	else:
		Save.progress("fish")


## The big egg button.
func open_egg() -> void:
	if care.who != null or egg.active or building:
		return
	var prize := Save.buy_egg()
	if prize.is_empty():
		hud.too_poor()
		return
	Resident.wishes_shown = false
	hud.set_show(true)
	egg.start(prize)


## A mini game from the list (Catalog.GAMES).
func open_game(id: String) -> void:
	if care.who != null or egg.active or building:
		return
	Save.save_game()
	Game.go(Catalog.GAMES[id].scene)


func open_slide() -> void:
	open_game("slide")


## Called by the show when the player has admired the new penguin.
func egg_finished() -> void:
	Resident.wishes_shown = true
	hud.set_show(false)
	move_camera(rest_view(), 34.0)
	refresh_herd()


## A thing from an egg finds its place: somebody puts it on, an animal jumps out, a decoration lands.
func new_thing(id: String) -> void:
	match Catalog.THINGS[id].kind:
		"wear":
			var who := _model_for(id)
			if who:
				if not id in Save.worn(who.species):
					Save.toggle_wear(who.species, id)
				redress(who.species)
				start_care(who, "hand")
				hud.open_wardrobe(true)
		"pet":
			refresh_pets(id)
		"decor":
			building = true
			hud.set_show(true)
			look_at_place(decor.place_of(id).x)
			await get_tree().create_timer(0.7, false).timeout
			decor.arrive(id)
			await get_tree().create_timer(2.0, false).timeout
			_built()
			decor.play(id)


## Who tries new clothes on: Kaniek first of all, then somebody with nothing in that place yet.
func _model_for(id: String) -> Resident:
	var able := residents.filter(func(who: Resident) -> bool: return Wear.fits(who.species, id) and not who.away)
	var free := able.filter(func(who: Resident) -> bool:
		return Save.worn(who.species).all(func(other: String) -> bool: return Catalog.THINGS[other].slot != Catalog.THINGS[id].slot))
	return free[0] if not free.is_empty() else able[0] if not able.is_empty() else null


## Tapped in the wardrobe: on or off.
func _on_wear(id: String) -> void:
	var who := care.who
	if who == null:
		return
	Save.toggle_wear(who.species, id)
	redress(who.species)
	var on := id in Save.worn(who.species)
	Sounds.play(self, "dress" if on else "click", -6.0, randf_range(0.95, 1.1))
	if on:
		drops(who.position + Vector3(0, who.tall() * 0.7, 0.3), 16, 80.0, 2.4, Color("#ffe58a"))
		who.trick(["admire", "spin", "hop", "wave"].pick_random())


func start_care(who: Resident, tool: String) -> void:
	follow = null
	if not island.places.is_empty():  # afterwards the camera stays with it
		var there := island.at(who.position)
		show_place(there.id if there else "bay")
		if there == null:
			_pan_goal = clampf(who.position.x, _pan_limit(-1), _pan_limit(1))
		_pan = _pan_goal
		_deep = _deep_goal
	if who == _slide_user:
		_slide_user = null
	who.stop()
	who.quack()
	var place := island.at(who.position)
	var spot := place.care_spot if place else CARE_SPOT
	if place == null:
		spot.y = map.height_at(spot)
	# the others make room with great leaps
	for other in residents:
		if other != who and not other.away and other.position.distance_to(spot) < 3.6:
			other.stop()
			other.steps.append({"jump": place.map.random_place(0) if place else map.random_place(0), "high": 2.2, "time": 0.9})
	care.start(who, spot, tool)
	var far := 2.0 + who.tall() * 1.45
	var at := spot + Vector3(0, who.tall() * 0.62 + 0.25, far)
	move_camera(Transform3D(Basis.IDENTITY, at).looking_at(spot + Vector3(0, who.tall() * 0.47, 0)), 40.0)
	Resident.wishes_shown = false
	hud.set_care(who)


## Android back button and the arrow: from care to the enclosure, from the enclosure to the menu.
func go_back() -> void:
	if building:
		return
	if egg.active:
		egg.finish()
	elif care.who != null:
		care.finish()
		Resident.wishes_shown = true
		hud.set_care(null)
		move_camera(rest_view(), 34.0)
	else:
		to_menu()


## The button in the settings, and the back button of the phone.
func to_menu() -> void:
	Save.save_game()
	Game.go(Game.MAIN_MENU)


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
	Save.progress(tool)
	Save.add_coins(coins)
	Save.save_game()
	Sounds.play(self, "success", -6.0)
	hud.coins_from(camera.unproject_position(who.global_position + Vector3(0, who.tall() * 0.6, 0)), coins)
	hud.refresh_love(who)


func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_GO_BACK_REQUEST:
		if not hud.close_window():
			go_back.call_deferred()  # nothing can be added to the scene while the news goes round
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
