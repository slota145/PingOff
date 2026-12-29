class_name BattleFighter
extends RefCounted
## One penguin of the snowball battle as the rules see it (battle_round.gd moves it, battle_actor.gd shows it).

const RADIUS := 0.42
## Seconds as a snowman, and seconds nobody can hit it after coming back.
const SNOWMAN := 3.0
const SAFE := 1.8
## A snowman until the end of the round.
const FOREVER := 9999.0
## So many usual star shows, then a golden one.
const GOLD := 2

var index: int
var team: int
var species: String
var style: String
## What only this penguin can do, or null.
var kit: BattleKit
## The numbers of the style (BattleStyles.ALL).
var numbers: Dictionary
var speed: float
var reach: float
## How fast its snow flies, for aiming at somebody running.
var fly := 12.0
var need: float
## The star is good only near the penguin.
var star_reach := 7.5

var at: Vector2
var velocity := Vector2.ZERO
## Where it wants to go (length 0..1) and where it looks.
var want := Vector2.ZERO
var facing := Vector2.RIGHT
## Snow it can still take, out of most: three hearts, whatever the number.
var most := 6.0
var health := 6.0
var ammo := 3.0
## 0..1, one = the star button shines.
var star := 0.0
var fish := 0
## In the hunt: snowmen made.
var points := 0
## The last penguin (battle_royal.gd): stars from crates; may it get up once more; out of the round, and since when.
var power := 0
var spare := true
var out := false
var out_at := 0.0
## Hits on the other team's safe (battle_heist.gd).
var cracks := 0
## Seconds since a pad has thrown it (below zero: still up).
var landed := 9.0

## Seconds left of everything that passes.
var snowman := 0.0
var safe := 0.0
var slow := 0.0
var fast := 0.0
var hidden := 0.0
var frozen := 0.0
## Frozen, but only because it sleeps: closed eyes instead of a block of ice.
var asleep := 0.0
## On shining dust of the others: its feet slide.
var slip := 0.0
## The bow: is it being drawn, how far (0..1), and how far it was for the arrow that has just left.
var drawing := false
var draw := 0.0
var drawn := 0.0
## Over the rainbow: seconds left, of how many, from where to where.
var leap := 0.0
var leap_long := 1.0
var leap_from := Vector2.ZERO
var leap_to := Vector2.ZERO
## Ate a chili: runs in circles; not again before cool is over.
var hot := 0.0
var cool := 0.0
## The shield is in front (towards sweep_way).
var guard := 0.0
## Staggers about: it does not go quite where it wants to.
var dizzy := 0.0
## The green button (battle_gadget.gd), and what gadgets do to somebody. human: nothing takes the feet of the player away, it only slows them.
var gadget: BattleGadget
var human := false
## Snowballs bounce off all around; stops the next hit; stands like a rock; is a giant; tied up (can still throw).
var mirror := 0.0
var ward := 0.0
var steady := 0.0
var big := 0.0
var rooted := 0.0
## Runs away from somewhere, runs to look at something.
var scared := 0.0
var scare_from := Vector2.ZERO
var lured := 0.0
var lure_to := Vector2.ZERO
## The others do not see it, though it does not flicker (behind a bush, in a box); the penguin itself is not drawn; it is under the snow.
var cover := 0.0
var veil := 0.0
var under := 0.0
## Snowballs come faster. The next throw is three throws, or a giant one; the next hits give hearts back.
var load_fast := 0.0
var triple := false
var giant := false
var drink := 0
var show_triple := false
var show_giant := false
## Star shows since the last golden one; is this one golden?
var golden := 0
var gold := false
## Seen in the bush because it has just thrown or been hit.
var seen := 0.0
var pause := 0.0
## Since the last hit.
var rest := 99.0
## Lying on the belly (or waltzing with the mop): the block it does.
var dash := 0.0
var dash_way := Vector2.ZERO
var dash_block: Dictionary
var dash_star := false
## Sweeping snowballs back: seconds left and how wide.
var sweep := 0.0
var sweep_way := Vector2.RIGHT
var sweep_radius := 0.0
var sweep_angle := 0.0
## The blocks being done: seconds since they began, how many times each has been done, where they are aimed.
var show := -1.0
var show_blocks: Array
var show_done := PackedInt32Array()
var show_long := 0.0
var show_star := false
var show_way := Vector2.RIGHT
var show_far := 0.0
## Pushed by something big.
var push := Vector2.ZERO
## Whom the current breath or dash has hit already (bits).
var marks := 0
var bush := -1
## Can the other team see it?
var visible := true
## For the ending and the tests.
var hits := 0.0
var taken := 0
var falls := 0
var stars := 0
## Bought (Catalog.BATTLE_UPGRADES): seconds for a snowball, hearts shown, how much bigger the star is.
var level := 1
var load_time := 1.5
var hearts := 3
var star_more := 1.0
var star_base := 1.0


