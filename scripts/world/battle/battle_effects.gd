class_name BattleEffects
extends Node3D
## Splashes, rings and sounds of the battle. Everything is made at the start and used again, so nothing is built while snow is flying.

const FEW := 14
const MANY := 6
const RINGS := 8
const CLIPS: Array[String] = ["snow_boom", "egg_land", "jump", "splash", "coin", "power", "boost", "click", "boing", "shake", "success", "beep", "whistle",
	"cheer", "confetti", "fanfare", "crystal", "bubbles", "scrub", "cannon", "rocket", "roar", "rumble", "egg_upgrade", "glide", "shower", "dig", "quack_2", "bell",
	"throw", "snow_hit", "snowman", "star_ready", "star_olek", "star_ola", "fish",
	"horn", "poof", "herd", "scoop", "bow_shot", "tree_light", "star_dust", "rainbow_gallop", "wing_heart", "angel_choir",
	"pepper_hop", "hot_hot", "kettle", "shield_dong", "visor", "hobby_horse", "bat_throw", "bats", "disc", "viking_boat", "swarm", "honey",
	"snow_step", "snow_flop", "bush_rustle", "ice_freeze", "ice_thaw", "crowd_yay", "heart_back", "clock_tick", "golden_time", "battle_won", "battle_lost"]
## Louder than this is a loud sound; only one at a time: the next one within so many milliseconds is quieter.
const LOUD := -8.5
const ALONE := 350

var _drops: Array[CPUParticles3D] = []
var _big: Array[CPUParticles3D] = []
var _next := 0
var _next_big := 0
var _rings: Array[MeshInstance3D] = []
var _ring_age := PackedFloat32Array()
var _ring_long := PackedFloat32Array()
var _ring_wide := PackedFloat32Array()
var _next_ring := 0
var _voices: Array[AudioStreamPlayer] = []
var _next_voice := 0
var _streams: Dictionary[String, AudioStream] = {}
var _last: Dictionary[String, int] = {}
var _loud_at := -9999
## Wind and birds, all the time and very quiet; a big snowball rolling (how near it is: 0..1).
var rolling := 0.0
## In the snowstorm the wind is loud: 0..1.
var windy := 0.0
var _wind: AudioStreamPlayer
var _roll: AudioStreamPlayer


func _ready() -> void:
	var ball := Puff.ball(Color.WHITE, 0.1)
	(ball.material as StandardMaterial3D).vertex_color_use_as_albedo = true
	for i in FEW:
		_drops.append(_drop(ball, 10))
	for i in MANY:
		_big.append(_drop(ball, 30))
	var ring := BattleMeshes.disc(0.72, 0.14, 36)
	for i in RINGS:
		var one := MeshInstance3D.new()
		one.mesh = ring
		one.material_override = BattleMeshes.film(Color.WHITE)
		one.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		one.hide()
		add_child(one)
		_rings.append(one)
		_ring_age.append(9.0)
		_ring_long.append(1.0)
		_ring_wide.append(1.0)
	for i in 12:
		var voice := AudioStreamPlayer.new()
		add_child(voice)
		_voices.append(voice)
	learn(CLIPS)
	_wind = Sounds.loop(self, "battle_wind", -20.0)
	_wind.play()
	_roll = Sounds.loop(self, "snow_roll", -60.0)


## Sounds of a kit.
func learn(clips: Array) -> void:
	for clip: String in clips:
		if not _streams.has(clip):
			_streams[clip] = load(Sounds.FOLDER % clip)


func _drop(mesh: Mesh, amount: int) -> CPUParticles3D:
	var drops := CPUParticles3D.new()
	drops.mesh = mesh
	drops.amount = amount
	drops.one_shot = true
	drops.explosiveness = 0.95
	drops.emitting = false
	drops.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(drops)
	return drops


## size = radius of a drop, speed in m/s; many = thirty drops, not ten.
func puff(at: Vector3, color: Color, size := 0.07, speed := 3.0, time := 0.55, many := false, spread := 65.0, way := Vector3.UP, fall := -9.0) -> void:
	var drops := _big[_next_big] if many else _drops[_next]
	if many:
		_next_big = (_next_big + 1) % MANY
	else:
		_next = (_next + 1) % FEW
	drops.position = at
	drops.color = color
	drops.lifetime = time
	drops.direction = way
	drops.spread = spread
	drops.initial_velocity_min = speed * 0.45
	drops.initial_velocity_max = speed
	drops.gravity = Vector3(0, fall, 0)
	drops.scale_amount_min = size * 5.0
	drops.scale_amount_max = size * 13.0
	drops.restart()


## A ring running outwards on the snow.
func ring(at: Vector2, wide: float, color: Color, time := 0.45) -> void:
	var one := _rings[_next_ring]
	(one.material_override as StandardMaterial3D).albedo_color = color
	one.position = Vector3(at.x, 0.08, at.y)
	one.scale = Vector3(0.1, 1, 0.1)
	one.show()
	_ring_age[_next_ring] = 0.0
	_ring_long[_next_ring] = time
	_ring_wide[_next_ring] = wide
	_next_ring = (_next_ring + 1) % RINGS


## The same sound is not repeated within gap milliseconds.
func sound(clip: String, volume := -8.0, pitch := 1.0, gap := 45) -> void:
	var now := Time.get_ticks_msec()
	if now - _last.get(clip, -9999) < gap:
		return
	_last[clip] = now
	if volume > LOUD:
		if now - _loud_at < ALONE and not clip.begins_with("battle_"):  # the end of a round is always heard
			volume -= 7.0
		else:
			_loud_at = now
	var voice := _voices[_next_voice]
	_next_voice = (_next_voice + 1) % _voices.size()
	voice.stream = _streams[clip]
	voice.volume_db = volume
	voice.pitch_scale = pitch
	voice.play()


func _process(delta: float) -> void:
	_wind.volume_db = move_toward(_wind.volume_db, lerpf(-20.0, -5.0, windy), delta * 40.0)
	_roll.volume_db = move_toward(_roll.volume_db, lerpf(-34.0, -17.0, rolling) if rolling > 0.0 else -60.0, delta * 120.0)
	if _roll.playing != (_roll.volume_db > -58.0):
		_roll.playing = not _roll.playing
	for i in RINGS:
		if _ring_age[i] >= _ring_long[i]:
			if _rings[i].visible:
				_rings[i].hide()
			continue
		_ring_age[i] += delta
		var t := minf(1.0, _ring_age[i] / _ring_long[i])
		var wide := maxf(0.05, _ring_wide[i] * (1.0 - (1.0 - t) * (1.0 - t)))
		_rings[i].scale = Vector3(wide, 1, wide)
		(_rings[i].material_override as StandardMaterial3D).albedo_color.a = 0.85 * (1.0 - t * t)
