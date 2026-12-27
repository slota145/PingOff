class_name KartRacer
extends RefCounted
## One kart with its penguin, only numbers.

var index := 0
var species := "kaniek"
var car := "red"
var human := false
## Metres since the first crossing of the start line (all laps together) and to the right of the middle of the road.
var s := 0.0
var u := 0.0
var speed := 0.0
## Turned away from the way of the road, plus = to the right.
var turn := 0.0
## Above the road, how fast up, in the air.
var high := 0.0
var climb := 0.0
var flying := false
## What the thumbs (or the computer) want: -1..1 and the pedal.
var steer := 0.0
var gas := false
## The wheel follows the thumb.
var wheel := 0.0
## Drifting: side (0 = no), how long.
var drift := 0
var sparks := 0.0
var _held := 0.0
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
## Moves aside because somebody honked.
var polite := 0.0
## The present: rolling, then a power or "".
var rolling := 0.0
var power := ""
var held := 0.0
var patience := 0.0
var coins := 0
var place := 1
var time := 0.0
var rubbing := false
# the computer
var lane := 0.0
var skill := 0.5
var think := 0.0


func done() -> bool:
	return time > 0.0


## Nothing can stop it.
func strong() -> bool:
	return rainbow > 0.0 or giant > 0.0 or bubble > 0.0


## 0 none, 1 blue, 2 golden sparks.
func glow() -> int:
	return 0 if drift == 0 else 2 if sparks > KartRound.GOLD else 1 if sparks > KartRound.BLUE else 0
