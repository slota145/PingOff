class_name HeroBody
extends RefCounted
## How the hero moves through the city: walking, flying, swinging on a rope, sliding on a road of ice, climbing walls, swimming. No nodes; the picture is made by
## hero_view.gd. Nothing ever hurts, nobody gets stuck: who bumps into a house runs up its wall.

## what (the five later heroes): zoom, hop, spring (how high), flop, burst, flap, portal_in, portal_out, bolt, boulder, fireworks, boomerang (the way), trick (the place or INF)
## what (robots): jump, roll, shift (is it a vehicle now), rockets (the way). what: step, take_off, land (data = how hard), bounce, splash, rope (the anchor), unrope, dash, zip, frost, wall, over, swoop, bees (the way), water (the way)
signal happened(what: String, data: Variant)

const R := 0.75
const TALL := 1.9
const EDGE := 0.75
## The eye this far below level still means: fly level (it looks at the hero from a little above), and this much either way changes nothing.
const LEVEL := 0.12
const CALM := 0.08

var city: HeroCity
var traffic: HeroTraffic
var hero := "captain"
var at := Vector3(0, HeroCity.KERB, 32)
var speed := Vector3.ZERO
## Where it looks: 0 = +z.
var turn := PI
## ground, air, fly, swing, slide, surf, soar (on feathers), blink (between two portals), wall, swim, dash, zip, dig (under the street)
var state := "ground"
var time := 0.0
## What the fingers do: the stick is a way on the ground (world x and z, 0..1 long).
var wish := Vector2.ZERO
var hold := false
var down := false
## Where the eye looks: round like turn, and up (+) or down. One flies and swings that way.
var view := PI
var rise := 0.0
## Pictures ask for these.
var lean := 0.0
var wall := Vector3.ZERO
var anchor := Vector3.ZERO
var rides: HeroTraffic.Car
var target := Vector3.INF
## The robot one sits in ("" = none), and whether it is a vehicle now instead of an animal.
var robot := ""
var machine := false
## It comes down with both fists.
var pound := false
## How long it still flies to what it has aimed at, and how long a push lasts.
var _aimed := 0.0
var _push := 0.0
## How long the rhino still charges.
var _charge := 0.0
## How long the shark still shoots at what it wants to bite, and which way.
var _bite := 0.0
var _dart := Vector3.ZERO
## The leaps of the tiger since it has last touched something, and how long the last one still lasts.
var _leaps := 0
var _pounce := 0.0
## The mech: how long its jets still burn and its beam still shines.
var jets := 0.0
var beam := 0.0
var beam_rest := 0.0
var _strokes := 0
var rest := 0.0
## How far the power that begins now has been charged, and the comet that still flies.
var might := 0.0
var mega := 0.0
## For how long it has been pushing forward.
var _eager := 0.0
var _bend := 0.0
var _free := 0.0
var _launch := 0.0
## The rope of this swing: how long, and how steeply it still has to dive at first (0 = it swings).
var _long := 40.0
var _dive := 0.0
var _from_portal := Vector3.ZERO
var _hopped := false
var _before := Vector3.ZERO
var _path := 0.0
var _heading := PI
var _stuck := 0.0
## The wave under the feet: how high it is now, and where it begins.
var tall := 0.0
var foot := 0.0


func _init(city_: HeroCity, traffic_: HeroTraffic) -> void:
	city = city_
	traffic = traffic_


## How much room it takes.
func wide() -> float:
	return R if robot == "" else {"jet": 2.0, "drive": 1.9, "drill": 1.95, "hover": 2.0, "glide": 1.3, "ride": 1.2, "stomp": 1.35, "charge": 1.35, "giant": 4.2}.get(way(), 1.25)


func high() -> float:
	return 20.0 if giant() else TALL if robot == "" else 2.6 if way() in ["stomp", "charge"] else 2.3


func way() -> String:
	if robot != "":
		return HeroBook.ROBOTS[robot].machine_way if machine else HeroBook.ROBOTS[robot].beast_way
	return HeroBook.HEROES[hero].way


## A robot on its feet: it runs over streets, walls and roofs.
func beast() -> bool:
	return robot != "" and not machine


## The great mech, as tall as a house.
func giant() -> bool:
	return robot == HeroBook.MECH


## How much farther than a penguin it reaches.
func big() -> float:
	return 6.0 if giant() else 2.0 if robot != "" else 0.0


## Its middle: what it collects and what sees its goals.
func heart() -> Vector3:
	return at + Vector3(0, 13.0 if giant() else 1.0, 0)


## A vehicle on wheels or tracks or on a cushion of air.
func rolls() -> bool:
	return robot != "" and way() in ["drive", "drill", "hover", "ride"]


## It can go up walls: the animals and the motorcycle.
func climbs() -> bool:
	return beast() and not giant() or way() in ["ride", "run"]


## The water carries it like a street; the motorcycle and the runner only as long as they are fast, and the ball of fur as long as it bounces.
func floats() -> bool:
	return way() in ["slide", "hover"] or way() in ["ride", "run"] and Vector2(speed.x, speed.z).length() > 16.0 or way() == "leap" and (hold or pound)


## The tiger in a leap, claws ahead.
func pouncing() -> bool:
	return _pounce > 0.0 and way() == "prowl" and state == "air"


## The shark on its way to a bite.
func biting() -> bool:
	return _bite > 0.0 and way() == "glide"


## The rhino runs with its horn down: nothing stops it.
func charging() -> bool:
	return _charge > 0.0 and way() == "charge"


## Is the vehicle of this robot one for the air?
func winged() -> bool:
	return robot != "" and HeroBook.ROBOTS[robot].machine_way == "jet"


func flying() -> bool:
	return state in ["fly", "slide", "surf", "soar"]


func in_air() -> bool:
	return not state in ["ground", "swim"]


func fast() -> float:
	return speed.length()


func front() -> Vector3:
	return Vector3(sin(turn), 0, cos(turn))


## Takes the steepness of the camera (+ = looks down).
func look_along(round_: float, steep: float) -> void:
	view = round_
	var up := LEVEL - steep
	rise = signf(up) * maxf(0.0, absf(up) - CALM)


## The way the eye looks, as one flies it.
func ahead() -> Vector3:
	return Vector3(sin(view) * cos(rise), sin(rise), cos(view) * cos(rise))


# --- robots ---

## Gets into a robot: high up and over the sea it comes as a vehicle.
func board(id: String) -> void:
	var floor_ := maxf(_ground_under(at.y + 1.0), HeroCity.SEA)
	robot = id
	rest = 0.0
	rides = null
	_hopped = false
	machine = winged() and (at.y - floor_ > 9.0 or _ground_under(at.y + 1.0) < HeroCity.SEA)
	pound = false
	_charge = 0.0
	_bite = 0.0
	_pounce = 0.0
	beam = 0.0
	beam_rest = 0.0
	jets = 0.0
	wall = Vector3.ZERO
	at = city.push(at, wide(), high(), _step_up())[0]
	if machine:
		speed.y = maxf(speed.y, 4.0)
		_launch = 0.4
	_go("fly" if machine else "air")


## Out of it again, with a hop.
func leave() -> void:
	if robot == "":
		return
	_out_of_houses()
	if giant():  # out of the doors in its chest
		at += Vector3(0, 14.0, 0) + front() * 3.0
		at = city.push(at, R, TALL, EDGE)[0]
	beam = 0.0
	robot = ""
	machine = false
	pound = false
	_charge = 0.0
	_bite = 0.0
	_pounce = 0.0
	rest = 0.0
	speed = speed.limit_length(26.0)
	if state == "wall":
		speed = wall * 8.0
	speed.y = 15.0
	_go("fly" if way() in ["fly", "buzz", "boost"] and at.y - maxf(_ground_under(at.y), HeroCity.SEA) > 6.0 else "air")
	_free = 0.5


## From the animal into the vehicle and back, wherever it is.
func shift() -> void:
	if robot == "":
		return
	if giant():
		_shine()
		return
	pound = false
	_charge = 0.0
	_bite = 0.0
	_pounce = 0.0
	_out_of_houses()
	if not winged():
		_shift_wheels()
	elif machine:
		machine = false
		speed = speed.limit_length(34.0)
		_hopped = false
		_go("air")
	else:
		if state == "wall":
			at += wall * (1.0 + R)
			speed = wall * 18.0
		machine = true
		speed.y = maxf(speed.y, 17.0)
		_launch = 0.6
		_go("fly")
	at = city.push(at, wide(), high(), EDGE)[0]
	happened.emit("shift", machine)


