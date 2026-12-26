extends Furniture
## The piano plays children's songs, with somebody on the stool or all by itself. The keys go down with the tune, notes fly up.

## Songs: degree of the scale (0 = C, 7 = the C above), length in beats. The seven groups of keys are the seven degrees.
const SONGS: Array[Array] = [
	[[4, 1], [2, 1], [2, 1], [3, 1], [1, 1], [1, 1], [0, 0.5], [2, 0.5], [4, 2], [4, 1], [2, 1], [2, 1], [3, 1], [1, 1], [1, 1], [0, 0.5], [2, 0.5], [0, 2]],
	[[0, 1], [0, 1], [4, 1], [4, 1], [5, 1], [5, 1], [4, 2], [3, 1], [3, 1], [2, 1], [2, 1], [1, 1], [1, 1], [0, 2]],
	[[0, 1], [1, 1], [2, 1], [0, 1], [0, 1], [1, 1], [2, 1], [0, 1], [2, 1], [3, 1], [4, 2], [2, 1], [3, 1], [4, 2], [4, 0.5], [5, 0.5], [4, 0.5], [3, 0.5], [2, 1], [0, 1], [0, 1], [4, 1], [0, 2]],
]
const SCALE: Array[int] = [0, 2, 4, 5, 7, 9, 11, 12]
const BEAT := 0.40
## How fast the sound "piano" (one note) has to go for the C of the piano, and how fast a string fades (dB in a second).
const LOW := 1.0
const FADE := 26.0
const VOICES := 4
const FLYING := 8

var _keys: Array[Node3D] = []
var _down: Array[float] = []
var _voices: Array[AudioStreamPlayer] = []
var _notes: Array[MeshInstance3D] = []
var _age: Array[float] = []
var _pages: Node3D
var _pedals: Node3D
var _voice := 0
var _note := 0
var _song := -1
var _step := -1
var _left := 0.0
var _swing := 0.0


func setup() -> void:
	stay = Vector2(9.0, 13.0)
	for i in 7:
		_keys.append(node("Keys%d" % i))
		_down.append(0.0)
	_pages = node("Notes")
	_pedals = node("Pedals")
	var string: AudioStream = load("res://assets/sounds/piano.ogg")
	for i in VOICES:
		var voice := AudioStreamPlayer.new()
		voice.stream = string
		add_child(voice)
		_voices.append(voice)
	for i in FLYING:
		_notes.append(HouseBits.show(HouseBits.flat("note", HouseBits.NOTE, Toys.NOTES[i % Toys.NOTES.size()], true), 0.01, self))
		_notes[i].hide()
		_age.append(1.0)


## First the pianist, then one who listens.
func free_slot() -> Node3D:
	return sits[0] if user_of(sits[0]) == null else stands[0] if user_of(stands[0]) == null else null


func live(delta: float) -> void:
	if _step >= 0:
		_left -= delta / BEAT
		if _left <= 0.0:
			_step += 1
			if _step >= SONGS[_song].size():
				_end()
			else:
				_left += SONGS[_song][_step][1]
				_strike(SONGS[_song][_step][0])
	_swing = lerpf(_swing, 1.0 if _step >= 0 else 0.0, 1.0 - exp(-4.0 * delta))
	for i in 7:
		_down[i] = move_toward(_down[i], 0.0, delta * 4.5)
		_keys[i].rotation.x = 0.13 * smoothstep(0.0, 0.6, _down[i])
	_pedals.rotation.x = 0.12 * _swing * maxf(0.0, sin(time * PI / BEAT / 2.0))
	_pages.rotation.x = 0.02 * sin(time * 1.4) - 0.03 * _swing
	for voice in _voices:
		if voice.playing:
			voice.volume_db -= FADE * delta
			if voice.volume_db < -52.0:
				voice.stop()
	for i in FLYING:
		if _age[i] < 1.0:
			_age[i] = minf(1.0, _age[i] + delta / 1.7)
			var up := _age[i]
			_notes[i].position += Vector3(0.35 * cos(up * 9.0 + i), 1.0 - 0.4 * up, 0.12) * delta
			_notes[i].scale = Vector3.ONE * maxf(0.01, 0.34 * smoothstep(0.0, 0.15, up) * smoothstep(1.0, 0.75, up))
			_notes[i].visible = up < 1.0


func _strike(degree: int) -> void:
	var group := degree % 7
	_down[group] = 1.0
	var voice := _voices[_voice]
	_voice = (_voice + 1) % VOICES
	voice.pitch_scale = LOW * pow(2.0, SCALE[degree] / 12.0)
	voice.volume_db = -11.0
	voice.play()
	Game.music.make_room(2.5)
	_notes[_note].position = _keys[group].position + Vector3(0, 0.30, 0.10)
	_age[_note] = 0.0
	_note = (_note + 1) % FLYING


func start() -> void:
	_song = (_song + 1) % SONGS.size()
	_step = -1
	_left = 0.0
	_step = 0
	_left = SONGS[_song][0][1]
	_strike(SONGS[_song][0][0])


## A bow and applause.
func _end() -> void:
	_step = -1
	var who := HouseBits.here(self, sits[0])
	if who:
		who.quack()
		MenuBay.hearts(house, who, 3)
		Sounds.play(self, "cheer", -17.0, 1.2)
		house.cheer(3)
	for i in 4:
		twinkle(Vector3(randf_range(-0.8, 0.8), randf_range(1.5, 2.0), 0.0), 0.2)


func arrive(who: Resident, slot: Node3D) -> void:
	if slot in sits and _step < 0:
		start()
	elif slot in stands:
		who.eyes = "happy"


func at_work(who: Resident, slot: Node3D, t: float, delta: float) -> void:
	var beat := time * PI / BEAT
	if slot in sits:
		var playing := _step >= 0
		who.eyes = "happy" if fmod(t, 4.0) > 2.0 else "open"
		who.wings = 0.40 + 0.16 * sin(beat) if playing else 0.15
		who.lean = Vector2(0.07 + 0.04 * sin(beat), 0.10 * sin(beat / 4.0)) if playing else Vector2.ZERO
		who.watch = Vector2(0.35 * sin(beat / 4.0), -0.12)
		if not playing and t > 2.0 and t < 7.0:
			start()
		return
	# the listener turns to us, sways and sings
	who.rotate_object_local(Vector3.UP, 0.5 * smoothstep(0.5, 1.2, t))
	who.lean = Vector2(0, 0.14 * sin(beat / 2.0) * _swing)
	who.wings = 0.25 * _swing * absf(sin(beat / 2.0))
	who.beak = 0.7 * maxf(0.0, sin(beat / 2.0)) * _swing
	if fmod(t, 3.2) < delta and t > 1.0 and _step >= 0:
		Sounds.play(self, "coo", -18.0, who.pitch * 1.1)


func leave(who: Resident, _slot: Node3D) -> void:
	who.wings = 0.0
	who.beak = 0.0
	who.lean = Vector2.ZERO
	who.watch = Vector2.INF


func play() -> void:
	start()
	hop(_pages, 0.10)
	super()
	invite(true)
