class_name PenguinMove
extends RefCounted
## One trick as key poses in time: every channel of the pose (see Channel) has its own list of segments, so a wing may
## start later and settle longer than the body. Built once by PenguinTricks, then only read: all penguins share it.

## The penguin is moved by these numbers; all of them are zero in the rest pose. Angles in radians, ways in metres.
enum Channel {
	X, Y, Z, PITCH, YAW, ROLL,  ## the whole penguin around the point between its feet
	SQUASH,  ## height of everything above the feet: -0.2 squashed, 0.1 stretched; keeps the volume
	BEND, TWIST, TILT, SHIFT_X, SHIFT_Z,  ## everything above the feet, the feet stay
	NOD, TURN, COCK, REACH,  ## head: down, to its left, ear to shoulder, neck out
	LIFT_L, LIFT_R,  ## wings: 0 = hanging, 0.8 = straight to the side, 1.9 = up
	FWD_L, FWD_R,  ## wings: 1.2 = forward, 2.3 = crossed on the belly, below 0 = to the back
	FOOT_LX, FOOT_LY, FOOT_LZ, FOOT_LP,  ## feet: outwards, up, forward, toes down
	FOOT_RX, FOOT_RY, FOOT_RZ, FOOT_RP,
	JAW, JOY, SHUT,  ## beak open, laughing eyes, closed eyes (above a half)
	SPIN,  ## parts called Spin... (a propeller): the angle; use whole turns, they are not turned back
	FLAME,  ## parts called Flame...: 1 = twice as high
	GRIP,  ## things in a wing (Hold...): 0 = stay upright, 1 = turn with the wing
	PROP,  ## parts called ...Prop12...: seen only while this number is one of theirs (0 = as always)
	WHIRL,  ## everything, wherever it lies, around the upright line through the place where it stands (a top)
	COUNT
}
enum { SMOOTH, OUT, IN, BACK, BOUNCE, ELASTIC, LINEAR }

## Names used by the tricks; some move both sides.
const NAMES: Dictionary[String, Array] = {
	"x": [Channel.X], "y": [Channel.Y], "z": [Channel.Z],
	"pitch": [Channel.PITCH], "yaw": [Channel.YAW], "roll": [Channel.ROLL], "squash": [Channel.SQUASH],
	"bend": [Channel.BEND], "twist": [Channel.TWIST], "tilt": [Channel.TILT], "sx": [Channel.SHIFT_X], "sz": [Channel.SHIFT_Z],
	"nod": [Channel.NOD], "turn": [Channel.TURN], "cock": [Channel.COCK], "reach": [Channel.REACH],
	"lift": [Channel.LIFT_L, Channel.LIFT_R], "lift_l": [Channel.LIFT_L], "lift_r": [Channel.LIFT_R],
	"fwd": [Channel.FWD_L, Channel.FWD_R], "fwd_l": [Channel.FWD_L], "fwd_r": [Channel.FWD_R],
	"feet_x": [Channel.FOOT_LX, Channel.FOOT_RX], "feet_y": [Channel.FOOT_LY, Channel.FOOT_RY],
	"feet_z": [Channel.FOOT_LZ, Channel.FOOT_RZ], "feet_p": [Channel.FOOT_LP, Channel.FOOT_RP],
	"lx": [Channel.FOOT_LX], "ly": [Channel.FOOT_LY], "lz": [Channel.FOOT_LZ], "lp": [Channel.FOOT_LP],
	"rx": [Channel.FOOT_RX], "ry": [Channel.FOOT_RY], "rz": [Channel.FOOT_RZ], "rp": [Channel.FOOT_RP],
	"jaw": [Channel.JAW], "joy": [Channel.JOY], "shut": [Channel.SHUT],
	"spin": [Channel.SPIN], "flame": [Channel.FLAME], "grip": [Channel.GRIP], "prop": [Channel.PROP], "whirl": [Channel.WHIRL],
}

## Length of the whole trick in seconds.
var length := 0.0
## A little squeak at this moment (a sneeze); below zero = silent.
var squeak := -1.0
## Things that happen at a moment: {"when": seconds, "puff": {...}} or {"when": seconds, "sound": name, "volume": dB, "pitch": height}.
var events: Array[Dictionary] = []
## What it brings along for this trick only (dance_gear.gd): guitar, balls; empty = nothing.
var gear := ""
## The things it always holds in its wings are out of the way.
var free_wings := false

