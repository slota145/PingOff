class_name FloeGlider
extends MeshInstance3D
## What a penguin glides down with (Catalog.GLIDERS): wings flap, cloth waves, and each leaves its own sparks behind.

## flaps: how far and how fast it moves, waves: the movement runs along it; rock: how much it swings; sparks: colours; sound: when it opens.
## The treasures of the snowy trail (tools/blender/floe_treasures.py) also have: fit: as big as the penguin; turn: the main part goes round and round;
## parts: more models [name, place, how fast it turns]; dome and beam: glass over the head and light below; from: where the sparks come from.
const KINDS: Dictionary[String, Dictionary] = {
	"umbrella": {"sound": "wings_flap"}, "balloons": {"sound": "wings_flap"}, "paper_wings": {"sound": "wings_flap"},
	"glider_pizza": {"rock": 0.10, "sparks": ["#ffd04a", "#e2503c", "#5aa83a"], "sound": "boing"},
	"glider_lolly": {"flaps": 0.12, "speed": 5.0, "rock": 0.08, "sparks": ["#ff8fb5", "#ffffff"], "sound": "bubble_pop"},
	"glider_carpet": {"flaps": 0.22, "speed": 6.0, "waves": 3.0, "sparks": ["#ffd84d", "#fff3b0", "#7fb0ff"], "sound": "wizard_star"},
	"glider_goldfish": {"flaps": 0.42, "speed": 7.0, "rock": 0.08, "sparks": ["#aee9ff", "#e8fbff", "#ffd23c"], "sound": "bubbles"},
	"glider_plane": {"rock": 0.12, "sparks": ["#ffffff", "#ffb347", "#ff7a3c"], "sound": "rocket"},
	"glider_stars": {"flaps": 0.10, "speed": 2.6, "waves": 1.5, "sparks": ["#ff5f5f", "#ffd23c", "#5fd06a", "#4fb0ff", "#ff8fc4"], "sound": "star_dust"},
	"glider_rainbow": {"flaps": 0.05, "speed": 2.0, "sparks": ["#ff5a50", "#ffa23a", "#ffe04a", "#5fd06a", "#4fb0ff", "#a07bff"], "sound": "rainbow_bridge"},
	"glider_dragon": {"flaps": 0.55, "speed": 8.0, "sparks": ["#ff8a2a", "#ffd23c", "#ff5a3c"], "sound": "pet_dragonet"},
	"glider_owl": {"fit": true, "flaps": 0.50, "speed": 5.0, "rock": 0.05, "sparks": ["#ffffff", "#bfe6ff", "#8fd0ff"], "from": Vector3(1.15, 1.7, -0.3), "sound": "pet_owl"},
	"glider_swing": {"fit": true, "turn": 0.9, "rock": 0.05, "parts": [["glider_swing_seat", Vector3.ZERO, 0.0], ["glider_swing_prop", Vector3(0, 2.46, 0), 13.0]],
		"sparks": ["#ff5f5f", "#ffd23c", "#5fd06a", "#4fb0ff"], "from": Vector3(1.2, 1.6, -0.6), "sound": "carousel"},
	"glider_phoenix": {"fit": true, "flaps": 0.55, "speed": 6.5, "rock": 0.05, "sparks": ["#ff8a2a", "#ffd23c", "#ff5a3c", "#ffe89a"], "from": Vector3(0.5, 1.45, -1.5), "sound": "flame_puff"},
	"glider_saucer": {"fit": true, "rock": 0.07, "dome": true, "beam": true, "sparks": ["#8ff0e0", "#fff3a0", "#ff7a6a", "#7fc0ff"], "from": Vector3(1.72, -0.5, -0.4), "sound": "portal"},
	# from the later laps of the trail (FloeDye)
	"glider_nightowl": {"fit": true, "flaps": 0.50, "speed": 5.0, "rock": 0.05, "sparks": ["#ffe98a", "#b9a4ff", "#7a55e8"], "from": Vector3(1.15, 1.7, -0.3), "sound": "pet_owl"},
	"glider_sunset": {"flaps": 0.22, "speed": 6.0, "waves": 3.0, "sparks": ["#ff8fc4", "#ffd84d", "#ff6a4a"], "sound": "wizard_star"},
	"glider_icebird": {"fit": true, "flaps": 0.55, "speed": 6.5, "rock": 0.05, "sparks": ["#7fd8ff", "#ffffff", "#2f9dff", "#c4f3ff"], "from": Vector3(0.5, 1.45, -1.5), "sound": "star_dust"},
	"glider_candysaucer": {"fit": true, "rock": 0.07, "dome": true, "beam": true, "sparks": ["#ff8fc4", "#ffffff", "#ffd23c", "#8ff0e0"], "from": Vector3(1.72, -0.5, -0.4), "sound": "portal"},
	"glider_golddragon": {"flaps": 0.55, "speed": 8.0, "sparks": ["#ffe14d", "#fff6c0", "#ffb01f", "#ff5a3c"], "sound": "pet_dragonet"},
}

