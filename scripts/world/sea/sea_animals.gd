class_name SeaAnimals
extends Node3D
## Guests of the sea: dolphins that jump beside the ship, turtles, a friendly serpent at night and the whale with its fountain of coins; also the gull
## that shows the way to the chosen place.

const VISIT := 14.0

var world: SeaWorld
var gull: Node3D
var whale: Node3D
var whale_at := Vector2.ZERO
var _aside := Vector2.ZERO
var _guests: Array[Dictionary] = []
var _next := 9.0
var _time := 0.0
var _show := 0.0
var _gull_at := Vector3.ZERO


func set_up(sea: SeaWorld) -> void:
	world = sea
	gull = SeaKit.light("gull_fly")
	add_child(gull)
	gull.hide()
	whale = SeaKit.light("whale")
	add_child(whale)


func _process(_delta: float) -> void:
	pass


## me = the player's ship, course = where to (INF = nowhere).
func move(delta: float, me: SeaShip, course: Vector2, awake: bool) -> void:
	_time += delta
	_lead(delta, me, course)
	_whale(delta, me)
	_next -= delta
	if _next <= 0.0 and me.speed > 4.0 and _guests.is_empty() and awake:
		_next = randf_range(16.0, 30.0)
		_invite(me)
	for guest: Dictionary in _guests.duplicate():
		guest.time += delta
		var node: Node3D = guest.node
		var t: float = guest.time
		if t > VISIT:
			_guests.erase(guest)
			node.queue_free()
			continue
		var side: Vector2 = me.left() * float(guest.side)
		if guest.what == "dolphin":
			# along with the ship: a jump every two seconds
			var place := me.at + side + me.ahead() * (lerpf(-14.0, 16.0, t / VISIT) + float(guest.back))
			var k := fmod(t + float(guest.back) * 0.13, 2.1) / 1.25
			var high := sin(minf(k, 1.0) * PI) * 2.6 - 1.5 if k < 1.0 else -1.8
			node.position = Vector3(place.x, SeaWaves.height(place, world.clock) + high, place.y)
			node.rotation = Vector3(-cos(minf(k, 1.0) * PI) * 0.8, me.yaw, 0)
			node.visible = k < 1.0
			var under := k >= 1.0
			if under != bool(guest.under):
				guest.under = under
				if node.position.distance_to(Vector3(me.at.x, 0, me.at.y)) < 40.0:
					Puff.burst(self, node.position + Vector3(0, 1.5, 0), 14, 40.0, 4.0, Color("#eaffff"), 0.12)
		else:
			var place: Vector2 = guest.at
			guest.at = place + Vector2(sin(guest.yaw), cos(guest.yaw)) * delta * 1.2
			var up := smoothstep(0.0, 2.0, t) * smoothstep(VISIT, VISIT - 2.0, t)
			node.position = Vector3(place.x, SeaWaves.height(place, world.clock) - 4.0 * (1.0 - up), place.y)
			node.rotation = Vector3(0.05 * sin(t * 1.3), guest.yaw, 0.06 * sin(t * 1.7))
			for part: Node3D in node.find_children("Flip*", "Node3D", true, false):
				part.rotation.y = 0.5 * sin(t * 2.2 + (PI if "R" in part.name else 0.0))
			var head := node.find_child("Head", true, false) as Node3D
			if head:
				head.rotation.y = 0.35 * sin(t * 0.9)


func _invite(me: SeaShip) -> void:
	var sea := SeaChart.sea_at(me.at)
	var what: String = {"night": "serpent", "ice": "dolphin"}.get(sea, "dolphin" if randf() < 0.65 else "turtle")
	var side := -1.0 if randf() < 0.5 else 1.0
	if what == "dolphin":
		for i in 2:
			var node := SeaKit.light(what)
			add_child(node)
			node.hide()
			_guests.append({"what": what, "node": node, "time": 0.0, "side": side * (7.5 + i * 2.6), "back": -4.0 * i, "under": true})
		return
	var there := me.at + me.ahead() * 42.0 + me.left() * side * 15.0
	var node := SeaKit.light(what)
	add_child(node)
	node.position.y = -9.0
	_guests.append({"what": what, "node": node, "time": 0.0, "at": there, "yaw": me.yaw + PI * 0.6 * side, "side": 0.0})


func _lead(delta: float, me: SeaShip, course: Vector2) -> void:
	if course == Vector2.INF:
		gull.hide()
		return
	var to := course - me.at
	var far := minf(to.length(), 24.0)
	var goal := me.at + to.normalized() * far
	var there := Vector3(goal.x, 6.5 + 0.8 * sin(_time * 1.3) + (0.0 if to.length() > 24.0 else 1.0), goal.y)
	if not gull.visible:
		_gull_at = Vector3(me.at.x, 9.0, me.at.y)
		gull.show()
	_gull_at = _gull_at.lerp(there, 1.0 - exp(-1.8 * delta))
	gull.position = _gull_at
	gull.rotation = Vector3(0.05 * sin(_time * 2.0), lerp_angle(gull.rotation.y, atan2(to.x, to.y), 1.0 - exp(-3.0 * delta)), 0.10 * sin(_time * 1.6))
	for wing: String in ["WingL", "WingR"]:
		var part := gull.find_child(wing, true, false) as Node3D
		if part:
			part.rotation.z = (0.45 * sin(_time * 8.0) + 0.1) * (1.0 if wing == "WingL" else -1.0)


func spout() -> void:
	_show = 6.0


func _whale(delta: float, me: SeaShip) -> void:
	_show = maxf(0.0, _show - delta)
	whale.visible = whale_at.distance_to(me.at) < 300.0
	if not whale.visible:
		return
	var up := 0.25 * sin(_time * 0.9)
	if _show > 0.0:
		up += sin(minf(1.0, (6.0 - _show) / 1.2) * PI) * 0.8
	var off := whale_at - me.at
	var room := float(me.numbers.wide) * 0.5 + 6.5
	var wished := Vector2.ZERO
	if off.length() < room + 8.0:  # it makes room: beside the ship, never under it
		var side := Vector2(cos(me.yaw), -sin(me.yaw))
		var by := off.dot(side)
		wished = side * ((room if by >= 0.0 else -room) - by) * clampf((room + 8.0 - off.length()) / 6.0, 0.0, 1.0)
	_aside = _aside.lerp(wished, 1.0 - exp(-3.0 * delta))
	var here := whale_at + _aside
	whale.position = Vector3(here.x, SeaWaves.height(here, world.clock) * 0.7 + up, here.y)
	whale.rotation = Vector3(0.05 * sin(_time * 0.9), 0.8, 0.03 * sin(_time * 0.7))
	var tail := whale.find_child("Tail", true, false) as Node3D
	if tail:
		tail.rotation.x = 0.22 * sin(_time * (5.0 if _show > 0.0 else 1.6))