## The same for a vehicle on wheels: a hop, and out of the water a leap.
func _shift_wheels() -> void:
	var swims := state == "swim"
	if state == "wall":
		at += wall * (1.0 + R)
		speed = wall * 14.0
		turn = atan2(wall.x, wall.z)
	machine = not machine
	_hopped = false
	rides = null
	speed.y = maxf(speed.y, 9.0)
	if swims and (not machine or way() == "ride"):
		speed = front() * 26.0 + Vector3.UP * 32.0
	_heading = turn
	_go("air")
	_free = 0.3


func change(to: String) -> void:
	hero = to
	rest = 0.0
	pound = false
	if state in ["fly", "slide", "surf", "soar", "swing", "wall", "zip", "dash", "blink"]:
		_go({"fly": "fly", "buzz": "fly", "boost": "fly", "slide": "slide", "surf": "surf", "soar": "soar"}.get(way(), "air"))
	if state == "slide":
		_heading = turn
	elif state == "surf":
		_rise()


func _go(to: String) -> void:
	if to != state:
		state = to
		time = 0.0


## The big button goes down.
func tap() -> void:
	if state in ["dash", "zip", "blink"]:
		return
	_free = 0.0
	match way():
		"run": _zoom()
		"leap": _spring_up()
		"boost": _burst()
		"soar": _flap()
		"portal": _blink()
		"giant":  # the jets of the plane: a leap over the roofs, and held it flies
			if state == "air":
				speed.y = maxf(speed.y, 12.0)
			else:
				var on := Vector3(wish.x, 0, wish.y) if wish.length() > 0.2 else Vector3.ZERO
				speed = on * maxf(Vector2(speed.x, speed.z).length(), 30.0) + Vector3.UP * 36.0
				_free = 0.4
			_go("air")
			rides = null
			happened.emit("thrust", at)
		"jet":
			speed += ahead() * 14.0
			happened.emit("roll", at)
		"crawl":
			var on := Vector3(wish.x, 0, wish.y) if wish.length() > 0.2 else Vector3.ZERO
			if state == "air" and _hopped:
				return
			_hopped = state == "air"
			if state == "wall":
				speed = wall * 18.0 + Vector3.UP * 15.0
				turn = atan2(wall.x, wall.z)
			else:
				var flat := Vector3(speed.x, 0, speed.z)
				speed = on * maxf(flat.length(), 24.0) if on != Vector3.ZERO else flat
				speed.y = 25.0 if state != "air" else 21.0
			_go("air")
			_free = 0.3
			rides = null
			happened.emit("jump", at)
		"stomp":
			if state == "air" and _hopped:  # once more: down with both fists
				_plunge()
				return
			_hopped = true
			var flat := Vector3(speed.x, 0, speed.z)
			if state == "wall":
				speed = wall * 22.0 + Vector3.UP * 24.0
				turn = atan2(wall.x, wall.z)
			elif wish.length() > 0.2:
				speed = Vector3(wish.x, 0, wish.y).normalized() * maxf(flat.length(), 33.0) + Vector3.UP * 30.0
			else:
				speed = flat + Vector3.UP * 30.0
			_go("air")
			_free = 0.3
			rides = null
			happened.emit("jump", at)
		"drive":
			if state in ["ground", "swim"]:
				speed = front() * minf(Vector2(speed.x, speed.z).length() + 24.0, 74.0)
			else:
				var up := speed.y
				speed = (Vector3(speed.x, 0, speed.z) + front() * 12.0).limit_length(74.0)
				speed.y = up
			_push = 0.7
			happened.emit("nitro", at)
		"charge":
			if state == "wall":
				speed = wall * 22.0 + Vector3.UP * 20.0
				turn = atan2(wall.x, wall.z)
				_hopped = false
				_go("air")
				_free = 0.3
				happened.emit("jump", at)
				return
			if state == "air":
				if _hopped:
					return
				_hopped = true
			var flat := Vector3(wish.x, 0, wish.y) if wish.length() > 0.2 else front()
			_face(flat)
			speed = Vector3(front().x, 0, front().z) * maxf(Vector2(speed.x, speed.z).length(), CHARGE) + Vector3.UP * (9.0 if state == "air" else 0.0)
			_charge = 1.3
			rides = null
			happened.emit("charge", at)
		"drill":
			if state == "dig":
				if time > 0.25:
					_erupt()
			elif state == "air":
				if not pound:
					_plunge()
			elif state == "ground" and _soft(at):
				_dive_in()
			else:  # no street under it: a leap with the nose ahead
				speed = front() * maxf(Vector2(speed.x, speed.z).length(), 34.0) + Vector3.UP * 24.0
				_go("air")
				_free = 0.3
				happened.emit("erupt", at)
		"glide":  # a great leap like a dolphin, and one more in the air
			if state == "air" and _hopped:
				return
			_hopped = state == "air"
			if state == "wall":
				speed = wall * 24.0 + Vector3.UP * 20.0
				turn = atan2(wall.x, wall.z)
			else:
				if wish.length() > 0.2:
					_face(Vector3(wish.x, 0, wish.y))
				speed = front() * clampf(Vector2(speed.x, speed.z).length() + 8.0, 40.0, 58.0) + Vector3.UP * (27.0 if state != "air" else 22.0)
			var wet := state == "swim"
			_go("air")
			_free = 0.3
			rides = null
			happened.emit("breach", wet)
		"hover":  # the cushion throws it up
			if state == "air" and _hopped:
				return
			_hopped = state == "air"
			speed = Vector3(speed.x, 0, speed.z) + front() * 8.0 + Vector3.UP * (26.0 if state != "air" else 20.0)
			_go("air")
			_free = 0.3
			happened.emit("cushion", at)
		"prowl":  # three leaps in a row, each of them with the claws ahead
			if state != "air":
				_leaps = 0
			if _leaps >= 3:
				return
			_leaps += 1
			if state == "wall":
				speed = wall * 30.0 + Vector3.UP * 22.0
				turn = atan2(wall.x, wall.z)
			else:
				if wish.length() > 0.2:
					_face(Vector3(wish.x, 0, wish.y))
				speed = front() * clampf(Vector2(speed.x, speed.z).length() + 10.0, 48.0, 66.0) + Vector3.UP * (21.0 if state != "air" else 17.0)
			_go("air")
			_free = 0.3
			_pounce = 0.75
			rides = null
			happened.emit("pounce", _leaps)
		"ride":  # off the ground and head over heels, once more in the air
			if state == "air" and _hopped:
				return
			_hopped = state == "air"
			if state == "wall":
				speed = wall * 26.0 + Vector3.UP * 24.0
				turn = atan2(wall.x, wall.z)
			else:
				speed = front() * maxf(Vector2(speed.x, speed.z).length(), 34.0) + Vector3.UP * (26.0 if state != "air" else 21.0)
			_go("air")
			_free = 0.3
			happened.emit("flip", at)
		"fly", "buzz":
			if state in ["ground", "swim", "air", "wall"]:
				if state == "wall":
					speed = wall * 10.0
				speed.y = maxf(speed.y, 15.0)
				_go("fly")
				_launch = 0.5
				rides = null
				happened.emit("take_off", at)
		"slide":
			if state != "slide":
				speed.y = maxf(speed.y, 9.0)
				_heading = turn
				_path = 0.3
				_launch = 0.5
				_go("slide")
				rides = null
				happened.emit("take_off", at)
		"surf":
			if state != "surf":
				_rise()
				_go("surf")
				rides = null
				happened.emit("take_off", at)
		"swing":
			if state == "wall":
				speed = wall * 12.0 + Vector3.UP * 15.0
				turn = atan2(wall.x, wall.z)
				_go("air")
				_free = 0.25
				happened.emit("swoop", at)
			elif state in ["ground", "swim"]:
				speed.y = 21.0
				_go("air")
				_free = 0.3
				rides = null
				happened.emit("swoop", at)
			elif state == "air":
				# one more pull in the air takes it higher
				speed.y = maxf(speed.y, 0.0) + 9.0
				_rope()


# --- the five later heroes ---

## The runner: with the button down, and right after a start.
const RUN := 42.0
const RACE := 66.0
## How far a portal leads.
const PORTAL := 46.0
const BLINK := 0.17


## Off like lightning: on the ground faster and faster, in the air once more up, from a wall away from it.
func _zoom() -> void:
	if state == "air":
		if _hopped:
			return
		_hopped = true
		speed = Vector3(speed.x, 20.0, speed.z)
		_free = 0.25
		happened.emit("hop", at)
		return
	if state == "wall":
		speed = wall * 22.0 + Vector3.UP * 20.0
		turn = atan2(wall.x, wall.z)
		_go("air")
		_free = 0.3
		happened.emit("hop", at)
		return
	var to := wish if wish.length() > 0.2 else Vector2(sin(view), cos(view))
	_face(Vector3(to.x, 0, to.y))
	speed = front() * clampf(Vector2(speed.x, speed.z).length() + 22.0, 50.0, RACE + 8.0)
	if state == "swim":
		at.y += 0.2
		_go("ground")
	_push = 0.8
	rides = null
	happened.emit("zoom", at)