static var _looks: Dictionary[String, ShaderMaterial] = {}
static var _dome: SphereMesh
static var _beam: CylinderMesh

var id := ""
var _time := 0.0
var _next := 0.0
var _count := 0
## Only of those that fit the penguin: everything hangs in it.
var _body: Node3D
var _turning: Array[Array] = []


static func make(which: String) -> FloeGlider:
	var glider := FloeGlider.new()
	glider.id = which if KINDS.has(which) else "umbrella"
	glider.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var main: MeshInstance3D = glider
	if KINDS[glider.id].has("fit"):
		glider._body = Node3D.new()
		glider.add_child(glider._body)
		main = glider._part(FloeKit.mesh(glider.id), Vector3.ZERO, KINDS[glider.id].get("turn", 0.0))
		for part: Array in KINDS[glider.id].get("parts", []):
			glider._part(FloeKit.mesh(part[0]), part[1], part[2])
		if KINDS[glider.id].has("beam"):
			glider._part(_light(), Vector3(0, -1.68, 0), 0.0)
		if KINDS[glider.id].has("dome"):
			glider._part(_glass(), Vector3(0, -0.17, 0), 0.0)
	else:
		glider.mesh = FloeKit.mesh(glider.id)
	if KINDS[glider.id].has("flaps"):
		main.material_override = _look(glider.id)
	return glider


func _part(what: Mesh, at: Vector3, turns: float) -> MeshInstance3D:
	var node := MeshInstance3D.new()
	node.mesh = what
	node.position = at
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_body.add_child(node)
	if turns != 0.0:
		_turning.append([node, turns])
	return node


## Over the head of the one in the saucer (the glass of the bubble: no new kind of material).
static func _glass() -> Mesh:
	if not _dome:
		_dome = SphereMesh.new()
		_dome.is_hemisphere = true
		_dome.radius = 0.93
		_dome.height = 1.20
		_dome.radial_segments = 28
		_dome.rings = 9
		_dome.material = FloeKit._glass(Color(0.62, 0.90, 1.0, 0.20))
	return _dome


static func _light() -> Mesh:
	if not _beam:
		_beam = CylinderMesh.new()
		_beam.top_radius = 0.42
		_beam.bottom_radius = 0.85
		_beam.height = 1.1
		_beam.cap_top = false
		_beam.cap_bottom = false
		_beam.radial_segments = 20
		_beam.rings = 0
		var look := FloeKit._glass(Color(1.7, 1.6, 1.0, 0.18))
		look.rim = 0.3
		_beam.material = look
	return _beam


## It hangs 0.9 above the feet of a penguin of the size 1 (FloeActor.take_glider), so its place tells how big the penguin is.
func _enter_tree() -> void:
	if _body:
		_body.scale = Vector3.ONE * clampf(position.y / 0.9, 0.5, 1.4)


## The same paint as everything on the island (no new kind of material), only the painted parts go up and down.
static func _look(which: String) -> ShaderMaterial:
	if not _looks.has(which):
		var look := FloeScenery._paint().duplicate() as ShaderMaterial
		look.set_shader_parameter("flaps", KINDS[which].flaps)
		look.set_shader_parameter("flap_speed", KINDS[which].speed)
		look.set_shader_parameter("flap_waves", KINDS[which].get("waves", 0.0))
		_looks[which] = look
	return _looks[which]


func sound() -> String:
	return KINDS[id].sound


## to: what the sparks stay behind in.
func fly(delta: float, to: Node, near: bool) -> void:
	_time += delta
	var rock: float = KINDS[id].get("rock", 0.0)
	rotation = Vector3(0.6 * rock * sin(_time * 1.7), 0, rock * sin(_time * 2.3))
	for one: Array in _turning:
		(one[0] as Node3D).rotate_y(delta * float(one[1]))
	_next -= delta
	if not near or _next > 0.0 or not KINDS[id].has("sparks"):
		return
	_next = 0.1
	_count += 1
	var colors: Array = KINDS[id].sparks
	var from: Vector3 = KINDS[id].get("from", Vector3(0.55, 1.35, -0.75))
	from.x *= 1.0 if _count % 2 == 0 else -1.0
	Puff.burst(to, (_body if _body else self).global_transform * from, 2, 70.0, 0.8, Color(colors[_count % colors.size()] as String), 0.06, 0.8, Vector3.UP, -1.0)
