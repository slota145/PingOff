class_name SlideTheme
extends RefCounted
## One climate of the belly slide and of the race: colours, light, models along the track and what stands there. Every climate is a file
## scripts/world/slide/<id>.gd that changes only what is different; its models (one mesh per object, like slide.glb) are in
## assets/models/slide/<id>.glb, built by tools/blender/slide_<id>.py. A mesh with the name of a usual one (Snowman, Ramp, Boost, Arch,
## Post, Rope, Pine, Iceberg, Island...) takes its place in this climate, with the same size and the same meaning.
## The colours are read by other threads: set them in _init() and never later.

## The order on the endless slide; after the last one the first comes again.
const ORDER: Array[String] = ["mountain", "dino", "space", "pirate", "reef", "aurora", "toys", "cave", "candy", "ghosts"]
## Powers whose models are in slide_powers.glb (slide_powers.gd).
const NEW_POWERS: Array[String] = ["heli", "balloons", "whale", "roller", "friends", "goldfish", "ufo"]
const MODELS := "res://assets/models/slide/%s.glb"
const INSIDE := "res://assets/models/slide/inside_%s.glb"

var id := ""

# --- the land (vertex colours) ---
var snow := Color("#f6faff")
var bed := Color("#b9e4f5")
var wall := Color("#7cc3e4")
## The painted edge of the bobsled track; the stripes between are white.
var trim := Color("#ff5a4d")
## The land from the bank to the shore.
var ground := Color("#f6faff")
## How far it is from the middle of the usual ice to the shore, more or less.
var land := 13.5
## The land beside the track is so many metres narrower (up to 5): more sea to look at.
var closer := 0.0
## The way floats in the air: no sea under it, and no holes that lead into one.
var floats := false
## Things fall so fast here (1 = as usual).
var weight := 1.0
## No sea under the ice, but a floor: no holes here either. rim = the edge of the land above that floor.
var dry := false
var rim := Color.WHITE
## At the bottom of the sea: bubbles behind the penguin instead of snow, and one rides in through a wall of water.
var wet := false
## Metres of the climate where something great happens (slide.gd: "surprises").
var surprises: Array[float] = []
## Arches over the way: from and to in metres of the climate. Who flies goes lower there.
var arches: Array[Vector2] = []
## Great moments that fit here (moments/<id>.gd), and which of its models holds the ice of a loop ("" = a heap of snow).
var moments: Array[String] = ["loop", "steep", "spring", "tunnel", "funnel", "abyss", "cannon", "chase"]
var pillar := ""
var pillar_size := 1.0
## What shoots the penguin into the sky (slide_moments.glb), what is at the bottom of the abyss ("" = the sea) and its colour, the colour of the clouds.
var gun := "Gun"
## The giant ball that rolls after the penguin (slide_balls.glb).
var ball := "Ball"
var chasm := ""
var chasm_color := Color.WHITE
var cloud := Color.WHITE
## Where one falls out of the funnel: the colour of the soft place, a model heaped up beside it and how big it is.
var pillow := Color("#ffffff")
var heap := ""
var heap_size := 1.0
## What it is: "volcano", "rocket", "submarine", "ghosts", "dominoes".
var surprise := "rocket"
## How the one from the obstacle goes home (Hatchling): "hop", "fly", "puff", "ghost", "robot".
var visitor := "hop"

# --- the light: one list for each round of the endless slide: sky, horizon, sunlight, its strength, light of the shade ---
var moods: Array[Array] = [[Color(0.20, 0.55, 0.92), Color(0.74, 0.90, 1.00), Color(1.00, 0.95, 0.86), 0.78, Color(0.62, 0.78, 1.00)]]
## The fog hides where the track is not ready yet: never let it end further than 170 m away.
var fog_begin := 45.0
var fog_end := 170.0
## The sea: deep water, shallow water, foam.
var sea: Array[Color] = [Color(0.18, 0.63, 0.75), Color(0.36, 0.82, 0.86), Color(0.86, 0.98, 1.0)]
## How fast the light changes when the penguin comes here: 1 = in one second.
var quick := 0.35
## What flies about when an obstacle breaks.
var crumbs := Color("#f4faff")

var _models: Dictionary[String, Mesh] = {}
var _loaded := false
var _rooms: Dictionary[String, Mesh] = {}
var _loaded_rooms := false

static var _common: Dictionary[String, Mesh] = {}
static var _power_models: Dictionary[String, Mesh] = {}
static var _moment_models: Dictionary[String, Mesh] = {}


