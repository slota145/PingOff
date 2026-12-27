class_name FootballPlayer
extends RefCounted
## One penguin on the pitch, numbers only.

var index := 0
## 0 = ours (attacks towards +x), 1 = theirs.
var team := 0
var species := ""
## 0 = plays at the back, 1 and 2 = forward on one side.
var role := 0
var at := Vector2.ZERO
var move := Vector2.ZERO
var yaw := 0.0
## What it wants: where to go (length 0..1) and what to do. The thumbs or FootballBrain set it.
var want := Vector2.ZERO
var kick := false
var give := false
var dive := false
var star := false
## The player's thumbs hold this one now. Nobody knocks it over.
var human := false
## Seconds left of ...
var sliding := 0.0
var tired := 0.0
var down := 0.0
var frozen := 0.0
var safe := 0.0
var quick := 0.0
var slow := 0.0
## How long an opponent has been picking at our ball.
var pressed := 0.0
var walked := 0.0
var goals := 0
var brain: FootballBrain


func forward() -> float:
	return 1.0 if team == 0 else -1.0


func able() -> bool:
	return down <= 0.0 and frozen <= 0.0


func ahead() -> Vector2:
	return Vector2(sin(yaw), cos(yaw))
