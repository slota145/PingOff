class_name SeaShip
extends RefCounted
## One ship by its numbers: how it sails, how it is loaded and how much snow lies on it. No picture (sea_ship_actor.gd).

## own ships: length, beam, top speed (metres per second), turning (per second), snow it can carry, guns on one side, crew.
const OWN: Dictionary[String, Dictionary] = {
	"boat": {"long": 9.0, "wide": 4.0, "top": 11.0, "turn": 0.62, "holds": 10, "guns": 1, "crew": 3},
	"sloop": {"long": 12.0, "wide": 5.0, "top": 12.0, "turn": 0.58, "holds": 14, "guns": 2, "crew": 4},
	"galleon": {"long": 16.0, "wide": 6.5, "top": 13.0, "turn": 0.54, "holds": 19, "guns": 3, "crew": 5},
	"royal": {"long": 19.0, "wide": 7.5, "top": 14.0, "turn": 0.52, "holds": 25, "guns": 4, "crew": 6},
	"viking": {"long": 14.0, "wide": 5.5, "top": 16.0, "turn": 0.60, "holds": 18, "guns": 2, "crew": 5, "rams": 2.5},
	"steamer": {"long": 15.0, "wide": 6.5, "top": 14.5, "turn": 0.80, "holds": 22, "guns": 3, "crew": 5, "steam": true},
	"icebreaker": {"long": 18.0, "wide": 7.5, "top": 13.5, "turn": 0.52, "holds": 34, "guns": 4, "crew": 6, "breaks": true, "steam": true},
	"airship": {"long": 17.0, "wide": 6.5, "top": 16.5, "turn": 0.62, "holds": 26, "guns": 4, "crew": 6, "flies": true},
}
## What is special: rams = its bow pushes so much harder, steam = waves of a storm do not slow it, breaks = goes right through icebergs, flies = over everything.
## The others: also seconds between two shots, metres they miss by, gold for a win.
const RIVALS: Dictionary[String, Dictionary] = {
	"gull": {"long": 13.0, "wide": 5.5, "top": 7.0, "turn": 0.40, "holds": 6, "guns": 1, "load": 3.6, "miss": 4.4, "gold": 30},
	"crab": {"long": 14.0, "wide": 8.0, "top": 6.5, "turn": 0.45, "holds": 9, "guns": 1, "load": 3.0, "miss": 4.0, "gold": 40},
	"walrus": {"long": 15.0, "wide": 6.5, "top": 6.0, "turn": 0.32, "holds": 14, "guns": 2, "load": 3.6, "miss": 3.8, "gold": 55},
	"bear": {"long": 14.0, "wide": 7.5, "top": 6.5, "turn": 0.36, "holds": 16, "guns": 2, "load": 3.3, "miss": 3.6, "gold": 65},
	"fox": {"long": 16.0, "wide": 6.0, "top": 9.0, "turn": 0.46, "holds": 18, "guns": 3, "load": 3.6, "miss": 3.4, "gold": 80},
	"octopus": {"long": 20.0, "wide": 8.0, "top": 7.0, "turn": 0.36, "holds": 32, "guns": 4, "load": 3.4, "miss": 3.4, "gold": 180},
	"cake": {"long": 14.0, "wide": 10.0, "top": 6.0, "turn": 0.38, "holds": 12, "guns": 2, "load": 3.4, "miss": 4.0, "gold": 60},
	"tub": {"long": 15.0, "wide": 7.5, "top": 6.5, "turn": 0.42, "holds": 13, "guns": 2, "load": 3.3, "miss": 3.8, "gold": 65},
	"pumpkin": {"long": 14.0, "wide": 8.0, "top": 7.0, "turn": 0.42, "holds": 17, "guns": 3, "load": 3.5, "miss": 3.6, "gold": 85},
	"turtle": {"long": 18.0, "wide": 11.0, "top": 6.0, "turn": 0.36, "holds": 22, "guns": 2, "load": 3.2, "miss": 3.6, "gold": 100},
	"ghost": {"long": 18.0, "wide": 6.5, "top": 8.5, "turn": 0.46, "holds": 19, "guns": 3, "load": 3.5, "miss": 3.5, "gold": 110, "hides": 13.0},
	"shark": {"long": 18.0, "wide": 6.5, "top": 9.0, "turn": 0.50, "holds": 20, "guns": 3, "load": 3.5, "miss": 3.5, "gold": 120, "hides": 15.0},
	"gull_boat": {"long": 5.0, "wide": 2.6, "top": 5.0, "turn": 0.6, "holds": 2, "guns": 0, "load": 9.0, "miss": 5.0, "gold": 8, "small": true},
	"walrus_raft": {"long": 5.0, "wide": 3.4, "top": 3.5, "turn": 0.5, "holds": 3, "guns": 0, "load": 9.0, "miss": 5.0, "gold": 10, "small": true},
	"crab_barrel": {"long": 3.0, "wide": 2.4, "top": 3.5, "turn": 0.7, "holds": 1, "guns": 0, "load": 9.0, "miss": 5.0, "gold": 6, "small": true},
}
## hides: every so many seconds of a battle it is gone for a moment (a ghost vanishes, a submarine dives) and comes back at another side.
## A shot flies so far.
const RANGE := 62.0