static func make(which: String) -> SlideTheme:
	var file := "res://scripts/world/slide/%s.gd" % which
	var theme: SlideTheme = (load(file) as GDScript).new() if ResourceLoader.exists(file) else SlideTheme.new()
	theme.id = which
	return theme


## The models of all the climates, for every track.
static func common() -> Dictionary[String, Mesh]:
	if _common.is_empty():
		_common = _meshes("res://assets/models/slide.glb")
		_common.merge(_meshes("res://assets/models/slide_bob.glb"))
		for sign_: String in ["TurnLeft", "TurnRight"]:
			(_common[sign_].surface_get_material(0) as StandardMaterial3D).vertex_color_use_as_albedo = true
		((_common["Boost"] as Mesh).surface_get_material(2) as StandardMaterial3D).shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		var gold := (_common["Coin"] as Mesh).surface_get_material(0) as StandardMaterial3D  # painted; it shines in the shade too
		gold.vertex_color_use_as_albedo = true
		gold.emission_enabled = true
		gold.emission = Color("#f3a81a") * 0.40
	return _common


## A small power in its bubble (T_<id>) or a part of a big one.
static func power_model(what: String) -> Mesh:
	if _power_models.is_empty():
		_power_models = _meshes("res://assets/models/slide_powers.glb")
		for name_ in _power_models:
			var look := _power_models[name_].surface_get_material(0) as StandardMaterial3D
			look.vertex_color_use_as_albedo = true
			look.roughness = 0.9 if name_ in ["RollerBall", "T_roller", "Cloud"] else 0.32
			if name_ in ["FishBody", "FishTail", "T_goldfish"]:
				look.emission_enabled = true
				look.emission = Color("#f3a81a") * 0.35
	return _power_models[what]


## A part of a great moment.
static func moment_model(what: String) -> Mesh:
	if _moment_models.is_empty():
		_moment_models = _meshes("res://assets/models/slide_moments.glb")
		_moment_models.merge(_meshes("res://assets/models/slide_balls.glb"))
		_moment_models.merge(_meshes("res://assets/models/slide_fork.glb"))
		for name_ in _moment_models:
			for i in _moment_models[name_].get_surface_count():
				var look := _moment_models[name_].surface_get_material(i) as StandardMaterial3D
				look.vertex_color_use_as_albedo = true
				if look.resource_name == "paint_glow":
					look.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	return _moment_models[what]


## A part of a great moment as this climate has it: [mesh, how much bigger].
func moment_thing(what: String) -> Array:
	match what:
		"Stump":
			return [mesh(pillar), pillar_size] if pillar != "" else [moment_model(what), 1.0]
		"Boost":
			return [mesh(what), 1.0]
		"Tower":
			return [_painted(what, wall.lerp(Color.WHITE, 0.45)), 1.0]
		"Bump":
			return [_painted(what, crumbs), 1.0]
		"Ledge":
			return [_painted(what, wall.lerp(Color.WHITE, 0.45)), 1.0]
		"CloudA", "CloudB":
			return [_painted(what, cloud), 1.0]
		"Chasm":
			return [_painted(chasm, chasm_color), 1.0] if chasm != "" else []
		"Heap":
			return [mesh(heap), heap_size] if heap != "" else [_painted("CloudB", Color("#e6effa")), 1.0]
	return [moment_model(what), 1.0]


## The same model in another colour.
static func _painted(what: String, color: Color) -> Mesh:
	var key := what + color.to_html()
	if not _moment_models.has(key):
		var copy: Mesh = moment_model(what).duplicate()
		for i in copy.get_surface_count():
			var look := copy.surface_get_material(i).duplicate() as StandardMaterial3D
			look.albedo_color = color
			copy.surface_set_material(i, look)
		_moment_models[key] = copy
	return _moment_models[key]


static func _meshes(file: String) -> Dictionary[String, Mesh]:
	var all: Dictionary[String, Mesh] = {}
	var props: Node3D = (load(file) as PackedScene).instantiate()
	for mesh: MeshInstance3D in props.find_children("*", "MeshInstance3D"):
		all[mesh.name] = mesh.mesh
	props.free()
	return all


## Begins loading in the background; a track calls it long before anything is needed.
## forks = also the place behind its fork: only on the endless slide.
func prepare(forks := false) -> void:
	if DisplayServer.get_name() == "headless":  # tests: the renderer that draws nothing breaks when two threads make models at once
		models()
		if forks:
			inside_models()
		return
	if not _loaded and ResourceLoader.exists(MODELS % id):
		ResourceLoader.load_threaded_request(MODELS % id)
	if forks and not _loaded_rooms and ResourceLoader.exists(INSIDE % id):
		ResourceLoader.load_threaded_request(INSIDE % id)


