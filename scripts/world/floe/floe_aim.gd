class_name FloeAim
extends RefCounted
## Where the snowball of the player goes: to what the cross in the middle of the screen shows. Three ways (Game.floe_aim()):
## help = one aims oneself, but near an opponent the view slows down, follows a little and the ball finds the last bit of the way;
## auto = roughly in the direction is enough; hand = no help at all.

const WAYS: Array[String] = ["help", "auto", "hand"]
## How wide the balls of the player hit.
const WIDE: Dictionary[String, float] = {"help": 0.66, "auto": 0.80, "hand": 0.55}
## The view turns so much slower while the cross is on somebody.
const SLOW := 0.55
## How fast the view follows by itself, radians a second.
const PULL := 0.55


## The opponent under the cross (help: or very near it), in reach and not behind a wall. eye, way: the view of the camera.
static func under(game: FloeRound, who: FloeFighter, eye: Vector3, way: Vector3, how: String) -> FloeFighter:
	var reach := float(FloeGuns.KINDS[who.launcher()].range) * 1.1
	var best: FloeFighter = null
	var score := INF
	for other in game.targets():
		if other.state != "play" or not game.enemies(who, other) or other.at.distance_to(who.at) - other.broad > reach:
			continue
		var t := (other.seen_from(who.at) - eye).dot(way)
		if t < 0.5 or (other.seen_from(who.at) - who.middle()).dot(way) < 0.0:
			continue
		var p := eye + way * t
		var across := maxf(0.0, Vector2(p.x - other.at.x, p.z - other.at.z).length() - other.broad)
		var above := maxf(0.0, maxf(other.at.y - p.y, p.y - other.at.y - other.tall + 0.15))
		var room := 0.5
		if how == "help":  # up and down matters less: the snow is bumpy and thumbs are thick
			above *= 0.45
			room = 0.75 + 0.05 * t
		elif above > 0.15:
			continue
		var off := Vector2(across, above).length()
		if other == who.target:
			room *= 1.15
		off += room * 0.5 * minf(1.0, other.broad)  # small ones in front of a big one first
		if off < room and off / room < score and game.land.sees(who.middle() + Vector3(0, 0.3, 0), other.seen_from(who.at) + Vector3(0, 0.2, 0)):
			score = off / room
			best = other
	return best


## Does the cross lie on the head of this one?
static func on_head(eye: Vector3, way: Vector3, other: FloeFighter) -> bool:
	if other.belly or other.head > 9.0:
		return false
	var high := eye.y + way.y * (other.middle() - eye).dot(way) - other.at.y
	return high > other.head - 0.08 and high < other.head + 0.75


## The place the cross lies on: an opponent, snow, a wall or the end of the reach.
static func place(game: FloeRound, who: FloeFighter, eye: Vector3, way: Vector3) -> Vector3:
	var reach := float(FloeGuns.KINDS[who.launcher()].range)
	var from := maxf(0.5, (who.middle() - eye).dot(way) + 0.8)
	var t := from
	while t < from + reach:
		var p := eye + way * t
		for other in game.targets():
			if other.state == "play" and game.enemies(who, other) and Vector2(p.x - other.at.x, p.z - other.at.z).length() < 0.5 + other.broad and p.y > other.at.y and p.y < other.at.y + other.tall:
				return p
		if p.y < FloeLand.SEA or game.land.blocked(p):
			return p
		t += 0.35
	return eye + way * t


## The direction from the launcher that ends there, with the drop of the ball.
static func towards(game: FloeRound, who: FloeFighter, to: Vector3) -> Vector3:
	var gun: Dictionary = FloeGuns.KINDS[who.launcher()]
	var from := game.muzzle(who)
	if float(gun.speed) > 0.0:
		var t := from.distance_to(to) / float(gun.speed)
		to.y += 0.5 * float(gun.drop) * t * t
	return (to - from).normalized() if from.distance_to(to) > 0.3 else Vector3(sin(who.yaw), 0, cos(who.yaw))
