class_name KartMover
extends RefCounted
## One big thing that moves on the road (docs/references/kart_movers.jpg): a rolling snowball, a snow plough, a toy train... Only numbers: where it is follows from the
## time of the race alone. Bumping into it slows a kart for a moment; a kart with a strong power sends it flying; the saucer helps: its light throws the kart forward.

## roll: along the road from "from" to "to" (metres), swaying to the sides; walk: from side to side at "at"; pass: comes from outside, crosses the road, is gone for a while.
const KINDS: Dictionary[String, Dictionary] = {
	"snowball": {"way": "roll", "speed": 10.0, "long": 1.7, "wide": 1.7},
	"plow": {"way": "roll", "speed": 8.0, "long": 2.6, "wide": 1.8},
	"train": {"way": "pass", "speed": 11.0, "long": 1.4, "wide": 3.4},
	"robot": {"way": "walk", "speed": 2.6, "long": 1.0, "wide": 1.2},
	"tricera": {"way": "walk", "speed": 3.2, "long": 1.4, "wide": 1.9},
	"egg": {"way": "roll", "speed": 9.0, "long": 1.4, "wide": 1.4},
	"saucer": {"way": "walk", "speed": 3.6, "long": 1.9, "wide": 1.9},
	"asteroid": {"way": "walk", "speed": 2.4, "long": 1.6, "wide": 1.6},
	"donut": {"way": "walk", "speed": 3.6, "long": 0.9, "wide": 1.7},
	"ginger": {"way": "walk", "speed": 3.0, "long": 0.8, "wide": 1.3},
	"jelly": {"way": "roll", "speed": 7.5, "long": 1.5, "wide": 1.5},
	"crab": {"way": "walk", "speed": 3.8, "long": 1.0, "wide": 1.8},
	"puffer": {"way": "walk", "speed": 2.6, "long": 1.3, "wide": 1.5},
	"octo": {"way": "walk", "speed": 2.4, "long": 1.3, "wide": 1.7},
	"spook": {"way": "walk", "speed": 2.8, "long": 1.1, "wide": 1.5},
	"jack": {"way": "walk", "speed": 4.0, "long": 1.2, "wide": 1.5},
	"knight": {"way": "walk", "speed": 2.4, "long": 0.9, "wide": 1.3},
}
## A train begins and ends so far beside the middle of the road.
const OUTSIDE := 14.0
## Seconds until a train comes again.
const WAIT := 5.0
const FLOWN := 4.0

var kind := ""
var index := 0
## Metres of the lap.
var from := 0.0
var to := 0.0
var speed := 0.0
## Where it is now: s (inside the lap), u, how it looks (0 = along the road, plus = to the right), how big (0..1: it comes and goes softly).
var s := 0.0
var u := 0.0
var turn := 0.0
var size := 0.0
## How far it has gone altogether, for legs and wheels.
var gone := 0.0
## Time when it is back after somebody strong has sent it away.
var away := -1.0


## one = [kind, from, to] (samples) for the rolling ones, [kind, at] for the others.
func _init(one: Array, number: int, metre: float) -> void:
	kind = one[0]
	index = number
	from = float(one[1]) * metre
	to = float(one[2] if one.size() > 2 else one[1]) * metre
	speed = KINDS[kind].speed
	go(0.0)


func helps() -> bool:
	return kind == "saucer"


## Can somebody run into it now?
func there(time: float) -> bool:
	return time >= away and size > 0.6


func go(time: float) -> void:
	var own := index * 2.3
	match str(KINDS[kind].way):
		"roll":
			var far := to - from
			gone = time * speed + own * 11.0
			var p := fposmod(gone, far)
			s = from + p
			u = sin(p * 0.055 + own) * 3.4
			turn = atan(cos(p * 0.055 + own) * 3.4 * 0.055)
			size = clampf(minf(p, far - p) / 6.0, 0.0, 1.0)
		"walk":
			var wide := 5.2
			var t := fposmod(time * speed + own * 3.0, wide * 4.0)
			gone = time * speed
			s = from
			u = t - wide if t < wide * 2.0 else wide * 3.0 - t
			turn = PI / 2.0 if t < wide * 2.0 else -PI / 2.0
			size = 1.0
		"pass":
			var round_ := OUTSIDE * 2.0 / speed + WAIT
			var t := fposmod(time + own, round_)
			gone = t * speed
			s = from
			u = minf(-OUTSIDE + t * speed, OUTSIDE)
			turn = PI / 2.0
			size = clampf(minf(u + OUTSIDE, OUTSIDE - u) / 2.0, 0.0, 1.0)


## Will the train be on the road soon? For the bell and the lamps.
func warns() -> bool:
	return kind == "train" and u < 8.0 and size > 0.0
