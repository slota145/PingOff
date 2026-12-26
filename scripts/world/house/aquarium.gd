extends Furniture
## The aquarium: every fish swims its own way. Tapped, it is feeding time, and one always jumps higher than the water.

const FISH := 6
const WATER := 1.50
const FOOD: Array[Color] = [Color("#ff8a5c"), Color("#ffd23c"), Color("#8be36b")]

var _fish: Array[Node3D] = []
var _was: Array[Vector3] = []
var _weeds: Array[Node3D] = []
var _bubbles: Array[Node3D] = []
var _surface: Node3D
var _feast := 0.0
var _jumper := -1
var _leap := 0.0
var _swim := 0.0


func setup() -> void:
	stay = Vector2(6.0, 9.0)
	for i in FISH:
		_fish.append(node("Fish%d" % i))
		_was.append(_fish[i].position)
	for i in 5:
		_weeds.append(node("Weed%d" % i))
	for i in 3:
		_bubbles.append(node("Bubble%d" % i))
	_surface = node("Surface")


## Its way through the water: slow loops of different sizes.
func _way(i: int) -> Vector3:
	var a := _swim * (0.34 + 0.05 * i) * (1.0 if i % 2 == 0 else -1.0) + i * 1.7
	return Vector3(0.62 * cos(a), 1.10 + 0.05 * i + 0.07 * sin(a * 2.3 + i), 0.24 * sin(a) * (1.0 if i % 3 > 0 else -1.0))


func live(delta: float) -> void:
	_feast = move_toward(_feast, 0.0, delta)
	_swim += delta * (1.0 + 1.6 * minf(1.0, _feast))
	var hungry := smoothstep(0.0, 0.7, _feast)
	for i in FISH:
		var to := _way(i)
		if hungry > 0.0:  # all to the food
			to = to.lerp(Vector3(-0.38 + 0.15 * i + 0.05 * sin(time * 5.0 + i * 2.0), 1.36 + 0.04 * sin(time * 7.0 + i), 0.10 + 0.10 * sin(time * 4.0 + i)), hungry)
		if i == _jumper:
			_leap += delta / 1.05
			if _leap >= 1.0:
				_jumper = -1
				_dive()
			else:
				to = Vector3(-0.55 + 1.1 * _leap, WATER - 0.12 + 3.4 * _leap * (1.0 - _leap), 0.0)
		var fish := _fish[i]
		var quick := 30.0 if i == _jumper else 5.0
		fish.position = fish.position.lerp(to, 1.0 - exp(-quick * delta))
		var move := fish.position - _was[i]
		_was[i] = fish.position
		if move.length_squared() > 0.0000001:
			var flat := Vector2(move.x, move.z).length()
			fish.rotation.y = lerp_angle(fish.rotation.y, atan2(move.x, move.z), 1.0 - exp(-7.0 * delta)) + 0.05 * sin(time * 12.0 + i)
			fish.rotation.x = lerpf(fish.rotation.x, clampf(-atan2(move.y, flat), -1.1, 1.1), 1.0 - exp(-9.0 * delta))
	for i in 5:
		_weeds[i].rotation = Vector3(0.09 * sin(time * 1.1 + i), 0, 0.13 * sin(time * 1.4 + i * 1.8))
	for i in 3:
		var up := fposmod(time * (0.22 + 0.05 * i) + i * 0.37, 1.0)
		_bubbles[i].position = Vector3(-0.55 + 0.52 * i + 0.03 * sin(time * 5.0 + i), 0.92 + 0.56 * up, 0.12 - 0.12 * i)
		_bubbles[i].scale = Vector3.ONE * (0.6 + 0.9 * up)
	_surface.position.y = WATER + 0.006 * sin(time * 2.0)


func _dive() -> void:
	Sounds.play(self, "splash", -12.0, 1.5)
	puff(Vector3(0.55, WATER + 0.1, 0), 18, Color("#bfeaff"), 0.04, 2.6)


func arrive(who: Resident, _slot: Node3D) -> void:
	who.eyes = "open"


## Looks for its favourite fish; the beak waters.
func at_work(who: Resident, slot: Node3D, t: float, delta: float) -> void:
	who.rotate_object_local(Vector3.UP, 0.40 * signf(slot.position.x))
	var there := _fish[0].position.x - slot.position.x
	who.watch = Vector2(clampf(-there * 0.5, -0.6, 0.6), 0.08 if _jumper < 0 else 0.45)
	who.beak = 0.6 * maxf(0.0, sin(t * 7.0)) if fmod(t, 3.4) > 2.2 else 0.0
	who.lean = Vector2(0.08 + 0.05 * sin(t * 1.5), 0)
	if fmod(t, 3.4) < delta and t > 1.0:
		puff(to_local(who.global_position) + Vector3(0, float(Penguin.SHAPES[who.species]["head_z"]) - 0.05, 0) + to_local(who.global_transform * Vector3(0, 0, 0.5)) - to_local(who.global_position), 2,
			Color("#cfefff"), 0.03, 0.5, -4.0)


func leave(who: Resident, _slot: Node3D) -> void:
	who.beak = 0.0
	who.lean = Vector2.ZERO
	who.watch = Vector2.INF


func play() -> void:
	_feast = 4.0
	Sounds.play(self, "bubbles", -9.0, 1.1)
	for color in FOOD:
		puff(Vector3(randf_range(-0.3, 0.3), 1.95, 0), 6, color, 0.025, 0.9, -2.2)
	if _jumper < 0:
		_jumper = randi() % FISH
		_leap = 0.0
		_fish[_jumper].position = Vector3(-0.55, WATER - 0.12, 0)
		puff(Vector3(-0.55, WATER + 0.1, 0), 12, Color("#bfeaff"), 0.04, 2.2)
	super()
	invite(true)
