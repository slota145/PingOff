class_name Mini
extends Penguin
## A tiny copy that follows its penguin everywhere (three snow stars): walks in its steps, jumps after it, tries the same
## tricks a moment later. Waits on the snow while the big one swims or plays.

const SIZE := 0.42
## How far behind it walks.
const GAP := 0.8

var who: Resident
var enclosure: Enclosure
var _way: Array[Vector3] = []
var _leap: Tween
var _tricks := 0
var _echo := 0.0
var _hidden := false


func _ready() -> void:
	super()
	scale = Vector3.ONE * SIZE
	pitch *= 1.45
	touch_height = float(SHAPES[species]["head_z"]) * SIZE * 0.6
	touch_radius = 0.3
	_tricks = who.tricks
	position = _beside()


func _process(delta: float) -> void:
	super(delta)
	if not is_instance_valid(who) or who.is_queued_for_deletion():
		return
	unseen = who.unseen
	var inside := not who.visible or (enclosure.egg.star() == who and not enclosure.egg.done)
	if inside != _hidden:
		_hidden = inside
		visible = not inside
		if not inside:
			pop_out()
	if inside:
		_way.clear()
		return
	if who.tricks != _tricks:  # what the big one does, the small one tries too
		_tricks = who.tricks
		_echo = 0.45
	if _echo > 0.0:
		_echo -= delta
		if _echo <= 0.0 and waddle == 0.0:
			trick(who.doing)
	if _leap and _leap.is_running():
		return
	if who.on_ground():
		if _way.is_empty() or _way[-1].distance_to(who.position) > 0.12:
			_way.append(who.position)
		_follow(delta)
	else:
		_way.clear()
		waddle = 0.0
		# a grown-up standing still (care, the egg): come and look; otherwise only not to be in the way
		if enclosure.egg.star() == who:  # they stand on the stage together
			return
		if enclosure.egg.active and enclosure.island.at(position) == null and enclosure.egg.blocks(position):
			jump_to(enclosure.egg.aside(position))
		elif who.held and not who.away and who.still() and position.distance_to(who.position) > 1.7:
			jump_to(_beside())


func _follow(delta: float) -> void:
	var far := position.distance_to(who.position)
	if far > 3.2 or (far > 1.2 and _way.size() < 3):
		jump_to(_beside())
		return
	if far <= GAP:
		while _way.size() > 2 and _way[0].distance_to(who.position) > far:
			_way.pop_front()
		waddle = move_toward(waddle, 0.0, delta * 6.0)
		return
	waddle = move_toward(waddle, 1.0, delta * 6.0)
	var go := clampf((far - GAP) * 3.0 + 0.5, 0.0, 3.6) * delta
	while go > 0.0 and not _way.is_empty():
		var to := _way[0] - position
		if to.length() <= go:
			go -= to.length()
			position = _way.pop_front()
			continue
		rotation.y = lerp_angle(rotation.y, atan2(to.x, to.z), 1.0 - exp(-9.0 * delta))
		position += to.normalized() * go
		walked += go / SIZE  # its steps are small
		go = 0.0


func jump_to(to: Vector3) -> void:
	_way.clear()
	waddle = 0.0
	calm()
	var from := position
	var high := 0.5 + from.distance_to(to) * 0.22
	var turn := atan2(to.x - from.x, to.z - from.z)
	if _leap:
		_leap.kill()
	_leap = create_tween()
	_leap.tween_method(func(t: float) -> void:
		position = from.lerp(to, t) + Vector3.UP * sin(t * PI) * high
		wings = sin(t * PI) * 0.9
		rotation.y = lerp_angle(rotation.y, turn, 0.15), 0.0, 1.0, 0.6 + 0.03 * from.distance_to(to))
	_leap.tween_callback(func() -> void: wings = 0.0)


## Appears out of a cloud of snow next to its penguin.
func pop_out() -> void:
	position = _beside()
	rotation.y = who.rotation.y
	enclosure.drops(position + Vector3(0, 0.3, 0), 24)
	create_tween().tween_property(self, "scale", Vector3.ONE * SIZE, 0.45).from(Vector3.ONE * 0.05).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	Sounds.play(self, "quack_2", -8.0, pitch)


## A free place on the snow close to the big one, rather behind it.
func _beside() -> Vector3:
	var ground := enclosure.ground(who.position)
	var best := who.position
	var on_stage := enclosure.egg.star() == who
	for angle: float in [1.3, -1.3] if on_stage else [2.2, -2.2, 2.8, -2.8, 1.5, -1.5, 0.9, -0.9]:
		var turn := who.rotation.y + angle
		var at := who.position + Vector3(sin(turn), 0, cos(turn)) * (0.45 + 0.42 * who.tall() * 0.75)
		if not ground.is_free(at) or (not on_stage and enclosure.egg.active and enclosure.egg.blocks(at)):
			continue
		best = at
		break
	best.y = ground.height_at(best) if best != who.position else best.y
	return best