var kind := "boat"
var numbers: Dictionary = {}
var at := Vector2.ZERO
var yaw := 0.0
var speed := 0.0
## -1 left .. 1 right.
var steer := 0.0
## 0 = anchor, 1 = full sails.
var sail := 1.0
var top := 11.0
var holds := 10.0
var snow := 0.0
var load_time := 1.9
var loaded := 0.0
var guns := 1
## Seconds since it was hit last.
var calm := 99.0
var human := false
## What is in the guns (sea_ammo.gd).
var ammo := "ball"
## Seconds in a bubble over the water.
var bubble := 0.0
## A friend keeps to this side of the player, 1 = left.
var side := 1.0
## Pushed away after a bump, metres per second.
var shove := Vector2.ZERO
## Rests from being rammed.
var bruised := 0.0
## Sails with the player: sail, fight, beaten (covered in snow), proud (it has won), away (goes home, the snow falls off),
## friend (sails along and helps)
var state := "sail"
var home := Vector2.ZERO
var goal := Vector2.ZERO
var waits := 0.0
var round_ := 1.0
## In a storm (sea_storm.gd): how rough the water is (0..1), extra speed down a wave, height (NAN = it just lies on the water) and seconds in the air.
var rough := 0.0
var surf := 0.0
var high := NAN
var air := 0.0
## Extra speed (dolphins, a rainbow behind us), and how steep it goes up (< 0) or down when it is carried (NAN = as the waves want).
var fast := 0.0
var steep := NAN
var id := 0
## Metres over the water (the airship).
var lift := 0.0
## Seconds it is still hidden, and until it hides the next time.
var hidden := 0.0
var hides := 0.0
## From the shipyard: how much better the sails (metres per second), the guns (part of the time to load) and the hull (part of the snow) are.
var parts: Dictionary = {}
## Without the player: where it was a while ago and how long it still gets away from a shore.
var was := Vector2.ZERO
var tries := 0.0
var backs := 0.0


func _init(what: String, own := false) -> void:
	kind = what
	human = own
	numbers = OWN[what] if own else RIVALS[what]
	top = numbers.top
	holds = numbers.holds
	guns = numbers.guns
	loaded = 1.0 if own else 0.0
	load_time = 1.9 if own else float(numbers.load)
	hides = float(numbers.get("hides", 0.0)) * 0.6


## High enough to sail over islands and other ships.
func aloft() -> bool:
	return lift > 5.0


func small() -> bool:
	return numbers.has("small")


## Real speed.
func rush() -> float:
	return maxf(0.0, speed + surf + fast)


func ahead() -> Vector2:
	return Vector2(sin(yaw), cos(yaw))


## The left side (port).
func left() -> Vector2:
	return Vector2(cos(yaw), -sin(yaw))


## 0..1
func covered() -> float:
	return clampf(snow / holds, 0.0, 1.0)


func full() -> bool:
	return snow >= holds - 0.01


## Is this point on or right beside the ship?
func touches(point: Vector2, more := 1.0) -> bool:
	var off := point - at
	return Vector2(off.dot(ahead()) / (float(numbers.long) * 0.5 + more), off.dot(left()) / (float(numbers.wide) * 0.5 + more)).length() < 1.0


func move(delta: float) -> void:
	var goal_speed := top * sail
	speed = move_toward(speed, goal_speed, (3.4 if goal_speed > speed else 5.0) * delta)
	yaw = wrapf(yaw - steer * float(numbers.turn) * (0.45 + 0.55 * clampf(speed / top, 0.0, 1.0)) * delta, -PI, PI)
	at += (ahead() * rush() + shove) * delta
	shove = shove.move_toward(Vector2.ZERO, delta * (4.0 + shove.length() * 1.5))
	bruised -= delta
	loaded = minf(1.0, loaded + delta / (load_time * float(SeaAmmo.KINDS[ammo].load)))
	calm += delta


## Turns towards a point; returns how far it looks past it.
func head_for(point: Vector2) -> float:
	var to := point - at
	var off := wrapf(atan2(to.x, to.y) - yaw, -PI, PI)
	steer = clampf(-off * 2.2, -1.0, 1.0)
	return absf(off)
