class_name SeaPet
extends Pet
## What the friends from the sea have in common: moving parts, eyes, swimming round the ice and the penguins, a dive when somebody comes too close.

## The eyes laugh for so many seconds.
var joy := 0.0
var sea: SeaMap
## How deep it hides under the water: 0..1.
var under := 0.0
## The point of the model everything turns round, and where it is now.
var hub := Vector3.ZERO
var at := Vector3.ZERO
var _parts: Dictionary[String, Node3D] = {}
var _built: Dictionary[String, Transform3D] = {}
var _eyes: Array[Node3D] = []
var _laughs: Array[Node3D] = []
var _next_blink := 1.0
var _blink := 0.0
var _laughing := false
var _route := PackedVector3Array()
var _friend: Resident
var _next_look := 0.0
## Closest swimmer: metres between the two bodies. It dives when that is less than shy.
var _gap := 9.0
var shy := 0.28


func setup() -> void:
	for node: Node3D in model.find_children("*", "Node3D", true, false):
		_parts[node.name] = node
		_built[node.name] = node.transform
	for side: String in ["L", "R"]:
		if _parts.has("Eye" + side):
			_eyes.append(_parts["Eye" + side])
			_laughs.append(_parts["Joy" + side])
	sea = SeaMap.of(enclosure)


## Out of the way of the care in one hop, not next to it again.
func _process(delta: float) -> void:
	if not swimmer and not leaping() and enclosure.care.who:
		var who := enclosure.care.who.position
		if who.distance_to(position) < 1.8:
			var land := enclosure.map.land_at(position)
			var best := enclosure.map.random_place(land)
			for i in 8:
				var there := enclosure.map.random_place(land)
				if best.distance_to(who) < 2.2 and there.distance_to(who) > best.distance_to(who):
					best = there
			leap(best)
	super(delta)


## The player is busy with an egg, a penguin or the shop: no big shows now.
func quiet() -> bool:
	return enclosure.egg.active or enclosure.care.who != null or enclosure.building


func sound(clip: String, volume_db: float, pitch := 1.0) -> void:
	if not unseen:
		Sounds.play(self, clip, volume_db, pitch)


# --- the pose ---

## Turns a part round its joint, from the way it was built.
func bend(part: String, angles: Vector3, shift := Vector3.ZERO, size := Vector3.ONE) -> void:
	var rest := _built[part]
	_parts[part].transform = Transform3D(Basis.from_euler(angles) * rest.basis.orthonormalized().scaled_local(size), rest.origin + shift)


## Puts the model in this pose: its hub at this point (in the space of the pet).
func hold(pose: Basis, there: Vector3) -> void:
	at = there
	model.transform = Transform3D(pose, there - pose * hub)


func blink(delta: float) -> void:
	joy -= delta
	if (joy > 0.0) != _laughing:
		_laughing = joy > 0.0
		for i in _eyes.size():
			_eyes[i].visible = not _laughing
			_laughs[i].scale = Vector3.ONE * (1.0 if _laughing else 0.001)
	_next_blink -= delta
	if _next_blink < 0.0:
		_next_blink = randf_range(1.6, 5.0)
		_blink = 1.0
	if _blink > 0.0:
		_blink = maxf(0.0, _blink - delta * 5.0)
		var open := 1.0 - sin(_blink * PI) * 0.92
		for eye in _eyes:
			eye.scale = Vector3(1, open, 1)


# --- the others ---

## The penguin nearest to it, looked up twice a second; null = nobody within so many metres.
func friend(far: float) -> Resident:
	if not is_instance_valid(_friend):
		_friend = null
	_next_look -= get_process_delta_time()
	if _next_look <= 0.0:
		_next_look = 0.5
		_friend = null
		var closest := 6.0
		for who in enclosure.residents:
			if not is_instance_valid(who):
				continue
			var gap := who.position.distance_to(position)
			if gap < closest and who.visible:
				closest = gap
				_friend = who
	return _friend if is_instance_valid(_friend) and _friend.position.distance_to(position) < far else null


## The angle to turn the head to look there: to the side and up, within what a neck can do.
func glance(to: Vector3, eyes_at: float, most := 0.8) -> Vector2:
	var gap := to - position
	return Vector2(clampf(angle_difference(rotation.y, atan2(gap.x, gap.z)), -most, most),
		clampf(atan2(to.y - position.y - eyes_at, Vector2(gap.x, gap.z).length()), -0.4, 0.7))


## The angle that shows its face to the player.
func to_player() -> float:
	var eye := enclosure.camera.global_position
	return atan2(eye.x - position.x, eye.z - position.z)


## Penguins strolling near turn to it and are glad; dance = more of them, and they dance.
func admire(far := 4.5, dance := false) -> void:
	if quiet():
		return
	var count := 0
	for who in enclosure.residents:
		var idle := who.walking() or (dance and who.on_ground() and not who.steps.is_empty() and who.steps[0].has("wait") and who.stance == "stand")
		if count < (5 if dance else 3) and idle and who.toy == "" and who != enclosure._slide_user and not is_instance_valid(who.carried) and not who.busy and who.position.distance_to(position) < far:
			count += 1
			var to := position - who.position
			who.stop()
			who.steps.append({"face": atan2(to.x, to.z)})
			who.steps.append({"trick": "dance" if dance else ["hop", "flap"].pick_random()})
			who.steps.append({"trick": "dance" if dance else "hop"})


