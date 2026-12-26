class_name Floater
extends Buddy
## Friends that float in the air (cloud, firefly): they drift straight over everything, never in front of the egg or the care.

## How high over the snow, and how quickly it drifts.
var high := 2.0
var ease_ := 1.0
var _goal := Vector3.ZERO
var _drift := Vector3.ZERO


func setup() -> void:
	model.position.y = tall / 2.0  # the pivot of the model is in the middle
	super()
	swimmer = true
	position = _air(position)
	_goal = position


func aloft() -> bool:
	return true


## Over this place, at its height.
func _air(at: Vector3) -> Vector3:
	return Vector3(at.x, enclosure.map.height_at(at) + high, at.z)


func go_and(to: Vector3, speed: float, what := "idle", seconds := 2.0) -> void:
	begin("drift", 14.0)
	_then = what
	_then_lasts = seconds
	_goal = _air(to)
	ease_ = speed


func leap(to: Vector3, seconds := 0.8) -> void:
	super(_air(to), seconds)
	_goal = _air(to)
	_drift = Vector3.ZERO


func arrive(from: Vector3) -> void:
	var home := position
	position = from
	leap(home, 1.3)


## Down from a leap: it has never been down.
func land() -> void:
	begin("idle", 0.8)
	if _again:
		_again = false
		trick()


func live(delta: float) -> void:
	clock += delta
	if watching() and _in_view(position) and (doing != "drift" or _in_view(_goal)):
		_make_way()
	if doing == "leap":
		land()
	elif doing == "drift":
		if clock > lasts or position.distance_to(_goal) < 0.12:
			begin(_then, _then_lasts)
	elif clock > lasts:
		if watching():
			begin("look", 1.5)
		elif doing in ["idle", "look", "rest", "sit"]:
			whim()
		else:
			begin("idle", randf_range(0.6, 1.8))
	var to := _goal - position
	_drift = _drift.lerp(to.limit_length(1.0) * ease_ * minf(1.0, to.length() * 1.6), 1.0 - exp(-2.5 * delta))
	position += _drift * delta
	rotation.y = lerp_angle(rotation.y, clampf(_drift.x * 0.7, -0.8, 0.8), 1.0 - exp(-3.0 * delta))


## Between the player and the egg, or over the one that is cared for.
func _in_view(at: Vector3) -> bool:
	if enclosure.egg.active:
		var ground := Vector3(at.x, 0, at.z)
		return enclosure.egg.blocks(ground) or enclosure.egg.blocks(ground + Vector3(1.0, 0, 0)) or enclosure.egg.blocks(ground - Vector3(1.0, 0, 0))
	if is_instance_valid(enclosure.care.who):
		var gap := at - enclosure.care.who.position
		return absf(gap.x) < 2.6 and gap.z > -2.0
	return false


func _make_way() -> void:
	var side := -1.0 if position.x < Enclosure.CARE_SPOT.x else 1.0
	var middle := enclosure.care.who.position if is_instance_valid(enclosure.care.who) else enclosure.egg.position
	var to := middle + Vector3(side * 3.4, 0, -3.6)
	go_and(to, 3.2, "look", 3.0)


## A place in the air over the snow, not over another floating one; away from the middle.
func _somewhere() -> Vector3:
	var best := position
	var most := -INF
	for i in 8:
		var at := enclosure.map.random_place(randi() % enclosure.map.banks.size())
		var good := randf() + minf(at.distance_to(Enclosure.CARE_SPOT), 5.0) * 0.25
		for pet in enclosure.pets:
			if pet != self and pet is Floater and pet.position.distance_to(_air(at)) < 1.5:
				good -= 2.0
		if good > most and at.z < 3.0:
			most = good
			best = at
	return best


## A penguin on the snow that can be visited now, or null.
func _somebody(napping := false) -> Resident:
	var near: Array[Resident] = []
	for who in enclosure.residents:
		if who.on_ground() and who.visible and enclosure.island.at(who.position) == null and (not napping or who.stance == "nap"):
			near.append(who)
	return near.pick_random() if not near.is_empty() else null


## Still there for it?
func _with_friend() -> bool:
	return is_instance_valid(friend) and friend.visible and friend.on_ground() and absf(friend.position.x) < 16.5 and enclosure.island.at(friend.position) == null and not watching()
