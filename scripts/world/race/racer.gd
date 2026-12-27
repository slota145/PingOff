class_name Racer
extends RefCounted
## One penguin of the race (rules only, no pictures).

var index := 0
var species := "kaniek"
var human := false

var s := 0.0
var u := 0.0
var h := 0.0
var speed := 0.0
## Where it wants to be, metres from the middle.
var goal := 0.0
var swerve := 0.0
var climb := 0.0
var flying := false
## 1 or 2: rolls on in the air (for the picture).
var jumps := 0
var place := 1
var coins := 0
## Seconds of the race when it crossed the line; 0 = still on the way.
var time := 0.0
## The present: rolling = seconds until it shows what is inside; power = what is waiting for the button.
var rolling := 0.0
var power := ""
var held := 0.0
# seconds left
var boost := 0.0
var rocket := 0.0
var bubble := 0.0
var magnet := 0.0
var wings := 0.0
## Spinning round after a hit.
var slip := 0.0
var slow := 0.0
var safe := 0.0
## A shove from the side: metres per second.
var shove := 0.0
## Which side of an island it has taken: -1, 1, 0 = none.
var side := 0
## Computer: how good (0..1), the lane it likes, when it thinks again and when it uses its power.
var skill := 0.5
var lane := 0.0
var think := 0.0
var patience := 0.0
## The last power it got, so that not the same one comes twice.
var before := ""


func done() -> bool:
	return time > 0.0


## Nothing on the ice can stop it.
func strong() -> bool:
	return rocket > 0.0 or wings > 0.0


func high() -> bool:
	return wings > 0.0
