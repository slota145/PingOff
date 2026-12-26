class_name Tracks
extends MultiMeshInstance3D
## What penguins with a snow star leave behind them: hearts, bolts, little crowns... Every species has its own picture
## (tools/ui/make_tracks.py). All of them are one mesh with many copies, the oldest is used again.

const COUNT := 320
const LIFE := 14.0
## Metres between two of them.
const STEP := 0.52
const PICTURES := preload("res://assets/ui/tracks.png")
const CELLS := 6
static var rows := PICTURES.get_height() * CELLS / PICTURES.get_width()

var enclosure: Enclosure
var _next := 0
var _time := 100.0
var _look: ShaderMaterial
## How far each penguin had walked when it left its last picture, and on which side.
var _walked: Dictionary[Resident, float] = {}
var _side := 1.0


func _ready() -> void:
	var quad := PlaneMesh.new()
	quad.size = Vector2.ONE
	_look = ShaderMaterial.new()
	_look.shader = load("res://assets/shaders/tracks.gdshader")
	_look.set_shader_parameter("pictures", PICTURES)
	_look.set_shader_parameter("cells", Vector2(CELLS, rows))
	_look.set_shader_parameter("life", LIFE)
	quad.material = _look
	multimesh = MultiMesh.new()
	multimesh.transform_format = MultiMesh.TRANSFORM_3D
	multimesh.use_custom_data = true
	multimesh.mesh = quad
	multimesh.instance_count = COUNT
	for i in COUNT:
		multimesh.set_instance_custom_data(i, Color(0, -1000.0, 0))
	custom_aabb = AABB(Vector3(-60, -2, -30), Vector3(120, 8, 60))
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF


func _process(delta: float) -> void:
	_time += delta
	_look.set_shader_parameter("now", _time)
	for who in enclosure.residents:
		if who.snow < 1 or who.unseen or who.away or who.held or not who.walking():
			continue
		var before: float = _walked.get(who, -1.0)
		if before < 0.0 or who.walked < before:
			_walked[who] = who.walked
		elif who.walked - before >= STEP:
			_walked[who] = who.walked
			_side = -_side
			leave(who.species, who.position + who.basis.x * 0.12 * _side, who.rotation.y, 0.30 + 0.07 * who.tall())


## A picture on the snow.
func leave(species: String, at: Vector3, turn: float, size: float) -> void:
	multimesh.set_instance_transform(_next, Transform3D(Basis(Vector3.UP, turn + PI).scaled(Vector3.ONE * size), at + Vector3(0, 0.035, 0)))
	multimesh.set_instance_custom_data(_next, Color(number(species), _time, 0))
	_next = (_next + 1) % COUNT


## A circle of them, one after another: the new tracks are shown to the player.
func ring(species: String, middle: Vector3, radius: float) -> void:
	var round_ := create_tween()
	for i in 12:
		var a := TAU * i / 12.0
		round_.tween_callback(func() -> void:
			var at := middle + Vector3(sin(a) * radius, 0, cos(a) * radius * 0.8)
			at.y = enclosure.ground(at).height_at(at)
			leave(species, at, 0.0, 0.42)
			Sounds.play(self, "coin", -16.0, 0.9 + 0.06 * i))
		round_.tween_interval(0.09)


static func number(species: String) -> int:
	return maxi(0, Catalog.RARITY.keys().find(species))


## The pictures flying up from a penguin (its big number).
static func fountain(parent: Node3D, species: String, at: Vector3, amount: int, speed: float) -> void:
	var burst := CPUParticles3D.new()
	var quad := QuadMesh.new()
	quad.size = Vector2.ONE * 0.26
	var look := StandardMaterial3D.new()
	look.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	look.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	look.billboard_keep_scale = true
	look.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
	look.albedo_texture = PICTURES
	var cell := number(species)
	look.uv1_scale = Vector3(1.0 / CELLS, 1.0 / rows, 1.0)
	look.uv1_offset = Vector3(float(cell % CELLS) / CELLS, float(cell / CELLS) / rows, 0)
	quad.material = look
	burst.mesh = quad
	burst.amount = amount
	burst.one_shot = true
	burst.explosiveness = 0.85
	burst.lifetime = 1.5
	burst.direction = Vector3.UP
	burst.spread = 42.0
	burst.initial_velocity_min = speed * 0.6
	burst.initial_velocity_max = speed
	burst.gravity = Vector3(0, -5.5, 0)
	burst.angular_velocity_min = -160.0
	burst.angular_velocity_max = 160.0
	burst.scale_amount_min = 0.7
	burst.scale_amount_max = 1.25
	burst.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	burst.position = at
	parent.add_child(burst)
	burst.emitting = true
	burst.finished.connect(burst.queue_free)