## The ball of fur: up, and once more in the air down on its belly.
func _spring_up() -> void:
	if state == "air":
		if pound or time < 0.12:
			return
		pound = true
		speed = Vector3(speed.x * 0.6, minf(speed.y, 0.0) - 40.0, speed.z * 0.6)
		happened.emit("flop", at)
		return
	var on := Vector3(wish.x, 0, wish.y).normalized() if wish.length() > 0.2 else Vector3.ZERO
	if on != Vector3.ZERO:
		_face(on)
	speed = on * maxf(Vector2(speed.x, speed.z).length(), 26.0)
	_bounce_up(33.0)


func _bounce_up(strong: float) -> void:
	speed.y = strong
	pound = false
	rides = null
	_go("air")
	time = 0.0
	happened.emit("spring", strong)


## Jets in the boots: up, and in the air a push ahead.
func _burst() -> void:
	if state == "fly":
		var to := ahead() if wish.length() < 0.2 or wish.dot(Vector2(sin(view), cos(view))) > 0.3 else Vector3(wish.x, 0, wish.y)
		speed = (speed + to * 30.0).limit_length(82.0)
		happened.emit("burst", at)
		return
	if state == "wall":
		speed = wall * 10.0
	speed.y = maxf(speed.y, 22.0)
	_go("fly")
	_launch = 0.6
	rides = null
	happened.emit("take_off", at)


## One beat of the great feathers: off the ground, or higher and faster.
func _flap() -> void:
	if state == "soar":
		if time < 0.3:
			return
	elif state != "air":
		var on := Vector3(wish.x, 0, wish.y).normalized() if wish.length() > 0.2 else front() * 0.6
		if state == "wall":
			on = wall
		_face(on)
		speed = on * maxf(Vector2(speed.x, speed.z).length(), 17.0) + Vector3.UP * 31.0
		rides = null
		_go("air")
		_free = 0.35
		happened.emit("flap", at)
		return
	else:
		_go("soar")
	time = 0.0
	var flat := Vector3(speed.x, 0, speed.z)
	speed = flat.normalized() * clampf(flat.length() + 7.0, 18.0, maxf(44.0, flat.length())) if flat.length() > 1.0 else front() * 20.0
	speed.y = maxf(speed.y, 0.0) + 15.0 if rise > -0.35 else speed.y
	happened.emit("flap", at)


## On spread feathers: who dives gets fast, who climbs gets slow; they carry for ever, and with the button down they beat by themselves.
func _soar(delta: float) -> void:
	var now := maxf(fast(), 9.0)
	var up := asin(clampf(speed.y / now, -1.0, 1.0))
	if Vector2(speed.x, speed.z).length() > 2.0:
		_heading = atan2(speed.x, speed.z)
	else:
		_heading = turn
	var goal := -0.11
	if wish.length() > 0.1:
		var off := wrapf(atan2(wish.x, wish.y) - _heading, -PI, PI)
		_heading = wrapf(_heading + clampf(off, -2.9 * delta, 2.9 * delta), -PI, PI)
		_bend = lerpf(_bend, -clampf(off * 1.4, -1.0, 1.0), 1.0 - exp(-6.0 * delta))
		if wish.dot(Vector2(sin(view), cos(view))) > 0.2:
			goal = clampf(rise - 0.05, -1.25, 0.8)
	else:
		_bend = lerpf(_bend, 0.0, 1.0 - exp(-5.0 * delta))
	if down:
		goal = -0.95
	if now < 17.0:
		goal = minf(goal, -0.3)
	turn = _heading
	up = lerpf(up, goal, 1.0 - exp(-3.2 * delta))
	now = clampf(now + (-32.0 * sin(up) - (now - 27.0) * 0.24) * delta, 9.0, 78.0)
	speed = Vector3(sin(_heading) * cos(up), sin(up), cos(_heading) * cos(up)) * now
	if hold and time > 0.52 and goal > -0.5:
		_flap()
	at += speed * delta
	_walls(delta)
	var floor_ := _ground_under(at.y + EDGE)
	var car := traffic.under(at, at.y + EDGE)
	if car:
		floor_ = maxf(floor_, HeroTraffic.KINDS[car.kind].tall)
	if floor_ < HeroCity.SEA:  # close over the water it goes on and on
		if at.y < HeroCity.SEA + 0.6:
			at.y = HeroCity.SEA + 0.6
			speed.y = maxf(speed.y, 0.0)
			if now > 20.0:
				happened.emit("spray", at)
			elif not hold:
				at.y = HeroCity.SEA
				_into_water()
	elif at.y < floor_ + 0.15:
		if hold and not down:
			at.y = floor_ + 0.15
			speed.y = maxf(speed.y, 3.0)
			return
		at.y = minf(at.y, floor_)
		speed.y = minf(speed.y, -1.0)
		if not _touch_down():
			at.y = floor_


## Where a portal would let it out again: as far as one sees, in front of nothing but on top of it: a house in the way means its roof.
func portal_goal() -> Vector3:
	var on := ahead()
	if wish.length() > 0.2:
		var flat := wish.normalized()
		on = Vector3(flat.x, 0, flat.y)
		if flat.dot(Vector2(sin(view), cos(view))) > 0.2:
			on = Vector3(flat.x * cos(rise), sin(rise), flat.y * cos(rise))
	var eye := at + Vector3(0, 1.1, 0)
	var out := eye + on * PORTAL
	var hit := city.ray(eye, out)
	if hit:
		var point := eye.lerp(out, float(hit[0]))
		var into := Vector3(on.x, 0, on.z)
		into = into.normalized() if into.length() > 0.05 else front()
		var roof := city.ground(point.x + into.x * 1.7, point.z + into.z * 1.7, 400.0)
		out = Vector3(point.x + into.x * 1.7, roof + 0.1, point.z + into.z * 1.7) if roof > point.y + 0.6 else point
	out.x = clampf(out.x, -330.0, 330.0)
	out.z = clampf(out.z, -330.0, 580.0)
	out.y = clampf(out.y, maxf(city.ground(out.x, out.z, out.y + 1.0), HeroCity.SEA + 0.6), HeroBook.ROOF)
	return city.push(out, R, TALL, EDGE)[0]


func _blink() -> void:
	target = portal_goal()
	_from_portal = at
	_face(target - at)
	speed = (target - at).limit_length(1.0) * 30.0
	rides = null
	_go("blink")
	time = 0.0
	happened.emit("portal_in", at)


func _between(_delta: float) -> void:
	at = _from_portal.lerp(target, clampf(time / BLINK, 0.0, 1.0))
	if time < BLINK:
		return
	at = target
	var flat := Vector3(speed.x, 0, speed.z)
	speed = flat * 0.35 + Vector3.UP * 4.0
	_go("air")
	time = 0.0
	_free = 0.2
	happened.emit("portal_out", at)


# --- the great mech ---

## How deep it stands in the bay, and what it steps over.
const WADE := 4.6
const STEP := 3.2


func _step_up() -> float:
	return 7.0 if giant() else EDGE


## The beam from its chest.
func _shine() -> void:
	if beam_rest > 0.0:
		return
	beam = BEAM
	beam_rest = 4.0
	happened.emit("beam", at)


func _floor() -> float:
	var out := _ground_under(at.y + STEP)
	return out if out > HeroCity.SEA else HeroCity.SEA - WADE


## In the air with the jets on: off to where the eye looks.
func _thrust(delta: float) -> void:
	jets = 0.15
	var flat := Vector2(sin(view), cos(view))
	var on := wish.dot(flat)
	var side := wish - flat * on
	var goal := ((ahead() * on if on > 0.0 else Vector3(flat.x, 0, flat.y) * on) + Vector3(side.x, 0, side.y)) * lerpf(44.0, JETS, smoothstep(0.3, 1.6, _eager))
	speed = speed.lerp(goal, 1.0 - exp(-3.0 * delta))
	if wish.length() > 0.1:
		_turn_to(atan2(wish.x, wish.y), 5.0, delta)
	at += speed * delta
	_walls(delta)
	var low := _floor()
	if at.y < low + 0.1:
		if rise < -0.5:
			_touch_down()
			return
		at.y = low + 0.1
		speed.y = maxf(speed.y, 0.0)


# --- under the streets ---

const BITE := 78.0
const GLIDE := 33.0
## The tiger, and the same with the button down.
const PROWL := 36.0
const SPRINT := 50.0
## The great mech: on foot, and with its jets.
const STRIDE := 24.0
const JETS := 62.0
const BEAM := 1.5
const CHARGE := 60.0
const DIG := 58.0


