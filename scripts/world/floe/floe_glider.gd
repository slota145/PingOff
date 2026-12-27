class_name FloeGlider
extends MeshInstance3D
## What a penguin glides down with (Catalog.GLIDERS): wings flap, cloth waves, and each leaves its own sparks behind.

## flaps: how far and how fast it moves, waves: the movement runs along it; rock: how much it swings; sparks: colours; sound: when it opens.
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
}

static var _looks: Dictionary[String, ShaderMaterial] = {}

var id := ""
var _time := 0.0
var _next := 0.0
var _count := 0


static func make(which: String) -> FloeGlider:
	var glider := FloeGlider.new()
	glider.id = which if KINDS.has(which) else "umbrella"
	glider.mesh = FloeKit.mesh(glider.id)
	if KINDS[glider.id].has("flaps"):
		glider.material_override = _look(glider.id)
	glider.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return glider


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
	_next -= delta
	if not near or _next > 0.0 or not KINDS[id].has("sparks"):
		return
	_next = 0.1
	_count += 1
	var colors: Array = KINDS[id].sparks
	var side := 0.55 * (1.0 if _count % 2 == 0 else -1.0)
	Puff.burst(to, global_transform * Vector3(side, 1.35, -0.75), 2, 70.0, 0.8, Color(colors[_count % colors.size()] as String), 0.06, 0.8, Vector3.UP, -1.0)