func loading() -> bool:
	return ResourceLoader.load_threaded_get_status(MODELS % id) == ResourceLoader.THREAD_LOAD_IN_PROGRESS or not _loaded_rooms and ResourceLoader.load_threaded_get_status(INSIDE % id) == ResourceLoader.THREAD_LOAD_IN_PROGRESS


## The place behind the fork: Hall, HallB, Gate and what stands in it.
func inside_models() -> Dictionary[String, Mesh]:
	if not _loaded_rooms:
		while loading():
			RenderingServer.force_sync()
			OS.delay_msec(1)
		_loaded_rooms = true
		_rooms = _meshes(INSIDE % id)
		for name_ in _rooms:
			for i in _rooms[name_].get_surface_count():
				_painted_look(_rooms[name_].surface_get_material(i))
	return _rooms


static func _painted_look(look: StandardMaterial3D) -> void:
	look.vertex_color_use_as_albedo = true
	if look.resource_name == "paint_glow":
		look.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED


func models() -> Dictionary[String, Mesh]:
	if not _loaded:
		_loaded = true
		# never wait in load() for a file that another thread is loading: that thread may be waiting for this one to draw, for ever
		while loading():
			RenderingServer.force_sync()
			OS.delay_msec(1)
		if ResourceLoader.exists(MODELS % id):
			_models = _meshes(MODELS % id)
			dress_up()
	return _models


## The model of this climate, or the usual one.
func mesh(thing: String) -> Mesh:
	return models()[thing] if models().has(thing) else common()[thing]


func has(thing: String) -> bool:
	return models().has(thing) or common().has(thing)


func mood(loop: int) -> Array:
	return moods[loop % moods.size()]


# --- to change in a climate ---

## The models have just been loaded: materials that should glow and so on.
func dress_up() -> void:
	pass


## A piece of the way in this climate is planned (never longer than SlideTrack.SCENE): add transforms to track.plant() or nodes to track.keep().
## Take chances only from track.random. The usual one: fence with audience, pines, icebergs.
func scenery(track: SlideTrack, from: float, to: float) -> void:
	audience(track, from, to)
	pines(track, from, to)
	icebergs(track, from, to)


## The way comes into this climate at s (a gate): what stands across it. "first" = here the whole track begins, behind the penguin.
func enter(track: SlideTrack, s: float, first: bool) -> void:
	if not first:
		track.arch(self, s)


## The way leaves this climate at s, the gate of the next one stands there already.
func leave(_track: SlideTrack, _s: float) -> void:
	pass


## Something round the camera while the penguin is here (an aurora, snowflakes): made once, null = nothing.
func around() -> Node3D:
	return null


## Every frame while around() is there: part goes from 0 (not here) to 1 (here).
func breathe(_node: Node3D, _part: float, _time: float) -> void:
	pass


## Light that lies on the snow and on the ice at a place, for example round a lantern (black = none). It is asked for on other threads:
## answer only from s, u, the shape of the track and constants; it has to be black near the gates.
func glow(_track: SlideTrack, _s: float, _u: float) -> Color:
	return Color.BLACK


# --- help ---

func audience(track: SlideTrack, _from: float, to: float) -> void:
	track.fences(self, to)


func pines(track: SlideTrack, from: float, to: float, thing := "Pine", gap := Vector2(4.5, 9.0), size := Vector2(0.75, 1.45)) -> void:
	var all: Array[Transform3D] = []
	var s := maxf(from, -8.0)
	while s < to:
		for way: float in [-1.0, 1.0]:
			all.append(track.beside(s, way * track.random.randf_range(track.half_at(s) + 4.4, track.shore(s, way) - 2.0), track.random.randf_range(size.x, size.y)))
		s += track.random.randf_range(gap.x, gap.y)
	track.plant(mesh(thing), all, to + 8.0)


func icebergs(track: SlideTrack, from: float, to: float, thing := "Iceberg", gap := Vector2(16.0, 30.0)) -> void:
	var all: Array[Transform3D] = []
	var s := from
	while s < to:
		for way: float in [-1.0, 1.0]:
			var at := Vector3(way * track.random.randf_range(27.0, 65.0), -1.1, -s)
			all.append(Transform3D(Basis(Vector3.UP, track.random.randf() * TAU).scaled(Vector3.ONE * track.random.randf_range(0.5, 2.2)), at))
		s += track.random.randf_range(gap.x, gap.y)
	track.plant(mesh(thing), all, to + 30.0)