## Is there a street, snow or a lawn to drill into?
func _soft(where: Vector3) -> bool:
	var low := HeroCity.land(where.x, where.z)
	return low > HeroCity.SEA + 0.05 and absf(where.y - low) < 1.2 and HeroCity.ramp(where.x, where.z) < 0.3 and absf(where.x) < 330.0 and where.z > -330.0


func _dive_in() -> void:
	pound = false
	rides = null
	at.y = HeroCity.land(at.x, at.z)
	_heading = turn
	_go("dig")
	happened.emit("dig", at)


## Under everything: houses, trees and cars. It comes out by itself when nobody holds the button, but never inside a house.
func _dig(delta: float) -> void:
	var now := Vector2(speed.x, speed.z).length()
	now = move_toward(maxf(now, 30.0), DIG + (16.0 if hold else 0.0), 90.0 * delta)
	if wish.length() > 0.1:
		_turn_to(atan2(wish.x, wish.y), 3.4, delta)
	else:
		_bend = 0.0
	speed = front() * now
	var next := at + speed * delta
	traffic.toss(at + front(), 2.6)
	if not _soft(Vector3(next.x, HeroCity.land(next.x, next.z), next.z)):  # here comes the sea, or the end of the world
		if city.inside(at + Vector3(0, 1.0, 0), wide()):
			_out_of_houses()
		_erupt()
		return
	at = Vector3(next.x, HeroCity.land(next.x, next.z), next.z)
	if fmod(time, 0.07) < delta:
		happened.emit("earth", at)
	if time > 1.6 and not hold and not city.inside(at + Vector3(0, 1.0, 0), wide()) or time > 30.0:
		_erupt()


## If it is under a house: on to where the street is free again.
func _out_of_houses() -> void:
	if state != "dig":
		return
	var way_ := front()
	for k in 60:
		var there := at + way_ * k * 1.5
		there.y = HeroCity.land(there.x, there.z)
		if _soft(there) and not city.inside(there + Vector3(0, 1.0, 0), wide() + 0.2):
			at = there
			return
	for k in 240:  # all round, farther and farther
		var a := k * 2.4
		var there := at + Vector3(sin(a), 0, cos(a)) * (2.0 + k * 0.4)
		there.y = HeroCity.land(there.x, there.z)
		if _soft(there) and not city.inside(there + Vector3(0, 1.0, 0), wide() + 0.2):
			at = there
			return


## Out of the ground like a cork.
func _erupt() -> void:
	_out_of_houses()
	speed = front() * clampf(Vector2(speed.x, speed.z).length() * 0.75, 20.0, 50.0) + Vector3.UP * 25.0
	at.y += 0.3
	_go("air")
	_free = 0.35
	happened.emit("erupt", at)


func _plunge() -> void:
	pound = true
	speed = Vector3(speed.x * 0.5, minf(speed.y, 0.0) - 42.0, speed.z * 0.5)
	happened.emit("dive", at)


## The button with the power. target = something in front worth hitting, or INF.
## strong = how far it has been charged, 0..1.
func power(aim: Vector3, look: Vector3, strong := 0.0) -> bool:
	if rest > 0.0:
		return false
	might = strong if robot == "" else 0.0
	var ok := _power(aim, look)
	if might > 0.0:
		rest = 1.1
	might = 0.0
	return ok


func _power(aim: Vector3, look: Vector3) -> bool:
	var toward := (aim - at - Vector3(0, 0.8, 0)) if aim != Vector3.INF else look
	match way():
		"run":
			rest = 0.75
			happened.emit("bolt", toward.normalized())
		"leap":
			rest = 0.9
			if state == "ground":
				_face(toward)
			happened.emit("boulder", toward.normalized())
		"boost":
			rest = 0.9
			happened.emit("fireworks", toward.normalized())
		"soar":
			rest = 1.0
			happened.emit("boomerang", toward.normalized())
		"portal":
			rest = 1.0
			if state == "ground":
				_face(toward)
			happened.emit("trick", look)
		"giant":
			rest = 0.85
			var near := Vector2(toward.x, toward.z).length() < 24.0
			_strokes += 1
			var what: String = (["cut", "chop"][_strokes % 2] if near else "fist" if _strokes % 3 else "chop") if aim != Vector3.INF else ["fist", "cut", "chop"][_strokes % 3]
			_face(toward)
			happened.emit(what, toward.normalized())
		"jet", "crawl":
			rest = 0.75
			happened.emit("rockets", toward.normalized())
		"drive":
			rest = 0.7
			happened.emit("snowballs", toward.normalized())
		"drill":
			rest = 0.9
			if state == "dig":
				_erupt()
			happened.emit("cannon", toward.normalized())
		"glide":
			rest = 0.8
			if state == "wall":
				at += wall * 0.5
			elif state == "swim":
				at.y += 0.6
			var to := toward if aim != Vector3.INF else Vector3(look.x, maxf(look.y, 0.06), look.z)
			_dart = to.normalized() * BITE
			_bite = clampf(toward.length() / BITE, 0.08, 1.6) if aim != Vector3.INF else 0.34
			_face(to)
			rides = null
			_hopped = true
			_go("air")
			happened.emit("lunge", at)
		"prowl":
			rest = 0.9
			happened.emit("blades", toward.normalized())
		"ride":
			rest = 0.8
			happened.emit("slash", toward.normalized())
		"hover":
			rest = 1.0
			happened.emit("tide", toward)
		"charge":
			rest = 0.9
			if state == "ground":
				_face(toward)
				speed *= 0.5
				_charge = 0.0
			happened.emit("stamp", toward)
		"stomp":
			rest = 0.8
			if aim != Vector3.INF:  # a leap right onto it
				var flat := Vector3(aim.x - at.x, 0, aim.z - at.z)
				var long := clampf(flat.length() / 52.0, 0.28, 1.5)
				if state == "wall":
					at += wall * 0.4
				speed = flat / long + Vector3.UP * clampf((aim.y - 1.0 - at.y) / long + HeroBook.FALL * long / 2.0, -30.0, 46.0)
				_face(flat)
				_aimed = long + 0.15
			elif state == "air":
				_plunge()
				return true
			else:
				speed = Vector3(speed.x, 15.0, speed.z) if state != "wall" else wall * 18.0 + Vector3.UP * 10.0
			pound = true
			_hopped = true
			rides = null
			_go("air")
			_free = 0.5
			happened.emit("leap", at)
		"fly":
			rest = 0.9
			speed = toward.normalized() * (78.0 if might <= 0.0 else HeroMight.COMET)
			mega = might
			if state in ["ground", "swim"] and speed.y < 2.0:
				speed.y = 2.0
			_face(speed)
			rides = null
			_go("dash")
			happened.emit("dash", at)
		"swing" when might > 0.0:
			if state == "ground":
				_face(toward)
			happened.emit("net", toward.normalized())
		"swing":
			rest = 0.7
			if aim == Vector3.INF:
				var eye := at + Vector3(0, 1.2, 0)
				var hit := city.ray(eye, eye + look * 95.0)
				aim = eye + look * (95.0 * float(hit[0]) if hit else 38.0)
				aim.y = maxf(aim.y, city.ground(aim.x, aim.z, aim.y + 3.0))
			target = aim
			rides = null
			_face(target - at)
			_go("zip")
			happened.emit("zip", target)
		"slide":
			rest = 1.0
			_face(toward)
			happened.emit("frost", at + Vector3(toward.x, 0, toward.z).normalized() * 9.0)
		"buzz":
			rest = 1.1
			happened.emit("bees", toward.normalized())
		"surf":
			rest = 0.9
			if aim != Vector3.INF:
				_face(toward)
			happened.emit("water", toward.normalized())
	return true


func _face(to: Vector3) -> void:
	if Vector2(to.x, to.z).length() > 0.1:
		turn = atan2(to.x, to.z)
		_heading = turn


