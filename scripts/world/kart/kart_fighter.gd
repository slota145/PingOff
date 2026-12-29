class_name KartFighter
extends KartRacer
## One kart of the balloon battle, only numbers. Here "turn" and "way" are directions in the arena (sin = x, cos = z) and "high" is the height over 0.

const BALLOONS := 3

var at := Vector2.ZERO
## 0 = the player's side. Everybody alone: everybody has an own one.
var team := 0
var balloons := BALLOONS
## Balloons of the others popped.
var points := 0
## Snowballs left in the hand.
var balls := 0
## Until the new balloons are there.
var fresh := 0.0
## The computer: where to, the way there, whom.
var goal := Vector2.INF
var road := PackedVector2Array()
var prey: KartFighter
var stuck := 0.0
var last_at := Vector2.ZERO


## Whoever touches somebody now pops a balloon.
func rams() -> bool:
	return chili > 0.0 or giant > 0.0 or rainbow > 0.0
