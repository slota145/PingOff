extends FurnitureStory
## The cake: the fish on top wags its tail. Tapped: candles pop up, everybody blows, confetti, and a slice for the guests.

const LONG := 5.2

var _low: Node3D
var _top: Node3D
var _fish: Node3D
var _candles: Node3D
var _flames: Node3D
var _slice: Node3D


func setup() -> void:
	stay = Vector2(6.0, 8.0)
	_low = part("TierLow")
	_top = part("TierTop")
	_fish = part("Fish")
	_candles = part("Candles")
	_flames = part("Flames")
	_slice = part("Slice")
	_slice.hide()


func live(_delta: float) -> void:
	var wild := swell(0.1, 1.2) + swell(3.0, LONG)
	_low.rotation.z = 0.035 * sin(clock * 11.0) * wild
	_top.rotation.z = -0.07 * sin(clock * 11.0 - 0.8) * wild
	_top.scale.y = 1.0 + 0.10 * sin(clock * 11.0) * wild
	_fish.rotation = Vector3(0, 0.35 * sin(time * (2.2 + 9.0 * wild)), 0)
	_fish.position = rest[_fish] + Vector3(0, 0.55 * maxf(0.0, sin(way(3.05, 3.8) * PI)), 0)
	if clock > 3.05 and clock < 3.8:
		_fish.rotation.y = TAU * 2.0 * way(3.05, 3.8)
	var grown := swell(0.25, LONG - 0.4, 0.3)
	size_of(_candles, grown * (1.35 + 0.25 * swell(0.3, 0.75, 0.2)))
	var blown := swell(2.3, 2.95, 0.1)  # the flames lie down, then they are gone
	_flames.visible = clock > 0.6 and clock < 2.95
	_flames.scale = Vector3(1.0 + 0.06 * sin(time * 17.0), (1.0 + 0.16 * sin(time * 23.0)) * (1.0 - 0.7 * blown), 1.0 + 0.06 * cos(time * 19.0))
	_flames.position = rest[_flames] + Vector3(0, 0, -0.08 * blown)
	for k in 3:
		if past(0.35 + 0.14 * k):
			Sounds.play(self, "crystal", -13.0, 1.2 + 0.25 * k)
	if past(0.6):
		Sounds.play(self, "bell", -15.0, 1.8)
	if past(2.3):
		Sounds.play(self, "glide", -10.0, 1.5)
	if past(2.95):
		puff(Vector3(0, 1.35, 0), 9, Color("#e8e8ee"), 0.06, 0.8, 0.6)
	if past(3.05):
		Sounds.play(self, "confetti", -8.0)
		for color: Color in [Color("#f27d9d"), Color("#7cc8f0"), Color("#f8d35e"), Color("#8fd481")]:
			puff(Vector3(0, 1.3, 0), 9, color, 0.04, 4.2)
	if past(3.5):
		feed(_slice, stands[0], Vector3(-0.2, 0.7, 0.6), 0.7)
	if past(4.3):
		feed(_slice, stands[1], Vector3(0.2, 0.7, 0.6), 0.7)


func at_work(who: Resident, slot: Node3D, t: float, delta: float) -> void:
	super(who, slot, t, delta)
	if telling(LONG):
		var blow := swell(1.8, 2.9, 0.4)
		if blow > 0.0:
			who.beak = 0.7 * blow
		who.lean.x = -0.12 * swell(1.5, 2.3, 0.3) + 0.20 * swell(2.25, 2.95, 0.15)
		who.wings = 0.6 * swell(3.0, 4.0) * absf(sin(clock * 9.0))
	elif beat(t, delta, 9.0, 0.8):
		begin()


func play() -> void:
	if not telling(LONG):
		begin()
	super()
	invite(true)