func step(delta: float) -> void:
	time += delta
	beam = maxf(0.0, beam - delta)
	beam_rest = maxf(0.0, beam_rest - delta)
	jets = maxf(0.0, jets - delta)
	rest = maxf(0.0, rest - delta)
	_free = maxf(0.0, _free - delta)
	_before = speed
	_launch = maxf(0.0, _launch - delta)
	_push = maxf(0.0, _push - delta)
	_aimed = maxf(0.0, _aimed - delta)
	_charge = maxf(0.0, _charge - delta)
	if hold and way() == "charge" and (_charge > 0.0 or wish.length() > 0.5 and state == "ground"):  # as long as the button is down
		_charge = maxf(_charge, 0.25)
	var stick := wish
	if hold and wish.length() < 0.1 and (state in ["fly", "slide", "swing", "soar"] or way() == "run" and state in ["ground", "swim", "wall"] or way() == "leap" and state == "air" or (rolls() or charging()) and state in ["ground", "swim", "dig"] or way() == "swing" and state in ["air", "wall"] or way() == "prowl" and state in ["ground", "swim", "wall"] or way() == "ride" and state == "wall" or giant()):
		wish = Vector2(sin(view), cos(view))  # the button alone: off to where the eye looks
	var want := wish.length()
	_pounce = maxf(0.0, _pounce - delta)
	_eager = _eager + delta if want > 0.5 else maxf(0.0, _eager - delta * 3.0)
	if beam > 0.0:
		_turn_to(view, 4.0, delta)
	match state:
		"ground":
			if rolls():
				_drive(delta)
			else:
				_walk(delta)
		"air": _fall(delta)
		"fly": _fly(delta)
		"slide": _slide(delta)
		"surf": _surf(delta)
		"soar": _soar(delta)
		"blink": _between(delta)
		"swing": _swing(delta)
		"wall": _climb(delta)
		"swim": _swim(delta)
		"dash": _dash(delta)
		"zip": _zip(delta)
		"dig": _dig(delta)
	if robot != "" and machine and winged() and not state in ["fly", "air"]:  # a plane does not stand about: on the ground it is an animal
		machine = false
		_hopped = false
		happened.emit("shift", false)
	elif machine and winged() and state == "air" and time > 0.3:
		_go("fly")
	if state != "dig" and not giant():
		_fans(delta)
	_edges(delta)
	wish = stick
	lean = lerpf(lean, clampf(_bend, -1.0, 1.0), 1.0 - exp(-7.0 * delta))


func _turn_to(angle: float, rate: float, delta: float) -> void:
	var off := wrapf(angle - turn, -PI, PI)
	var by := clampf(off, -rate * delta, rate * delta)
	turn = wrapf(turn + by, -PI, PI)
	_bend = -clampf(off * 1.3, -1.0, 1.0)


## A prank has hit the hero: it only hops away from there. The great mech does not even feel it.
func knocked(from: Vector3) -> void:
	if giant() or state in ["dash", "zip", "dig", "blink"]:
		return
	var off := Vector3(at.x - from.x, 0, at.z - from.z)
	off = off.normalized() if off.length() > 0.3 else -front()
	if state in ["fly", "swing", "soar"]:
		speed += off * 12.0 + Vector3.UP * 8.0
		return
	if state == "wall":
		at += wall * 0.5
	elif state == "swim":
		at.y += 0.6
	speed = off * (12.0 if robot == "" else 8.0) + Vector3.UP * (13.0 if robot == "" else 9.0)
	rides = null
	_hopped = false
	_go("air")


## It has flown right into something great: back it goes, ready for the next time.
func bounce(from: Vector3) -> void:
	var off := at - from
	off = Vector3(off.x, 0, off.z).normalized() if Vector2(off.x, off.z).length() > 0.3 else -front()
	if state == "zip":
		happened.emit("unrope", at)
	speed = off * 20.0 + Vector3.UP * 13.0
	rest = minf(rest, 0.45)
	_hopped = false
	_free = 0.35
	_go("fly" if way() in ["fly", "boost"] else "air")


func _ground_under(top: float) -> float:
	return city.ground(at.x, at.z, top)


func _wet() -> bool:
	return at.z > HeroCity.SHORE - 1.0 and city.ground(at.x, at.z, at.y + 1.0) < HeroCity.SEA


# --- on the ground ---

func _walk(delta: float) -> void:
	if giant():
		traffic.toss(at + front() * 2.0, 5.0)
	if rides:
		if rides in traffic.cars:
			at += rides.moved
			var off := (at - rides.at).rotated(Vector3.UP, rides.turned)
			at = rides.at + off
			turn += rides.turned
	var icy := way() == "slide"
	var flat := Vector2(speed.x, speed.z)
	var gallop := way() == "buzz"
	var crawl := beast()
	var runs := way() == "run"
	var goal := wish * (STRIDE if giant() else GLIDE if way() == "glide" else (SPRINT if hold else PROWL) if way() == "prowl" else HeroBook.CRAWL if crawl else HeroBook.GALLOP if gallop else lerpf(25.0, RUN, smoothstep(0.1, 1.5, _eager)) + (RACE - RUN if hold else 0.0) if runs else HeroBook.WALK + (4.0 if way() in ["leap", "portal"] else 0.0) + (4.0 if icy else 0.0))
	if charging():
		goal = (wish.normalized() if wish.length() > 0.1 else Vector2(sin(turn), cos(turn))) * CHARGE
		traffic.toss(at + front() * 2.0, 3.0)
	if runs and _push > 0.0 and wish.length() > 0.1:  # right after the start
		goal = goal.normalized() * maxf(goal.length(), flat.length())
	flat = flat.move_toward(goal, ((110.0 if flat.dot(goal) > 0.7 * flat.length() * goal.length() else 230.0) if runs else 150.0 if charging() else 26.0 if icy else 58.0 if gallop or crawl else 70.0) * delta)
	if wish.length() > 0.1:
		_turn_to(atan2(wish.x, wish.y), 4.5 if giant() else 5.0 if charging() else 8.0 if gallop or crawl or runs else 11.0, delta)
	else:
		_bend = 0.0
	speed = Vector3(flat.x, 0, flat.y)
	at += speed * delta
	_walls(delta)
	_settle()


## The truck rolls where its nose looks and slides a little in a bend; the longer it drives the faster, and held it goes off like a rocket.
func _drive(delta: float) -> void:
	rides = null
	var flat := Vector2(speed.x, speed.z)
	var now := flat.length()
	var want := wish.length()
	var goal := 0.0
	if want > 0.1:
		var off := wrapf(atan2(wish.x, wish.y) - turn, -PI, PI)
		_turn_to(atan2(wish.x, wish.y), lerpf(4.6, 2.3, smoothstep(8.0, 60.0, now)), delta)
		goal = lerpf(40.0, 52.0, smoothstep(0.5, 2.5, _eager)) * want + (24.0 if hold else 0.0)
		if way() == "ride":  # the quickest of all on the ground
			goal += (18.0 if hold else 8.0) * want
		goal *= lerpf(1.0, 0.35, smoothstep(0.7, 2.0, absf(off)))
	else:
		_bend = 0.0
	if _push > 0.0:
		goal = maxf(goal, now)
	now = move_toward(now, goal, ((70.0 if way() == "ride" else 46.0) if hold else 44.0 if way() == "ride" else 30.0) * delta if goal > now else (26.0 if want > 0.1 else 34.0) * delta)
	var nose := Vector2(sin(turn), cos(turn))
	var dir := flat.normalized() if flat.length() > 1.0 else nose
	dir = dir.lerp(nose, 1.0 - exp(-(2.9 if way() == "hover" else 6.5) * delta))  # on air it slides round the corner
	flat = (dir.normalized() if dir.length() > 0.05 else nose) * now
	speed = Vector3(flat.x, 0, flat.y)
	at += speed * delta
	_walls(delta)
	_settle()


func _settle() -> void:
	if giant():
		var low := _floor()
		if at.y - low > STEP + 1.5:
			_go("air")
			_free = 0.1
			speed.y = 0.0
		else:
			at.y = lerpf(at.y, low, 0.3)
		return
	var races := way() == "run" and Vector2(speed.x, speed.z).length() > 20.0
	var car := traffic.under(at, at.y + (2.9 if races else EDGE)) if not rolls() else null  # the runner runs right over them
	var floor_ := _ground_under(at.y + EDGE)
	if car and float(HeroTraffic.KINDS[car.kind].tall) >= floor_:
		if rides != car:
			rides = car
		at.y = HeroTraffic.KINDS[car.kind].tall
		return
	rides = null
	if floor_ < HeroCity.SEA:
		if at.y > HeroCity.SEA + 1.0:
			_go("air")
		elif floats():
			at.y = HeroCity.SEA + 0.12  # the water freezes under the feet
		else:
			_into_water()
		return
	if at.y - floor_ > EDGE:
		if beast() and at.y - floor_ > 3.0 and _over_edge():
			return
		_go("air")
		_free = 0.1
		speed.y = 0.0
		if races and at.y - floor_ > 2.5:  # off the roof with a leap
			speed.y = 13.0
			happened.emit("hop", at)
		return
	at.y = floor_


## A robot with many legs walks over the edge of a roof and down the wall.
func _over_edge() -> bool:
	var dir := Vector3(speed.x, 0, speed.z).normalized()
	if dir == Vector3.ZERO:
		return false
	for back: float in [1.0, 2.2]:
		var under := city.push(at - dir * back - Vector3(0, 2.6, 0), wide(), high(), 0.0)
		var out: Vector3 = under[1]
		if out != Vector3.ZERO and out.y == 0.0 and out.dot(dir) > 0.3:
			at = under[0]
			wall = out
			speed = Vector3.ZERO
			rides = null
			_go("wall")
			happened.emit("wall", at)
			return true
	return false


