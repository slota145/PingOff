class_name SeaFlight
extends Node3D
## The captain as a cannonball: out of a gun (or head first from the crow's nest), a splash, a little swim, and a rope brings him back on deck.

signal landed(at: Vector2)
signal back

const SWIM := 1.3
const HOME := 1.1

var eye := Vector3.ZERO
var aim := Vector3.ZERO
var world: SeaWorld
var mine: SeaShipActor
## fly, swim, home
var phase := "fly"
var _who: Penguin
var _rope: MeshInstance3D
var _from := Vector3.ZERO
var _goal := Vector2.ZERO
var _long := 1.5
var _age := 0.0
var _dive := false
var _floor := Vector3.ZERO


## floor_ = where the captain comes down again, in the ship.
func set_up(species: String, from: Vector3, goal: Vector2, dive: bool, ship: SeaShipActor, sea: SeaWorld, floor_: Vector3) -> void:
	mine = ship
	world = sea
	_dive = dive
	_from = from
	_goal = goal
	_floor = floor_
	_long = 1.15 if dive else 1.1 + Vector2(from.x, from.z).distance_to(goal) * 0.018
	_who = Slide._penguin(species)
	var shape: Dictionary = Penguin.SHAPES[species]
	_who.scale = Vector3.ONE * clampf(SeaShipActor.TALL / (float(shape.head_z) + float(shape.head)), 0.3, 1.45) * 1.15
	add_child(_who)
	_who.stance = "swim"
	_who.wings = 1.0
	_who.quack()
	_rope = MeshInstance3D.new()
	var thread := BoxMesh.new()
	thread.size = Vector3(0.1, 0.1, 1.0)
	var look := StandardMaterial3D.new()
	look.albedo_color = Color("#c9a063")
	thread.material = look
	_rope.mesh = thread
	add_child(_rope)
	_rope.hide()
	move(0.0)


func move(delta: float) -> void:
	_age += delta
	var there := Vector3(_goal.x, SeaWaves.height(_goal, world.clock), _goal.y)
	var flat := Vector3(there.x - _from.x, 0, there.z - _from.z)
	var way := flat.normalized() if flat.length() > 0.1 else Vector3.BACK
	var side := Vector3(way.z, 0, -way.x)
	match phase:
		"fly":
			var t := minf(1.0, _age / _long)
			var high := 2.2 if _dive else 3.0 + flat.length() * 0.22
			var at := _from.lerp(there, t) + Vector3.UP * sin(t * PI) * high
			var up := (there.y - _from.y) + cos(t * PI) * PI * high
			_who.position = at
			_who.rotation = Vector3(-atan2(up, flat.length()) + (TAU * t if _dive else 0.0), atan2(way.x, way.z), 0.0 if _dive else _age * 8.0)
			eye = at - way * 8.0 + side * 3.5 + Vector3.UP * 3.4
			aim = at + way * 2.5
			if t >= 1.0:
				phase = "swim"
				_age = 0.0
				Puff.burst(self, there, 70, 22.0, 13.0, Color("#eaffff"), 0.30, 1.4)
				Puff.burst(self, there, 30, 60.0, 7.0, Color("#bfefff"), 0.20, 1.1)
				Sounds.play(self, "sea_crash", -7.0, 1.25)
				Buzz.go(35, 0.45)
				landed.emit(_goal)
		"swim":
			_who.visible = _age > 0.35  # first deep down
			_who.stance = "stand"
			_who.position = there + Vector3.UP * (-0.75 + 0.15 * sin(_age * 7.0))
			_who.rotation = Vector3(0, atan2(-way.x, -way.z), 0.1 * sin(_age * 9.0))
			_who.wings = 1.0
			eye = there - way * 7.0 + side * 3.5 + Vector3.UP * 3.0
			aim = there + Vector3.UP * 0.4
			if _age > 0.4 and not _who.has_meta("up"):
				_who.set_meta("up", true)
				_who.quack()
			if _age > SWIM:
				phase = "home"
				_age = 0.0
				_from = _who.position
				Sounds.play(self, "sea_swing", -4.0, 1.1)
		"home":
			var t := minf(1.0, _age / HOME)
			var goal := mine.global_transform * _floor
			var at := _from.lerp(goal, smoothstep(0.0, 1.0, t)) + Vector3.UP * sin(t * PI) * 5.0
			_who.position = at
			_who.rotation = Vector3(0.3 * cos(t * PI), atan2(goal.x - _from.x, goal.z - _from.z), 0)
			SeaBoardingView._tie(_rope, (_from + goal) / 2.0 + Vector3.UP * 14.0, at + Vector3.UP * 1.4)
			aim = at
			if t >= 1.0:
				back.emit()