func _init(index_: int, team_: int, species_: String, level_ := 1) -> void:
	level = level_
	index = index_
	team = team_
	species = species_
	style = species if BattleStyles.own(species, "THROW") else Catalog.THROWS[species]
	numbers = BattleStyles.throw_of(species)
	if BattleStyles.kit(species):
		kit = BattleStyles.kit(species).new()
		kit.me = self
	most = numbers.snow
	load_time = float(numbers.load) * (0.8 if level >= 2 else 1.0)
	if level >= 3:
		most *= 4.0 / 3.0
		hearts = 4
	star_base = 1.25 if level >= 4 else 1.0
	star_more = star_base
	gadget = BattleGadget.of(species)
	gadget.me = self
	health = most
	speed = numbers.speed
	reach = numbers.range
	need = BattleStyles.star_of(species).need
	show_done.resize(4)
	for block: Dictionary in numbers.throw:
		fly = float(block.shot.fly) if block.has("shot") else float(block.get("fly", 40.0))
		if block.has("shot"):
			fly += float(block.shot.get("gain", 0.0)) * 0.4
		break
	for block: Dictionary in BattleStyles.star_of(species).blocks:
		if block.has("radius") and block.do == "boom":
			star_reach = float(block.radius) - 0.4
		elif block.do in ["orbit"]:
			star_reach = float(block.wide) + 1.5
		elif block.do == "shots" and (block.shot as Dictionary).has("far"):
			star_reach = minf(8.0, float(block.shot.far))
		elif block.has("ring"):
			star_reach = 4.5
	star_reach = BattleStyles.star_of(species).get("reach", star_reach)


## How far it can throw now: a drawn bow reaches farther.
func far() -> float:
	return reach * lerpf(1.0, numbers.draw.far, draw) if numbers.has("draw") else reach


func playing() -> bool:
	return snowman <= 0.0


## High above the walls (a cloud of bats): nothing can hit it.
func flying() -> bool:
	return dash > 0.0 and dash_block.has("over")


func can_throw() -> bool:
	return playing() and frozen <= 0.0 and scared <= 0.0 and lured <= 0.0 and under <= 0.0 and pause <= 0.0 and dash <= 0.0 and leap <= 0.0 and not (show >= 0.0 and show_star) and ammo >= 1.0


func can_star() -> bool:
	return playing() and frozen <= 0.0 and under <= 0.0 and dash <= 0.0 and leap <= 0.0 and not (show >= 0.0 and show_star) and star >= 1.0


func can_gadget() -> bool:
	return playing() and gadget != null and gadget.charge >= 1.0 and dash <= 0.0 and leap <= 0.0 and (frozen <= 0.0 or gadget.own("FREE", false))


## The colour of its clothes, ring and plate: 0 blue (the player's team), 1 orange, 2 red (everybody else on a big map).
func side() -> int:
	return 0 if team == 0 else 2 if gadget and gadget.battle and (gadget.battle.together > 0 or gadget.battle.heist) else 1


## Will the next star be the golden one?
func gold_next() -> bool:
	return golden >= GOLD


## What gadgets have done to it ends.
func forget() -> void:
	mirror = 0.0
	ward = 0.0
	steady = 0.0
	big = 0.0
	rooted = 0.0
	scared = 0.0
	lured = 0.0
	cover = 0.0
	veil = 0.0
	under = 0.0
	load_fast = 0.0
	triple = false
	giant = false
	drink = 0
