class_name KartRacer
extends RefCounted
## One kart with its penguin, only numbers.

var index := 0
var species := "kaniek"
var car := "red"
## What the kart wears (KartLook).
var look := {}
var human := false
## Metres since the first crossing of the start line (all laps together) and to the right of the middle of the road.
var s := 0.0
var u := 0.0
## The road it is on: 0 = the main one, or a side road (KartTrack.sides; s goes on as on the main road beside it).
var cut := 0
var speed := 0.0
## Where the nose points, away from the way of the road, plus = to the right.
var turn := 0.0
## Where it really goes: the tyres bring it to the nose, on a drift only slowly.
var way := 0.0
## Above the road, how fast up, in the air.
var high := 0.0
var climb := 0.0
var flying := false
## What the thumbs (or the computer) want: -1..1 and the pedal.
var steer := 0.0
var gas := false
## The drift button is held.
var slip := false
## The wheel follows the thumb.
var wheel := 0.0
## Drifting: side (0 = no), how long.
var drift := 0
var sparks := 0.0
## A trick in the air: wanted (seconds left of the wish), which one is being done (0 = none), how many so far.
var wish := 0.0
var trick := 0
var tricks := 0
## In the wind behind somebody: 0..1, then it shoots out. Below 0: not again at once.
var draft := 0.0
## Seconds left.
var boost := 0.0
var chili := 0.0
var bubble := 0.0
var magnet := 0.0
var rainbow := 0.0
var giant := 0.0
var snowed := 0.0
var spun := 0.0
var safe := 0.0
## Has just run into something big: that one does not hold it a second time.
var bumped := 0.0
var loose := 0.0
## Moves aside because somebody honked.
var polite := 0.0
## The present: rolling, then a power or "".
var rolling := 0.0
var power := ""
var held := 0.0
var patience := 0.0
var coins := 0
## Golden screws found in this race (career).
var screws := 0
## Steps of the parts (KartCareer.PARTS), only the player has them.
var engine := 0
var start := 0
var tyres := 0
var turbo := 0
## m/s more or less for the computer, "snow"... = this is the champion of that land.
var extra := 0.0
var champion := ""
var place := 1
var time := 0.0
var rubbing := false
# the computer
var lane := 0.0
var skill := 0.5
var think := 0.0
## Wants to take the next side road.
var sly := false
## The side road and the lap for which it has decided.
var planned := Vector2i(-9, 0)


func done() -> bool:
	return time > 0.0


## A push for so many seconds, a better turbo lasts longer.
func push(seconds: float) -> void:
	boost = maxf(boost, seconds * (1.0 + 0.10 * turbo))


## Nothing can stop it.
func strong() -> bool:
	return rainbow > 0.0 or giant > 0.0 or bubble > 0.0


## 0 none, 1 blue, 2 golden, 3 pink sparks.
func glow() -> int:
	return 0 if drift == 0 else 3 if sparks > KartRound.PINK else 2 if sparks > KartRound.GOLD else 1 if sparks > KartRound.BLUE else 0
