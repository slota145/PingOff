class_name FloeFighter
extends RefCounted
## One penguin on the island: where it is, what it carries, how it feels. No pictures. FloeRound moves it.

const RADIUS := 0.45
const LIFE := 100.0

var index := 0
var team := 0
var species := "kaniek"
var human := false
## fly (in the whale), fall, play, down (an ice cube waiting for the friend), out (flown away on a balloon).
var state := "fly"
var at := Vector3.ZERO
var move := Vector3.ZERO
## Where it looks: 0 = towards +z, like the models.
var yaw := 0.0
var floor := false
var swims := false
## On the belly down a slope.
var belly := false
## The glider is open.
var glides := false
## Jumped out of the water: walls do not stop it.
var leap := false
var bounced := 0
var jumps := 0
var walked := 0.0
## Seconds of a slide on the belly that are left, seconds until the next one, and how long the wish for one still counts.
var slide := 0.0
var rest := 0.0
var slip := 0.0
## Knocked over by a slide: seconds in which it can do nothing. How many it has knocked over in this slide (or as a cube).
var tumble := 0.0
var strikes := 0
## A kicked ice cube slides: seconds that are left, and the number of the one who kicked it.
var glide := 0.0
var kicker := -1
## From this height over the feet a snowball hits the head (INF: nobody can).
var head := INF
## Running gets faster by itself: 0..1.
var pace := 0.0

## The sledge it sits on (its number in FloeRound.sledges) and the seat: 0 drives. -1 = on foot.
var sledge := -1
var seat := 0

var life := LIFE
var shield := 0.0
## Launchers: {kind, rarity, load (snowballs left)}.
var bag: Array[Dictionary] = []
var hand := -1
## With both hands full it is asked before anything is changed (the player: FloeRound.offer()); the computer takes what is better.
var asks := false
var wait := 0.0
var reload := 0.0
## Unlimited snowballs from a basket.
var turbo := 0.0
## Slowed down by cold wind.
var cold := 0.0
var since_hit := 99.0
## Seconds during which nothing hurts, after coming back (FloeMatch).
var safe := 0.0
var melt := 0.0
var helped := 0.0
var hits := 0
var knocked := 0
var place := 0
## Seconds since the landing.
var landed := 0.0

# what the thumbs or the computer want
var want := Vector2.ZERO
var fire := false
var jump := false
## Where to throw, a unit vector, and at whom.
var aim := Vector3(0, 0, 1)
var target: FloeFighter
var brain: FloeBot
## Big ones (the snowman king): how much wider than a penguin, how high, and where one aims at, from the feet.
## Life when nothing has happened yet.
var most := LIFE
var broad := 0.0
var tall := 1.45
var core := Vector3(0, 0.62, 0)


func active() -> bool:
	return state == "play" or state == "fall"


func ground_at() -> Vector2:
	return Vector2(at.x, at.z)


func middle() -> Vector3:
	return at + core


## Where somebody over there aims at: a big one is hit in the middle when what glows is on the other side.
func seen_from(eye: Vector3) -> Vector3:
	if broad <= 0.0:
		return middle()
	var way := Vector3(eye.x - at.x, 0.0, eye.z - at.z).normalized()
	if Vector3(core.x, 0.0, core.z).normalized().dot(way) > 0.35:
		return middle()
	return at + Vector3(0, core.y, 0) + way * broad * 0.6


func launcher() -> String:
	return bag[hand].kind if hand >= 0 and hand < bag.size() else "hand"


func rarity() -> int:
	return bag[hand].rarity if hand >= 0 and hand < bag.size() else 0