func _into_water() -> void:
	happened.emit("splash", at)
	at.y = HeroCity.SEA
	pound = false
	if way() in ["stomp", "charge"]:  # the vehicle can swim
		machine = true
		happened.emit("shift", true)
	if way() == "crawl":  # up it goes as a vehicle
		at.y += 0.7
		rides = null
		shift()
		return
	if way() == "ride":  # too slow for the water: the tiger swims
		machine = false
		happened.emit("shift", false)
	if way() == "buzz":  # a beetle does not swim: up it goes
		at.y += 0.7
		speed.y = 9.0
		rides = null
		_go("fly")
		return
	speed.y = 0.0
	rides = null
	_go("swim")


func _swim(delta: float) -> void:
	var boat := rolls()
	var fin := way() == "glide"
	var flat := Vector2(speed.x, speed.z).move_toward(wish * HeroBook.SWIM * (3.3 if fin and hold else 2.9 if fin else 1.9 if way() == "surf" else 2.9 if boat and hold else 1.9 if boat else 1.0), (60.0 if fin else 30.0) * delta)
	if (boat or fin) and flat.length() > 12.0 and fmod(time, 0.16) < delta:
		happened.emit("spray", at)
	if way() == "run" and wish.length() > 0.5 and time > 0.3:  # two, three strokes, and it runs on the water
		_turn_to(atan2(wish.x, wish.y), 20.0, delta)
		speed = front() * 24.0
		at.y = HeroCity.SEA + 0.12
		_go("ground")
		return
	if wish.length() > 0.1:
		_turn_to(atan2(wish.x, wish.y), 6.0, delta)
	else:
		_bend = 0.0
	speed = Vector3(flat.x, 0, flat.y)
	at += speed * delta
	at.y = HeroCity.SEA + 0.05 * sin(time * 2.0)
	var floor_ := _ground_under(HeroCity.SEA + 2.4)
	if floor_ > HeroCity.SEA + 0.05:  # a hop onto the shore
		at.y = floor_ + 0.1
		speed.y = 7.0
		_go("air")
		_free = 0.3
		if not boat:
			happened.emit("splash", at)
		return
	_walls(delta)


# --- in the air ---

func _fall(delta: float) -> void:
	if biting():
		_bite -= delta
		speed = _dart
		at += speed * delta
		_walls(delta)
		var floor_ := maxf(_ground_under(at.y + 2.0), HeroCity.SEA)
		at.y = maxf(at.y, floor_ + 0.15)
		if _bite <= 0.0 or state != "air":
			_bite = 0.0
			speed = Vector3(_dart.x, 0, _dart.z) * 0.22 + Vector3.UP * 10.0 if state == "air" else Vector3.ZERO
			_free = 0.3
			happened.emit("bite", at)
		return
	if giant() and hold and _free <= 0.0:
		_thrust(delta)
		return
	var flat := Vector2(speed.x, speed.z)
	if pound and _aimed > 0.0:
		_bend = 0.0  # it flies where it has aimed
	elif wish.length() > 0.1:
		flat = flat.move_toward(wish * maxf(HeroBook.CRAWL if robot != "" else 33.0 if way() == "leap" else 22.0 if way() == "portal" else HeroBook.WALK + 3.0, flat.length()), 52.0 * delta)
		_turn_to(atan2(wish.x, wish.y), 2.6 if rolls() else 7.0, delta)
	else:
		flat = flat.move_toward(Vector2.ZERO, 7.0 * delta)
		_bend = 0.0
	# the shark swims on the air and the cushion carries as long as the button is down
	var soft := hold and way() in ["glide", "hover"] and speed.y < 0.0
	speed = Vector3(flat.x, maxf(speed.y - HeroBook.FALL * (0.35 if soft else 1.0) * delta, -52.0), flat.y)
	if soft:
		speed.y = move_toward(speed.y, maxf(speed.y, -7.0), 80.0 * delta)
	elif way() == "portal":  # magic falls like a feather, and with the button down the next portal opens
		speed.y = maxf(speed.y, -10.0)
		if hold and time > 0.24:
			_blink()
			return
	at += speed * delta
	_walls(delta)
	if state != "air":
		return
	if _touch_down():
		return
	if way() == "soar" and _free <= 0.0 and speed.y < 9.0 and at.y - maxf(_ground_under(at.y), HeroCity.SEA) > 3.0:
		if Vector2(speed.x, speed.z).length() < 14.0:
			speed = Vector3(front().x * 14.0, speed.y, front().z * 14.0)
		_go("soar")
		return
	if way() == "swing" and hold and _free <= 0.0:
		# high up it falls a while before the next rope, so it stays among the roofs
		var low := at.y - maxf(_ground_under(at.y), HeroCity.SEA)
		if speed.y < clampf(4.0 - (low - 9.0) * 0.75, -32.0, 4.0):
			_rope()


## Comes down on something: true if it stands now.
func _touch_down() -> bool:
	if speed.y > 0.5:
		return false
	var car := traffic.under(at, at.y + EDGE + maxf(0.0, -speed.y * 0.03))
	var floor_ := _ground_under(at.y + EDGE) if not giant() else _floor()
	if car and (rolls() or giant()):
		car = null
	if car:
		floor_ = maxf(floor_, HeroTraffic.KINDS[car.kind].tall)
	if floor_ < HeroCity.SEA and giant():
		if at.y <= floor_ + 0.05 and speed.y < -6.0:
			happened.emit("splash", Vector3(at.x, HeroCity.SEA, at.z))
	elif floor_ < HeroCity.SEA:
		if at.y > HeroCity.SEA:
			return false
		if not floats():
			_into_water()
			return true
		floor_ = HeroCity.SEA + 0.12
	if at.y > floor_ + 0.05:
		return false
	for pad in city.trampolines:
		if not giant() and absf(pad.x - at.x) < 2.6 and absf(pad.z - at.z) < 2.6 and absf(pad.y - at.y) < 2.5:
			speed.y = 34.0
			at.y = pad.y + 1.2
			_go("air")
			_free = 0.5
			pound = false
			_hopped = false
			happened.emit("bounce", pad)
			return true
	at.y = floor_
	if car:
		car.squash = 1.0
	var hard := -speed.y
	if way() == "leap" and (hold or pound):  # up again, higher every time
		if pound:
			happened.emit("pound", at)
		_hopped = false
		_bounce_up(47.0 if pound else clampf(hard + 6.0, 30.0, 52.0))
		return true
	happened.emit("land", hard)
	if way() == "drill" and pound and not car and _soft(at):  # right on into the ground
		happened.emit("pound", at)
		speed = front() * 40.0
		_hopped = false
		_dive_in()
		return true
	if giant() and hard > 22.0 or way() == "stomp" and (pound or hard > 27.0) or way() == "drill" and pound or way() == "charge" and hard > 27.0:
		pound = false
		speed *= 0.35
		happened.emit("pound", at)
	speed.y = 0.0
	_hopped = false
	_heading = turn
	_go("ground")
	return true


func _fly(delta: float) -> void:
	var want := wish.length()
	var bug := way() == "buzz"  # not as fast, but it turns on the spot
	var jet := robot != ""
	var boots := way() == "boost"  # hangs in the air by itself, and with the button down it is a rocket
	var full := lerpf(17.0, 26.0, smoothstep(0.3, 1.6, _eager)) if boots else lerpf(46.0, 64.0, smoothstep(0.3, 1.6, _eager)) if jet else lerpf(22.0, 34.0, smoothstep(0.4, 1.6, _eager)) if bug else lerpf(25.0, 42.0, smoothstep(0.5, 2.2, _eager))
	if hold:
		full += 26.0 if jet else 9.0 if bug else 48.0 if boots else 13.0
	# forward is where the eye looks, up and down too; sideways and back stays level
	var flat := Vector2(sin(view), cos(view))
	var on := wish.dot(flat)
	var side := wish - flat * on
	var goal := (ahead() * on if on > 0.0 else Vector3(flat.x, 0, flat.y) * on) + Vector3(side.x, 0, side.y)
	goal *= full
	if down:
		goal.y = minf(goal.y, 0.0) - 30.0
	elif _launch > 0.0 and rise > -0.3:
		goal.y = maxf(goal.y, 15.0)
	elif want < 0.1:
		goal.y = sin(time * 1.6) * 0.35  # hangs in the air
	speed = speed.lerp(goal, 1.0 - exp(-((7.5 if bug else 3.6 if jet else 2.5 if boots and hold else 5.0) if want > 0.1 else 4.0 if bug else 2.6) * delta))
	if want > 0.1:
		_turn_to(atan2(wish.x, wish.y), 9.5 if bug else 7.5, delta)
	else:
		_bend = 0.0
	at += speed * delta
	_walls(delta)
	_low(_lands())


## Arrow down, or a steep dive.
func _lands() -> bool:
	return down or rise < -0.7 and not hold and wish.length() > 0.1


