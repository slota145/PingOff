class_name HeroTraffic
extends RefCounted
## Cars round the blocks, a tram round the park: where they are, without nodes. Everybody keeps right and always turns right, so nobody meets anybody. One can stand on
## their roofs and ride along; a car waits when a hero is in front of it.

## long and wide = halves of the box, tall = the roof, fast = m/s
const KINDS: Dictionary[String, Dictionary] = {
	"car_red": {"long": 2.4, "wide": 1.1, "tall": 2.3, "fast": 9.0}, "car_mint": {"long": 2.4, "wide": 1.1, "tall": 2.3, "fast": 8.0},
	"car_blue": {"long": 2.4, "wide": 1.1, "tall": 2.3, "fast": 10.0}, "car_orange": {"long": 2.4, "wide": 1.1, "tall": 2.3, "fast": 9.0},
	"taxi": {"long": 2.4, "wide": 1.1, "tall": 2.3, "fast": 11.0}, "police": {"long": 2.4, "wide": 1.1, "tall": 2.4, "fast": 11.0},
	"bus": {"long": 4.7, "wide": 1.35, "tall": 5.45, "fast": 7.0}, "icecream": {"long": 2.95, "wide": 1.2, "tall": 3.0, "fast": 5.5},
	"firetruck": {"long": 4.2, "wide": 1.3, "tall": 3.1, "fast": 10.0}, "tram": {"long": 5.8, "wide": 1.4, "tall": 4.25, "fast": 9.0},
}
const ORDER: Array[String] = ["taxi", "car_red", "bus", "car_mint", "police", "car_blue", "icecream", "car_orange", "taxi", "firetruck", "car_mint", "car_red"]
const LANE := 25.0
const CORNER := 4.0


class Car:
	var kind: String
	var middle: Vector2
	var half: Vector2
	var corner: float
	var way := 0.0
	var full := 9.0
	var fast := 0.0
	## The one in front on the same round.
	var mate: Car
	var at := Vector3.ZERO
	var turn := 0.0
	## What it did in this step: who stands on it moves too.
	var moved := Vector3.ZERO
	var turned := 0.0
	var frozen := 0.0
	var horn := 0.0
	var squash := 0.0
	## It hops over a truck: seconds left.
	var hop := 0.0
	var flips := 1.0


var cars: Array[Car] = []
## These were thrown up just now.
var tossed: Array[Car] = []
## These beeped in this step.
var beeps: Array[Car] = []


func _init() -> void:
	var n := 0
	for j in HeroCity.SIDE:
		for i in HeroCity.SIDE:
			if HeroCity.letter(i, j) == "P" or (i + j * 2) % 3 != 0 and not (i in [3, 6] and j in [4, 5]):
				continue
			if i in [5, 6] and j >= 8:  # the street to the bridge
				continue
			for k in (2 if n % 3 == 0 else 1):
				_add(ORDER[n % ORDER.size()], HeroCity.middle(i, j), Vector2.ONE * LANE, CORNER, k * 84.0 + n * 23.0)
				if k == 1:
					var other := cars[-2]
					cars[-1].way = other.way + 90.0
					cars[-1].full = minf(cars[-1].full, other.full)
					other.full = cars[-1].full
					cars[-1].mate = other
					other.mate = cars[-1]
				n += 1
	for k in 2:
		_add("tram", Vector3.ZERO, Vector2.ONE * 112.0, 9.0, k * 440.0)
	step(0.0, Vector3.INF)


func _add(kind: String, at: Vector3, half: Vector2, corner: float, way: float) -> void:
	var car := Car.new()
	car.kind = kind
	car.middle = Vector2(at.x, at.z)
	car.half = half
	car.corner = corner
	car.way = way
	car.full = KINDS[kind].fast
	car.fast = car.full
	cars.append(car)


## A place on a rectangle with round corners, clockwise seen from above: [x, z, turn]. turn: 0 looks to +z.
static func along(middle: Vector2, half: Vector2, corner: float, way: float) -> Vector3:
	var a := 2.0 * (half.x - corner)
	var b := 2.0 * (half.y - corner)
	var c := corner * PI / 2.0
	way = fposmod(way, 2.0 * (a + b) + 4.0 * c)
	var dir := Vector2.RIGHT
	var from := middle + Vector2(-half.x + corner, -half.y)
	for side in 4:
		var long := a if side % 2 == 0 else b
		if way <= long:
			var p := from + dir * way
			return Vector3(p.x, p.y, atan2(dir.x, dir.y))
		way -= long
		from += dir * long
		var right := Vector2(-dir.y, dir.x)
		if way <= c:
			var t := way / corner
			var p := from + right * corner + (-right).rotated(t) * corner
			var d := dir.rotated(t)
			return Vector3(p.x, p.y, atan2(d.x, d.y))
		way -= c
		from += right * corner + dir * corner
		dir = right
	return Vector3(from.x, from.y, 0)


