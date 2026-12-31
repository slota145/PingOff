class_name HugsBrain
extends RefCounted
## The computer plays the hug game (tests, pictures, balance). skill: 0 = a small child, 1 = a good player.

var skill := 0.6
var random := RandomNumberGenerator.new()
var _think := 0.0
var _way := Vector2.ZERO


func _init(how := 0.6, seed_ := 1) -> void:
	skill = how
	random.seed = seed_


func lead(play: HugsRound, delta: float) -> void:
	play.prize_over()
	while play.waiting > 0:
		var cards := play.cards()
		var pick := cards[random.randi() % cards.size()]
		if skill > 0.5:
			for card in cards:
				if card.level > pick.level and not card.get("boost", false):
					pick = card
		play.take(pick)
	_think -= delta
	if _think > 0.0:
		return
	_think = lerpf(0.55, 0.12, skill)
	var best := -INF
	for i in 12:
		var way := Vector2.from_angle(TAU * i / 12.0)
		var there := play.at + way * 1.6
		var good := random.randf() * lerpf(3.0, 0.3, skill) + way.dot(_way) * 0.7
		for foe in play.foes:
			var d := foe.at.distance_to(there) - foe.r
			if d < 3.0 and foe.bubble <= 0.0:
				good -= (3.0 - d) * (3.0 - d) * lerpf(0.10, 0.5, skill)
		for mark in play.marks:
			if there.distance_to(mark.at) < mark.r + 0.6:
				good -= 6.0 * skill
		var near := INF
		for flake in play.lying:
			near = minf(near, there.distance_to(flake.at))
		if near < 9.0:
			good += (9.0 - near) * 0.35
		for thing in play.goods:
			var d := there.distance_to(thing.at)
			if d < 8.0:
				good += (8.0 - d) * 0.5
		if play.field.push_out(there, 0.4).distance_to(there) > 0.05:
			good -= 2.0
		if good > best:
			best = good
			_way = way
	play.stick = _way