## On the snow: steps aside so that nobody walks through it.
func give_way(delta: float, wide: float) -> void:
	var push := Vector3.ZERO
	for who in enclosure.residents:
		if who.on_ground():
			push += _shove(who.position, wide)
	for pet in enclosure.pets:
		if pet != self and not pet.leaping():
			push += _shove(pet.position, radius + pet.radius)
	if push == Vector3.ZERO:
		return
	var to := position + push.limit_length(1.0) * 1.6 * delta
	if enclosure.map.is_free(to):
		position = Vector3(to.x, enclosure.map.height_at(to), to.z)


func _shove(from: Vector3, wide: float) -> Vector3:
	var gap := position - from
	if absf(gap.y) > 0.5:
		return Vector3.ZERO
	gap.y = 0.0
	var far := gap.length()
	return Vector3.ZERO if far > wide else (gap / far if far > 0.01 else Vector3.RIGHT) * (1.2 - far / wide)


# --- in the water ---

## The sea it lives in now.
func waters() -> SeaMap:
	return SeaMap.of(enclosure)


## The bay has grown over this water: leaves for a better place. True = it has just jumped.
func moved_out(need: float) -> bool:
	var now := waters()
	if now == sea:
		return false
	sea = now
	_route.clear()
	if swimmer and sea.room(position) < need:
		leap(sea.near(position, need), 0.9)
		return true
	return false


## A place in the water away from everybody else.
func free_water(part: Rect2, need: float) -> Vector3:
	var best := Vector3.ZERO
	var most := -1.0
	for i in 6:
		var there := sea.spot(part, need)
		var gap := 5.0
		for pet in enclosure.pets:
			if pet != self:
				gap = minf(gap, pet.position.distance_to(there))
		for who in enclosure.residents:
			gap = minf(gap, who.position.distance_to(there))
		if gap > most:
			most = gap
			best = there
	return best


func swim_to(to: Vector3, need: float) -> void:
	_route = sea.way(position, to, need)


## Swims along its route like a little boat; true = it is there. nose, tail: metres from the middle.
func swim(delta: float, speed: float, turn: float, nose := 0.0, tail := 0.0) -> bool:
	if _route.is_empty():
		return true
	var to := _route[0] - position
	to.y = 0.0
	if to.length() < (0.25 if _route.size() == 1 else 0.45):
		_route.remove_at(0)
		return _route.is_empty()
	var left := angle_difference(rotation.y, atan2(to.x, to.z))
	rotation.y += clampf(left * 3.0, -turn, turn) * delta
	var pace := speed * clampf(1.25 - absf(left), 0.12, 1.0)
	position += global_basis.z * pace * delta
	return false


## Turns on the spot.
func turn_to(angle: float, delta: float, turn: float) -> void:
	rotation.y += clampf(angle_difference(rotation.y, angle) * 2.5, -turn, turn) * delta


## Keeps away from the ice with its whole length, and lets swimming penguins and other animals pass.
func keep_clear(delta: float, need: float, nose := 0.0, tail := 0.0) -> void:
	_gap = 9.0
	var push := Vector3.ZERO
	var ahead := global_basis.z
	for who in enclosure.residents:
		if who.away and who.toy == "" and who.position.y < 0.0:
			push += _dodge(who.position, 0.42, ahead, nose, tail)
	for pet in enclosure.pets:
		if pet != self and pet.swimmer and pet.position.y < -0.3 and (pet.radius > radius or (pet.radius == radius and pet.get_index() < get_index())):  # the smaller one gives way
			push += _dodge(pet.position, pet.radius, ahead, nose, tail)
	position += push.limit_length(1.0) * 0.9 * delta
	if nose > 0.0:
		for end: float in [nose, -tail]:
			var tip := position + ahead * end
			if sea.room(tip) < 0.3:
				position += sea.away(tip) * minf(0.3 - sea.room(tip), 1.4 * delta)
	for i in 6:
		var lack := need - sea.room(position)
		if lack <= 0.0:
			break
		position += sea.away(position) * minf(lack, 1.0 * delta if lack < need * 0.4 else 0.1)
	position.y = sea.water
	# somebody swims right here: under the water nobody bumps into anybody
	var hide_ := _gap < shy or (under > 0.4 and _gap < shy + 0.27)
	under = move_toward(under, 1.0 if hide_ else 0.0, delta * (3.4 if hide_ else 1.6))


func _dodge(from: Vector3, wide: float, ahead: Vector3, nose: float, tail: float) -> Vector3:
	var gap := from - position
	gap.y = 0.0
	gap -= ahead * clampf(gap.dot(ahead), -tail * 0.6, nose * 0.6)
	var far := gap.length()
	_gap = minf(_gap, far - wide - radius)
	return Vector3.ZERO if far > wide + radius + 0.7 else -(gap / far if far > 0.01 else Vector3.RIGHT) * (1.3 - (far - wide - radius) / 0.7)


func wet(there: Vector3, amount: int, speed := 3.4, volume_db := -9.0) -> void:
	if unseen:
		return
	enclosure.drops(Vector3(there.x, sea.water + 0.08, there.z), amount, 45.0, speed)
	sound("splash", volume_db, randf_range(0.85, 1.05))