## Close to the ground: who comes down lands, who flies along stays a little over it.
func _low(lands: bool) -> void:
	var floor_ := _ground_under(at.y + EDGE + 0.5)
	var car := traffic.under(at, at.y + EDGE + 0.5)
	if car:
		floor_ = maxf(floor_, HeroTraffic.KINDS[car.kind].tall)
	var sea := floor_ < HeroCity.SEA
	if sea:
		floor_ = HeroCity.SEA + (0.12 if way() == "slide" else 0.6)
	if lands and not sea and at.y < floor_ + 0.5:
		at.y = minf(at.y, floor_)
		speed.y = minf(speed.y, 0.0)
		if not _touch_down():
			at.y = floor_
			_touch_down()
	elif at.y < floor_ + 0.15:
		at.y = floor_ + 0.15
		speed.y = maxf(speed.y, 0.0)
		if sea and fast() > 20.0:
			happened.emit("spray", at)


## On a road of ice that grows under the feet.
func _slide(delta: float) -> void:
	var want := wish.length()
	if want > 0.1:
		var off := wrapf(atan2(wish.x, wish.y) - _heading, -PI, PI)
		_heading = wrapf(_heading + clampf(off, -2.9 * delta, 2.9 * delta), -PI, PI)
		_bend = lerpf(_bend, -clampf(off * 1.5, -1.0, 1.0), 1.0 - exp(-6.0 * delta))
	else:
		_bend = lerpf(_bend, 0.0, 1.0 - exp(-6.0 * delta))
	turn = _heading
	var goal := clampf(rise, -0.9, 0.95) * (1.0 if wish.dot(Vector2(sin(view), cos(view))) > 0.0 else 0.0)
	if down:
		goal = minf(goal, 0.0) - 0.48
	elif _launch > 0.0:
		goal = maxf(goal, 0.35)
	_path = lerpf(_path, goal, 1.0 - exp(-4.0 * delta))
	var full := (lerpf(24.0, 38.0, smoothstep(0.5, 2.4, _eager)) if want > 0.1 else 20.0 if down else 0.0) + (12.0 if down or hold else 0.0)
	var now := lerpf(fast(), full, 1.0 - exp(-(2.2 if full > 1.0 else 3.2) * delta))
	speed = Vector3(sin(_heading) * cos(_path), sin(_path), cos(_heading) * cos(_path)) * now
	at += speed * delta
	_walls(delta)
	_low(_lands())


# --- on the wave ---

func _rise() -> void:
	_heading = turn
	foot = maxf(_ground_under(at.y + EDGE), HeroCity.SEA)
	tall = clampf(at.y - foot, 1.0, HeroBook.TALL_WAVE)


## A wave runs through the streets, up the houses and over the roofs; held it grows, let go it sinks, and arrow down it puts one on the ground.
func _surf(delta: float) -> void:
	var want := wish.length()
	if want > 0.1:
		var off := wrapf(atan2(wish.x, wish.y) - _heading, -PI, PI)
		_heading = wrapf(_heading + clampf(off, -2.7 * delta, 2.7 * delta), -PI, PI)
		_bend = lerpf(_bend, -clampf(off * 1.5, -1.0, 1.0), 1.0 - exp(-6.0 * delta))
	else:
		_bend = lerpf(_bend, 0.0, 1.0 - exp(-6.0 * delta))
	turn = _heading
	var floor_ := _ground_under(at.y + EDGE)
	var sea := floor_ < HeroCity.SEA
	floor_ = maxf(floor_, HeroCity.SEA)
	foot = move_toward(foot, floor_, 60.0 * delta)
	tall = move_toward(tall, 0.0 if down else HeroBook.TALL_WAVE if hold else 3.2, (14.0 if hold else 9.0 if tall > 3.2 else 5.0) * delta)
	var full := (lerpf(23.0, 37.0, smoothstep(0.4, 2.0, _eager)) + (7.0 if sea else 0.0)) * clampf(want * 1.2, 0.0, 1.0) if want > 0.1 else 0.0
	var now := lerpf(Vector2(speed.x, speed.z).length(), full, 1.0 - exp(-(2.6 if full > 1.0 else 2.4) * delta))
	var swell := 0.25 * sin(time * 2.6)
	speed.y = lerpf(speed.y, clampf((floor_ + tall + swell - at.y) * 4.0, -25.0, 26.0), 1.0 - exp(-9.0 * delta))
	speed = Vector3(sin(_heading) * now, speed.y, cos(_heading) * now)
	at += speed * delta
	_walls(delta)
	_low(down and at.y < floor_ + 1.2)


# --- on the rope ---

## The rope flies far ahead, to the houses on both sides of the way; the lower one is, the shorter it is, so the swing just clears the street.
func _rope() -> void:
	var dir := Vector3(wish.x, 0, wish.y) if wish.length() > 0.2 else front()
	_face(dir)
	dir = front()
	var low := at.y - maxf(_ground_under(at.y), HeroCity.SEA)
	_long = clampf(low * 3.0, 42.0, 54.0)
	_dive = clampf(acos(clampf(1.0 - maxf(low - 2.0, 1.0) / _long, 0.0, 1.0)), 0.5, 1.0)
	var eye := at + Vector3(0, 1.5, 0)
	# the middle of the swing; a house near to it holds the rope
	var middle := (dir * sin(maxf(_dive, 0.8)) + Vector3.UP * cos(maxf(_dive, 0.8))) * _long
	anchor = eye + middle
	var best := INF
	for side: float in [0.0, -0.25, 0.25, -0.45, 0.45, -0.7, 0.7, -1.0, 1.0]:
		for high: float in [0.45, 0.65, 0.85]:
			var look := (dir.rotated(Vector3.UP, side) * cos(high) + Vector3.UP * sin(high)) * 95.0
			var hit := city.ray(eye, eye + look)
			if hit and 95.0 * float(hit[0]) > 18.0:
				var off := (look * float(hit[0])).distance_to(middle)
				if off < best:
					best = off
					anchor = eye + look * float(hit[0])
	_path = clampf(atan2(speed.y, maxf(Vector2(speed.x, speed.z).length(), 12.0)), -_dive, 0.0)
	speed = (dir * cos(_path) + Vector3.UP * sin(_path)) * clampf(fast(), 34.0, 56.0)
	_go("swing")
	happened.emit("rope", anchor)


## A long pendulum: down and fast, low over the street, up and slow. The eye says where to, and looking up it lets go higher.
func _swing(delta: float) -> void:
	if wish.length() > 0.15:
		_turn_to(atan2(wish.x, wish.y), 2.8, delta)
		_heading = turn
	else:
		_bend = 0.0
	var now := fast()
	now = clampf(now - 26.0 * sin(_path) * delta + (47.0 - now) * 0.7 * delta, 33.0, 64.0)
	if _dive > 0.0:
		_path = move_toward(_path, -_dive, 5.0 * delta)
		if _path <= -_dive:
			_dive = 0.0
	else:
		_path += now / _long * delta
	var low := at.y - maxf(city.ground(at.x, at.z, at.y + 1.0), HeroCity.SEA)
	if _path < 0.0:  # never through the ground
		var need := _long * (1.0 - cos(_path)) + 1.6
		if low < need:
			_dive = 0.0
			_path = move_toward(_path, 0.0, 3.0 * delta * clampf(need / maxf(low, 0.3), 1.0, 5.0))
	speed = (front() * cos(_path) + Vector3.UP * sin(_path)) * now
	at += speed * delta
	_walls(delta)
	if state != "swing":
		return
	if at.y < maxf(city.ground(at.x, at.z, at.y + EDGE), HeroCity.SEA) + 0.3:
		at.y = maxf(city.ground(at.x, at.z, at.y + EDGE), HeroCity.SEA) + 0.3
		_path = maxf(_path, 0.05)
	# near the ground it swings higher, high up it lets go early: so one stays among the roofs
	var top := clampf(lerpf(0.95, 0.5, (low - 10.0) / 45.0) + rise * 0.6, 0.35, 1.25)
	if not hold or _path > top:
		if not hold:
			speed.y = maxf(speed.y, 0.0) + 7.0
		speed.y = maxf(speed.y, 8.0)
		var flat := Vector2(speed.x, speed.z)
		flat = flat.normalized() * maxf(flat.length(), 31.0)
		speed = Vector3(flat.x, speed.y, flat.y)
		_go("air")
		_free = 0.28
		happened.emit("unrope", at)


