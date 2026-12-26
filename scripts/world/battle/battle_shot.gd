class_name BattleShot
extends RefCounted
## Something flying over the arena. There is a fixed number of them, used again and again (battle_round.gd). What it can do: BattleStyles.

enum { STRAIGHT, LOB, BOOMERANG, ORBIT }

var alive := false
var number := 0
var way := STRAIGHT
var owner: BattleFighter
var team := 0
var look := "snow"
## Counts the shots: colours and turns differ.
var born := 0
var from_star := false
var at: Vector2
var velocity: Vector2
var radius := 0.2
var damage := 2.0
var push := 2.0
## Seconds flown and seconds it can fly.
var age := 0.0
var life := 1.0
## Height above the snow, for the eyes only (and lobs come down with it).
var height := 0.6
var from: Vector2
var to: Vector2
## Who has been hit already (bits of the penguins).
var marks := 0
var back := false
## Turned by the picture; the place on a circle.
var angle := 0.0

var small := 0.2
var big := 0.0
var bounce := 0
var splash := 0.0
var split := 0
var chain := 0
var wave := 0.0
var turn := 0.0
var gain := 0.0
var slow := 0.0
var freeze := 0.0
## Radians in a second it turns by while gliding in an arc, and how long.
var bend := 0.0
var bend_for := 0.0
var hop := 0.0
var mend := 0.0
var pierce := false
var heavy := false
var soft := false
var roll := false
var fall := false
## One breath hits everybody once, however many pieces it has.
var once := false
var wide := 2.0
var speed := 5.0
var spec: Dictionary


func take(what: Dictionary) -> void:
	spec = what
	look = what.look
	radius = what.size
	small = radius
	big = what.get("grow", 0.0)
	damage = what.damage
	push = what.get("push", 2.0)
	bounce = what.get("bounce", 0)
	splash = what.get("splash", 0.0)
	split = what.get("split", 0)
	chain = what.get("chain", 0)
	wave = what.get("wave", 0.0)
	turn = what.get("turn", 0.0)
	gain = what.get("gain", 0.0)
	slow = what.get("slow", 0.0)
	freeze = what.get("freeze", 0.0)
	bend = 0.0
	hop = what.get("hop", 0.0)
	mend = what.get("mend", 0.0)
	pierce = what.has("pierce")
	heavy = what.has("heavy")
	soft = what.has("soft")
	roll = what.has("roll")
	fall = what.has("fall")
	age = 0.0
	height = 0.62
	marks = 0
	back = false
	angle = 0.0
