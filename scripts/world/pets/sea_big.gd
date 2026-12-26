class_name SeaBig
extends SeaPet
## Big swimmers (dolphin, narwhal, sea monster): only two big ones are in the bay at once, the others rest in the sea behind it and they
## change places under the water. A long body bends with bones. Every animal has its own numbers: idle_show(), show(), pose().

## The sea behind the bay: rather the part between the slide and the igloo, close to the fence.
const BEHIND := Rect2(-1.0, -9.0, 10.5, 3.4)
## All of the water in front, and its middle that is best seen.
const ALL := Rect2(0.6, 0.2, 7.0, 3.9)
const HOME := Rect2(2.6, 1.7, 3.6, 1.6)
const NEAR_ONES := 2
const DOWN := 1.1
const BELOW := 0.5

enum Doing { SWIM, REST, JUMP, DIVE, SHOW }

## Metres of water it needs on both sides, and from the middle to its ends.
var need := 0.72
var nose := 0.7
var tail := 0.8
## In the sea behind the bay.
var outer := false
## For so long it stays where it is (then somebody else may come).
var stay := 0.0
var _doing := Doing.REST
var _left := 2.0
var _face := 0.0
## 0 = resting .. 1 = swimming.
var _pace := 0.0
var _dive := 0.0
var _moved_over := false
## A jump: crouching, in the air, under the water after it.
var _jump := 0.0
var _crouch := 0.28
var _air := 1.1
var _after := 0.7
var _high := 1.5
var _from := Vector3.ZERO
var _to := Vector3.ZERO
var _bones: Skeleton3D
var _bone: Dictionary[String, int] = {}
var _straight: Dictionary[String, Quaternion] = {}
var _own: Dictionary[String, Quaternion] = {}


func setup() -> void:
	super()
	swimmer = true
	_bones = model.find_children("*", "Skeleton3D", true, false)[0]
	for i in _bones.get_bone_count():
		var bone := _bones.get_bone_name(i)
		_bone[bone] = i
		_straight[bone] = _bones.get_bone_rest(i).basis.get_rotation_quaternion()
		_own[bone] = _bones.get_bone_global_rest(i).basis.get_rotation_quaternion()
	outer = _near_ones() >= NEAR_ONES and SeaMap.of(enclosure, true).has_room(need + 0.1)
	stay = randf_range(20.0, 34.0) if not outer else randf_range(8.0, 14.0)
	sea = waters()
	position = _some_water()
	rotation.y = randf_range(-0.8, 0.8)


func waters() -> SeaMap:
	return SeaMap.of(enclosure, outer)


func arrive(from: Vector3) -> void:
	if outer:  # the new one is shown first
		outer = false
		sea = waters()
		position = _some_water()
	stay = 60.0
	super(from)
	_leap.tween_callback(func() -> void: wet(position, 60, 5.0, -5.0))


func hit(camera: Camera3D, point: Vector2) -> bool:
	return under < 0.6 and super(camera, point)


func _process(delta: float) -> void:
	super(delta)
	if leaping() and not unseen:
		pose(delta)


func live(delta: float) -> void:
	if moved_out(need):
		_from = position
		_to = position
		return
	match _doing:
		Doing.JUMP:
			_fly(delta)
		Doing.DIVE:
			_diving(delta)
		_:
			_turns(delta)
			_swim_about(delta)
			keep_clear(delta, need, nose, tail)
	if not unseen:
		pose(delta)


func _some_water() -> Vector3:
	return free_water((BEHIND if outer else HOME if randf() < 0.65 or _crowded() else ALL), need + 0.08)


## Penguins are swimming: the pool is theirs.
func _crowded() -> bool:
	return enclosure.residents.any(func(who: Resident) -> bool: return who.swimming())


# --- taking turns ---

func _near_ones() -> int:
	var count := 0
	for pet in enclosure.pets:
		if pet != self and (pet.id == "whale" or (pet is SeaBig and not (pet as SeaBig).outer)):
			count += 1
	return count


func _turns(delta: float) -> void:
	stay -= delta
	if stay > 0.0 or _doing == Doing.SHOW or quiet():
		return
	var near := _near_ones()
	var waiting := false
	for pet in enclosure.pets:
		var other := pet as SeaBig
		if other == null or other == self:
			continue
		if other._doing == Doing.DIVE:  # one after another
			return
		if other.outer and other.stay < 0.0:
			waiting = true
			if outer and other.stay < stay:  # it has been waiting longer
				return
	if outer:
		if near < NEAR_ONES:
			_go_under()
	elif near >= NEAR_ONES or (waiting and near == NEAR_ONES - 1):
		if SeaMap.of(enclosure, true).has_room(need + 0.1):
			_go_under()


func _go_under() -> void:
	_doing = Doing.DIVE
	_dive = 0.0
	_moved_over = false
	wet(position, 24, 3.6, -12.0)


func _diving(delta: float) -> void:
	var before := _dive
	_dive += delta
	if not _moved_over:
		under = smoothstep(0.0, DOWN, _dive)
		position += global_basis.z * 0.35 * delta * (1.0 if sea.room(position + global_basis.z * nose) > 0.3 else 0.0)
		if _dive >= DOWN:
			_moved_over = true
			outer = not outer
			sea = waters()
			stay = randf_range(30.0, 45.0) if not outer else randf_range(9.0, 14.0)
			position = _some_water()
			rotation.y = to_player() + randf_range(-0.8, 0.8)
		return
	under = 1.0 - smoothstep(DOWN + BELOW, DOWN * 1.9 + BELOW, _dive)
	keep_away(delta)
	if before < DOWN + BELOW + 0.35 and _dive >= DOWN + BELOW + 0.35:
		wet(position, 34, 4.2, -10.0)
	if _dive > DOWN * 1.9 + BELOW:
		under = 0.0
		_doing = Doing.REST
		_left = randf_range(3.0, 5.0)