func _climb(delta: float) -> void:
	var into := -wall
	var push_ := Vector3(wish.x, 0, wish.y)
	var up := push_.dot(into)
	var side := push_ - into * up
	var bug := way() == "buzz"
	var crawl := climbs()
	var quick := 50.0 if charging() else (58.0 if hold else 42.0) if way() == "run" else (72.0 if hold else 52.0) if way() == "ride" else (46.0 if hold else 34.0) if way() == "prowl" else HeroBook.CRAWL
	if charging() and push_.length() < 0.1:
		up = 1.0
	speed = side * (quick if crawl else 15.0 if bug else 9.0) + Vector3.UP * ((quick if crawl else 25.0 if bug else 19.0) * clampf(up * 1.5, -1.0, 1.0) if absf(up) > 0.2 else 0.0 if crawl else -0.6)
	turn = atan2(into.x, into.z)
	_bend = 0.0
	at += speed * delta
	if speed.y < 0.0:  # down to the street, or to the wider floor under a tower
		var shelf := _ground_under(at.y + 0.9)
		if at.y <= shelf + 0.05:
			at.y = shelf
			speed.y = 0.0
			_go("ground")
			return
	# is the wall still there?
	var probe := city.push(at + into * 0.5, wide(), high(), 0.0)
	var still: Vector3 = probe[1]
	if still == Vector3.ZERO or still.y != 0.0:
		if speed.y > 0.0 or up > 0.2:  # over the edge
			at += into * (1.7 if crawl else 0.9) + Vector3.UP * 0.5
			speed = into * 24.0 + Vector3.UP * 25.0 if way() == "ride" else into * 26.0 + Vector3.UP * 17.0 if way() == "run" else into * 12.0 + Vector3.UP * 4.0 if crawl else into * 9.0 + Vector3.UP * 10.0
			happened.emit("flip" if way() == "ride" else "over", at)
		_go("air")
		_free = 0.35
		return
	wall = still
	at = probe[0]
	var floor_ := _ground_under(at.y + 0.3)
	if at.y <= floor_ + 0.05 and speed.y <= 0.0:
		at.y = floor_
		_go("ground")


func _dash(delta: float) -> void:
	at += speed * delta
	_walls(delta)
	if state != "dash":
		return
	var floor_ := maxf(_ground_under(at.y + 2.0), HeroCity.SEA)
	if at.y < floor_ + 0.1:
		at.y = floor_ + 0.1
		speed.y = maxf(speed.y, 0.0)
	if time > (0.42 if mega <= 0.0 else 0.45 + 0.6 * mega):
		speed = speed.normalized() * (34.0 if mega <= 0.0 else 42.0)
		_eager = 2.0
		_go("fly")
		_low(false)


func _zip(delta: float) -> void:
	var to := target - at - Vector3(0, 0.6, 0)
	var far := to.length()
	speed = to.normalized() * 82.0
	var by := minf(far, 82.0 * delta)
	at += to.normalized() * by
	if far > 2.2 and time < 1.6:
		return
	# has it come to a wall, a roof, or nowhere?
	var into := Vector3(speed.x, 0, speed.z).normalized()
	var roof := city.ground(target.x + into.x * 1.5, target.z + into.z * 1.5, target.y + 13.0)
	happened.emit("unrope", at)
	if roof > target.y + 0.5:  # up the last bit and onto the roof
		at.y = roof + 0.3
		at += into * 1.6
		speed = into * 5.0 + Vector3.UP * 9.0
		_go("air")
		_free = 0.4
		happened.emit("over", at)
		return
	var pushed := city.push(at, wide(), high(), EDGE)
	at = pushed[0]
	speed = into * 14.0 + Vector3.UP * 11.0
	_go("air")
	_free = 0.35
	if (pushed[1] as Vector3).length() > 0.5 and (pushed[1] as Vector3).y == 0.0:
		wall = pushed[1]
		speed = Vector3.ZERO
		_go("wall")
		happened.emit("wall", at)


# --- walls, wind, the end of the world ---

func _walls(delta: float) -> void:
	if rolls():  # who is in the way hops over it
		if at.y < 3.0:
			traffic.toss(at + front() * 1.6, 3.6)
		# a long nose stays out of the walls too
		var tip := at + front() * 2.0
		var nose := city.push(tip, 1.5, high(), EDGE if state in ["ground", "air", "swim"] else 0.3) if state != "wall" else [tip, Vector3.ZERO]
		if way() == "ride" and wish.length() > 0.5 and wish.dot(Vector2(nose[1].x, nose[1].z)) < -0.35:
			pass  # up the wall it goes
		elif (nose[1] as Vector3).y == 0.0 and nose[1] != Vector3.ZERO:
			var back := (nose[0] as Vector3) - tip
			at += Vector3(back.x, 0, back.z)
			var hit := -speed.dot(nose[1])
			if hit > 0.0:
				speed += (nose[1] as Vector3) * hit
				if hit > 14.0:
					happened.emit("bump", at)
	else:
		if charging() and at.y < 3.0:
			traffic.toss(at + front() * 2.0, 3.0)
		at = traffic.push(at, wide(), EDGE) if at.y < 6.0 and not giant() and not (way() == "run" and fast() > 20.0) else at
	var out := city.push(at, wide(), high(), _step_up() if giant() else EDGE if state in ["ground", "air", "swim"] else 0.3)
	var normal: Vector3 = out[1]
	at = out[0]
	if normal == Vector3.ZERO:
		_stuck = 0.0
		return
	if normal == Vector3.DOWN:
		speed.y = minf(speed.y, 0.0)
		_path = minf(_path, 0.0)
		return
	var into := -speed.dot(normal)
	if into <= 0.0:
		return
	if state == "swing" and into < fast() * 0.7:  # brushes along the houses and swings on
		speed += normal * into
		turn = atan2(speed.x, speed.z)
		_heading = turn
		return
	if (way() in ["swing", "buzz"] or climbs()) and state in ["swing", "air", "ground", "swim"] and (state != "ground" or wish.length() > 0.5) and (state != "air" or _free <= 0.0 or into > 8.0):
		if Vector2(wish.x, wish.y).dot(Vector2(normal.x, normal.z)) < -0.35 or state == "swing" or charging() and into > 25.0:
			if charging() and into > 25.0:  # the houses shake, and up it runs
				_charge = maxf(_charge, 0.8)
				happened.emit("ram", at)
			wall = normal
			speed = Vector3.ZERO
			rides = null
			_go("wall")
			_hopped = false
			happened.emit("wall", at)
			if pound:
				pound = false
				happened.emit("pound", at)
			return
	if way() == "leap" and state == "air" and not pound and into > 4.0 and Vector2(wish.x, wish.y).dot(Vector2(normal.x, normal.z)) < -0.35:  # off the wall and higher up
		speed = normal * 7.0
		_bounce_up(28.0)
		return
	speed += normal * into
	match state:
		"fly", "slide", "surf", "dash", "soar":  # up along the wall: no house stops a hero
			_stuck += delta
			if not down and (rise > -0.25 or state in ["surf", "dash"]):
				var lift := clampf(into * 0.9, 12.0, 34.0)
				at.y += lift * delta
				speed.y = maxf(speed.y, lift * 0.7)
				if state == "surf":
					tall = maxf(tall, at.y - foot + 2.5)
			if state == "dash":
				_go("fly")
				happened.emit("bump", at)
		"air":
			_bend = 0.0
			if jets > 0.0 and rise > -0.25:
				var lift := clampf(into, 14.0, 40.0)
				at.y += lift * delta
				speed.y = maxf(speed.y, lift * 0.7)


func _fans(delta: float) -> void:
	if state in ["ground", "zip", "dash", "blink"]:
		if state == "ground":
			for fan in city.fans:
				if absf(fan.x - at.x) < 1.9 and absf(fan.z - at.z) < 1.9 and absf(at.y - fan.y) < 1.6:
					speed.y = 20.0
					at.y += 0.4
					_go("air")
					_free = 0.8
					happened.emit("wind", fan)
		return
	for fan in city.fans:
		if absf(fan.x - at.x) < 2.3 and absf(fan.z - at.z) < 2.3 and at.y > fan.y and at.y < fan.y + 24.0:
			speed.y = minf(speed.y + 90.0 * delta, 30.0)
			if state == "air" and way() == "swing":
				_free = 0.3
			if time > 0.2 and speed.y > 12.0 and _before.y < 12.0:
				happened.emit("wind", fan)


func _edges(delta: float) -> void:
	var out := Vector3.ZERO
	out.x = -signf(at.x) * maxf(0.0, absf(at.x) - 335.0)
	out.z = -maxf(0.0, at.z - 585.0) + maxf(0.0, -335.0 - at.z)
	if out != Vector3.ZERO:
		at += out * minf(1.0, delta * 3.0)
	if at.y > HeroBook.ROOF:
		at.y = HeroBook.ROOF
		speed.y = minf(speed.y, 0.0)
	var land := HeroCity.land(at.x, at.z)
	if at.y < land - 0.02 and land > HeroCity.SEA:
		at.y = land
		if state in ["air", "swing", "dash", "soar"] and speed.y < 0.0:
			_touch_down()
