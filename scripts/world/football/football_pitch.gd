class_name FootballPitch
extends RefCounted
## The pitch of the football game, numbers only: x along it (our goal at -LONG, theirs at +LONG), y up, z across (the camera stands at +z). Metres.
## tools/blender/stadium_*.py keep to the same numbers.

## Half the length and half the width inside the walls, radius of the corners.
const LONG := 10.0
const WIDE := 6.0
const CORNER := 2.6
## The goal: half the opening, how high, how deep behind the line.
const MOUTH := 1.9
const TALL := 2.1
const DEEP := 1.5
## The wall is this high; above it the ball comes back all the same.
const WALL := 0.7
const BALL := 0.33


## Keeps a round thing inside the walls. Returns [place, normal of the wall or ZERO]. goals = the ball may enter them.
static func keep(at: Vector2, radius: float, goals := false) -> Array[Vector2]:
	if goals and absf(at.y) < MOUTH and absf(at.x) > LONG - CORNER:
		if absf(at.x) <= LONG:
			return [at, Vector2.ZERO]
		# inside: the back net and the side nets
		var held := Vector2(signf(at.x) * minf(absf(at.x), LONG + DEEP - radius), clampf(at.y, radius - MOUTH, MOUTH - radius))
		return [held, (held - at).normalized()]
	var middle := Vector2(clampf(at.x, CORNER - LONG, LONG - CORNER), clampf(at.y, CORNER - WIDE, WIDE - CORNER))
	var out := at - middle
	var most := CORNER - radius
	if absf(at.x) > LONG - CORNER and absf(at.y) > WIDE - CORNER:
		if out.length() > most:
			return [middle + out.normalized() * most, -out.normalized()]
		return [at, Vector2.ZERO]
	if absf(out.x) > most:
		return [Vector2(middle.x + signf(out.x) * most, at.y), Vector2(-signf(out.x), 0)]
	if absf(out.y) > most:
		return [Vector2(at.x, middle.y + signf(out.y) * most), Vector2(0, -signf(out.y))]
	return [at, Vector2.ZERO]