## While it comes up under others: aside (keep_clear without its own hiding).
func keep_away(delta: float) -> void:
	var was := under
	keep_clear(delta, need, nose, tail)
	under = was


# --- swimming ---

func _swim_about(delta: float) -> void:
	_left -= delta
	_pace = lerpf(_pace, 1.0 if _doing == Doing.SWIM else 0.0, 1.0 - exp(-1.8 * delta))
	match _doing:
		Doing.SWIM:
			if swim(delta, cruise() if under < 0.3 else 1.1, 1.1, nose, tail) or _left < 0.0:
				_rest(randf_range(4.0, 8.0))
				if not quiet() and not unseen:
					idle_show()
		Doing.SHOW:
			show_(delta)
		Doing.REST:
			turn_to(resting_angle(), delta, 0.9)
			if _left < 0.0 or under > 0.5:
				_doing = Doing.SWIM
				_left = 14.0
				swim_to(_some_water(), need)


func _rest(seconds: float) -> void:
	_doing = Doing.REST
	_left = seconds
	_face = [-1.0, 1.0].pick_random() * randf_range(0.35, 0.85)


## Its face to the player, or to a penguin on the ice.
func resting_angle() -> float:
	var who := friend(3.4)
	if who and who.on_ground() and _left > 2.5 and not outer:
		return clampf(atan2(who.position.x - position.x, who.position.z - position.z), -1.3, 1.3)
	return to_player() + _face


# --- jumping ---

## Out of the water: so high, so far (rather across the view, where everybody sees it), for so many seconds.
func jump(high: float, far: float, seconds: float, across := 1.0) -> void:
	_doing = Doing.JUMP
	_jump = 0.0
	_high = high
	_air = seconds
	under = 0.0
	_from = position
	_to = position
	var best := -INF
	for i in 14:
		var turn := i * TAU / 14.0
		var way := global_basis.z.rotated(Vector3.UP, turn)
		var to := position + way * far
		var good := absf(way.x) * across + cos(turn) * 0.6
		if good > best and sea.room(to) > need and sea.room(position.lerp(to, 0.5)) > 0.55 and _nobody(to) and _nobody(position.lerp(to, 0.6)):
			best = good
			_to = to


func _nobody(there: Vector3) -> bool:
	return enclosure.pets.all(func(pet: Pet) -> bool: return pet == self or pet.position.distance_to(there) > 0.6 + pet.radius) \
		and enclosure.residents.all(func(who: Resident) -> bool: return who.position.distance_to(there) > 1.2)


## How much of the flight is done: 0 before it, 1 after it.
func flown() -> float:
	return clampf((_jump - _crouch) / _air, 0.0, 1.0)


func _fly(delta: float) -> void:
	var before := _jump
	_jump += delta
	if _to != _from:
		turn_to(atan2(_to.x - _from.x, _to.z - _from.z), delta, 7.0)
	var t := flown()
	position = _from.lerp(_to, t)
	position.y = sea.water + 4.0 * t * (1.0 - t) * _high
	if before < _crouch and _jump >= _crouch:
		wet(position + global_basis.z * 0.3, 20 + int(_high * 14.0), 3.0 + _high, -8.0)
		took_off()
	if before < _crouch + _air and _jump >= _crouch + _air:
		wet(position, 24 + int(_high * 26.0), 3.4 + _high * 1.3, -7.0)
	if _jump > _crouch + _air + _after:
		_rest(randf_range(3.0, 6.0))
		landed()


## Pitch, lift and squash of the body in a jump (added to the resting pose): x, y, z.
func jump_pose() -> Vector3:
	var t := flown()
	if _jump < _crouch:
		var down := smoothstep(0.0, _crouch, _jump)
		return Vector3(-0.7 * down, -0.32 * down, 1.0 - 0.10 * down)
	if t < 1.0:
		return Vector3(lerpf(-0.95, 1.0, smoothstep(0.0, 1.0, t)), -0.30, 1.0 + 0.08 * sin(t * PI))
	var back := smoothstep(0.0, _after, _jump - _crouch - _air)
	return Vector3(lerpf(1.0, 0.0, back), -0.30 * (1.0 - back) - sin(back * PI) * 0.75, 1.0)


# --- for every animal ---

func cruise() -> float:
	return 0.65


## Has just come to rest: a little something, or nothing.
func idle_show() -> void:
	pass


## One frame of Doing.SHOW.
func show_(_delta: float) -> void:
	pass


func took_off() -> void:
	pass


func landed() -> void:
	pass


func pose(_delta: float) -> void:
	pass


## Bends the body at a bone: up, to the side, twisted (in the axes of the animal). long stretches the way to this joint.
func flex(bone: String, up: float, side := 0.0, twist := 0.0, long := 1.0) -> void:
	var i := _bone[bone]
	var own := _own[bone]
	_bones.set_bone_pose_rotation(i, _straight[bone] * (own.inverse() * Quaternion.from_euler(Vector3(up, side, twist)) * own))
	if long != 1.0 or _bones.get_bone_pose_position(i) != _bones.get_bone_rest(i).origin:
		_bones.set_bone_pose_position(i, _bones.get_bone_rest(i).origin * long)