const HOP := 1.05


## All cars round a place hop up, turn over and come down on their wheels.
func toss(at: Vector3, r: float, but: Car = null) -> void:
	for car in cars:
		if car == but or car.hop > 0.0 or absf(car.at.x - at.x) > r + 6.0 or absf(car.at.z - at.z) > r + 6.0:
			continue
		var front := Vector2(sin(car.turn), cos(car.turn))
		var off := Vector2(at.x - car.at.x, at.z - car.at.z)
		var u := maxf(0.0, absf(off.dot(front)) - float(KINDS[car.kind].long))
		var v := maxf(0.0, absf(off.dot(Vector2(front.y, -front.x))) - float(KINDS[car.kind].wide))
		if u * u + v * v < r * r:
			car.hop = HOP
			car.flips = 0.0 if car.kind in ["bus", "tram"] else 1.0 if off.dot(front) > 0.0 else -1.0
			tossed.append(car)


func step(delta: float, hero: Vector3, rides: Car = null) -> void:
	beeps.clear()
	tossed.clear()
	for car in cars:
		car.horn = maxf(0.0, car.horn - delta)
		car.squash = maxf(0.0, car.squash - delta * 3.0)
		if car.hop > 0.0:
			car.hop = maxf(0.0, car.hop - delta)
			if car.hop == 0.0:
				car.squash = 1.0
		car.frozen = maxf(0.0, car.frozen - delta)
		var goal := car.full
		if car.mate:
			var ahead := car.mate.at - car.at
			if ahead.length_squared() < 150.0 and ahead.dot(Vector3(sin(car.turn), 0, cos(car.turn))) > 0.0:
				goal = minf(goal, car.mate.fast)
		if car != rides and hero.y < 3.0 and hero.y > -0.5:
			var off := Vector2(hero.x - car.at.x, hero.z - car.at.z)
			if off.length_squared() < 144.0:
				var ahead := off.dot(Vector2(sin(car.turn), cos(car.turn)))
				var side := absf(off.dot(Vector2(cos(car.turn), -sin(car.turn))))
				if ahead > 0.0 and ahead < float(KINDS[car.kind].long) + 6.0 and side < 2.3:
					goal = 0.0
					if car.horn <= 0.0:
						car.horn = 4.0
						beeps.append(car)
		if car.frozen > 0.0:
			goal = 0.0
		car.fast = move_toward(car.fast, goal, delta * (40.0 if goal < car.fast else 7.0))
		if goal == 0.0 and car.frozen > 0.0:
			car.fast = 0.0
		car.way += car.fast * delta
		var p := along(car.middle, car.half, car.corner, car.way)
		var at := Vector3(p.x, 0, p.y)
		car.moved = at - car.at if delta > 0.0 else Vector3.ZERO
		car.turned = wrapf(p.z - car.turn, -PI, PI) if delta > 0.0 else 0.0
		car.at = at
		car.turn = p.z


## The roof under somebody at this place, if it is not over top: the car or null.
func under(at: Vector3, top: float) -> Car:
	for car in cars:
		if car.hop > 0.0 or absf(car.at.x - at.x) > 7.0 or absf(car.at.z - at.z) > 7.0:
			continue
		var kind: Dictionary = KINDS[car.kind]
		if float(kind.tall) > top:
			continue
		var off := Vector2(at.x - car.at.x, at.z - car.at.z)
		if absf(off.dot(Vector2(sin(car.turn), cos(car.turn)))) < float(kind.long) + 0.2 and absf(off.dot(Vector2(cos(car.turn), -sin(car.turn)))) < float(kind.wide) + 0.3:
			return car
	return null


## Out of the side of a car.
func push(at: Vector3, r: float, step_: float) -> Vector3:
	for car in cars:
		if car.hop > 0.0 or absf(car.at.x - at.x) > 7.5 or absf(car.at.z - at.z) > 7.5:
			continue
		var kind: Dictionary = KINDS[car.kind]
		if at.y + step_ >= float(kind.tall):
			continue
		var front := Vector2(sin(car.turn), cos(car.turn))
		var right := Vector2(front.y, -front.x)
		var off := Vector2(at.x - car.at.x, at.z - car.at.z)
		var u := off.dot(front)
		var v := off.dot(right)
		var du := float(kind.long) + r - absf(u)
		var dv := float(kind.wide) + r - absf(v)
		if du <= 0.0 or dv <= 0.0:
			continue
		var way := front * du * signf(u) if du < dv else right * dv * signf(v)
		at += Vector3(way.x, 0, way.y)
	return at