var _now := 0.0
var _begin := 0.0
## For each used channel: start, duration, from, to, curve; one after another.
var _tracks: Array[PackedFloat32Array] = []
var _used := PackedInt32Array()


## The next key pose, reached after some seconds. Channels not named stay as they are.
func to(time: float, pose: Dictionary, curve := SMOOTH) -> PenguinMove:
	_begin = _now
	_add(_now, time, pose, curve)
	_now += time
	length = maxf(length, _now)
	return self


## Something that happens next to the last key pose: starts some seconds after it began.
func also(delay: float, time: float, pose: Dictionary, curve := SMOOTH) -> PenguinMove:
	_add(_begin + delay, time, pose, curve)
	length = maxf(length, _begin + delay + time)
	return self


## Drops, sparks, coins thrown some seconds after the last key pose began. what (all optional): "from" = a part of the penguin
## ("Head", "Jaw", "WingR", "Body"; default: the ground between the feet), "at" = a place in the space of that part (in metres),
## "color", "amount", "size", "speed", "spread" (degrees), "time", "way" (direction in the space of the penguin), "fall" (gravity, < 0 = down).
func puff(delay: float, what: Dictionary) -> PenguinMove:
	events.append({"when": _begin + delay, "puff": what})
	return self


## A sound from assets/sounds, some seconds after the last key pose began.
func sound(delay: float, what: String, volume := -8.0, pitch := 1.0) -> PenguinMove:
	events.append({"when": _begin + delay, "sound": what, "volume": volume, "pitch": pitch})
	return self


func wait(time: float) -> PenguinMove:
	_now += time
	length = maxf(length, _now)
	return self


## Everything goes back to the rest pose; full turns are not turned back.
func rest(time: float, curve := SMOOTH) -> PenguinMove:
	_now = maxf(_now, length)
	for i in _used.size():
		var last := _end(_tracks[i])
		var goal := snappedf(last, TAU) if _used[i] in [Channel.PITCH, Channel.YAW, Channel.ROLL, Channel.SPIN, Channel.WHIRL] else 0.0
		if not is_equal_approx(last, goal):
			_tracks[i].append_array([_now, time, last, goal, curve])
	_now += time
	length = _now
	return self


func _add(start: float, time: float, pose: Dictionary, curve: int) -> void:
	for what: String in pose:
		for channel: int in NAMES[what]:
			var i := _used.find(channel)
			if i < 0:
				i = _used.size()
				_used.append(channel)
				_tracks.append(PackedFloat32Array())
			_tracks[i].append_array([start, maxf(time, 0.001), _value(_tracks[i], start), float(pose[what]), curve])


## Writes the pose at this time into the numbers of the penguin.
func pose_at(time: float, out: PackedFloat32Array) -> void:
	out.fill(0.0)
	for i in _used.size():
		out[_used[i]] = _value(_tracks[i], time)


static func _end(track: PackedFloat32Array) -> float:
	return track[track.size() - 2]


static func _value(track: PackedFloat32Array, time: float) -> float:
	var i := track.size() - 5
	while i >= 0 and track[i] > time:
		i -= 5
	if i < 0:
		return 0.0
	var t := (time - track[i]) / track[i + 1]
	if t >= 1.0:
		return track[i + 3]
	return lerpf(track[i + 2], track[i + 3], eased(t, int(track[i + 4])))


static func eased(t: float, curve: int) -> float:
	match curve:
		OUT:
			return 1.0 - (1.0 - t) * (1.0 - t)
		IN:
			return t * t
		BACK:  # a little too far, then back
			var s := t - 1.0
			return 1.0 + 2.4 * s * s * s + 1.4 * s * s
		BOUNCE:
			if t < 0.55:
				return t * t / 0.3025
			var u := (t - 0.775) / 0.225
			return 1.0 - 0.14 * (1.0 - u * u)
		ELASTIC:  # jelly
			return 1.0 - pow(2.0, -8.0 * t) * cos(t * TAU * 2.25) * (1.0 - t)
		LINEAR:
			return t
	return 0.5 - 0.5 * cos(t * PI)
