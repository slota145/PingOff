class_name Buzz
extends RefCounted
## The phone trembles a little in the hand. Options switch it off.

static var on := true


## strong: 0..1 (phones that cannot do it softly tremble as they can).
static func go(milliseconds: int, strong := 1.0) -> void:
	if on and OS.has_feature("mobile"):
		Input.vibrate_handheld(milliseconds, clampf(strong, 0.05, 1.0))
