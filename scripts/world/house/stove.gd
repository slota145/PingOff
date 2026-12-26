extends FurnitureStory
## The stove: soup that somebody has to stir. Tapped: the lid jumps onto the pot and dances until it flies off, then the oven bakes fish biscuits.

const LONG := 6.4

var _pot: Node3D
var _spoon: Node3D
var _lid: Node3D
var _lid_on: Vector3
var _fire: Node3D
var _door: Node3D
var _tray: Node3D
var _biscuit: Node3D
var _steam: CPUParticles3D
var _stir := 0.0


func setup() -> void:
	stay = Vector2(6.0, 8.5)
	_pot = part("Pot")
	_spoon = part("Spoon")
	_lid = part("Lid")
	_lid_on = _pot.position + node("LidOn").position
	_fire = part("Fire")
	_door = part("Door")
	_tray = part("Tray")
	_biscuit = part("Biscuit")
	_biscuit.hide()
	_steam = spray(_pot.position + Vector3(0, 0.28, 0), 7, Color("#ffffff"), 0.055, 1.5, 0.35, 0.35, Vector3(0.12, 0, 0.12))
	_steam.emitting = true


func live(delta: float) -> void:
	var cook := here(stands[0]) != null
	var boil := swell(0.6, 2.7)
	_stir += delta * (5.0 if cook else 1.1) * (1.0 - swell(0.2, 3.4))
	_spoon.position = rest[_spoon] + Vector3(0.055 * sin(_stir), -0.10 * swell(0.2, 3.3), 0.055 * cos(_stir))
	_spoon.rotation = Vector3(0.10 * cos(_stir), 0, 0.10 * sin(_stir))
	_fire.scale = Vector3(1.0 + 0.3 * boil, 1.0 + 0.18 * sin(time * 19.0) + 0.12 * sin(time * 31.0) + 1.1 * boil, 1.0 + 0.3 * boil)
	_pot.rotation = Vector3(0.05 * sin(time * 37.0), 0, 0.05 * cos(time * 33.0)) * boil
	# the lid: up onto the pot, a mad dance, and a high flight home
	if telling(3.7):
		var up := way(0.0, 0.55)
		var home := way(2.7, 3.6)
		var dance := swell(0.6, 2.7, 0.1)
		_lid.position = rest[_lid].lerp(_lid_on, smoothstep(0.0, 1.0, up) * (1.0 - smoothstep(0.0, 1.0, home)))
		_lid.position.y += 0.45 * 4.0 * up * (1.0 - up) + 1.25 * 4.0 * home * (1.0 - home) + dance * 0.09 * absf(sin(clock * 17.0))
		_lid.rotation = Vector3(0.24 * sin(clock * 23.0) * dance + TAU * 2.0 * home, 0, 0.24 * cos(clock * 19.0) * dance)
	else:
		_lid.position = rest[_lid]
		_lid.rotation = Vector3.ZERO
	for k in 5:
		if past(0.7 + k * 0.4):
			Sounds.play(self, "click", -9.0, 0.7 + 0.12 * k)
			puff(_lid_on, 6, Color.WHITE, 0.07, 1.8, 0.4)
	if past(2.7):
		Sounds.play(self, "boing", -9.0, 1.3)
		puff(_lid_on, 18, Color("#ffd9a0"), 0.05, 3.4)
	if past(3.6):
		Sounds.play(self, "crystal", -13.0, 0.8)
	# the oven
	if past(3.7):
		Sounds.play(self, "bell", -13.0, 1.5)
	var open := swell(3.8, LONG, 0.45)
	_door.rotation.x = 1.36 * open
	_tray.position = rest[_tray] + Vector3(0, 0, 0.36 * swell(4.1, LONG - 0.35, 0.4))
	if past(4.1):
		puff(Vector3(0, 0.6, 0.6), 12, Color("#fff3dc"), 0.08, 1.2, 0.6)
	if past(4.7):
		feed(_biscuit, stands[0], Vector3(0, 0.55, 0.62), 0.7)
	if past(5.4):
		feed(_biscuit, stands[0], Vector3(0.2, 0.55, 0.62), 0.9)


func at_work(who: Resident, slot: Node3D, t: float, delta: float) -> void:
	super(who, slot, t, delta)
	if not telling(LONG):
		who.wings = 0.22 + 0.16 * sin(_stir)  # stirs with both wings
		who.lean.x = 0.10
		if beat(t, delta, 2.3, 1.8):
			who.trick("hop" if randf() < 0.5 else "wobble")
			puff(_pot.position + Vector3(0, 0.3, 0), 4, Color("#f0a860"), 0.03, 1.6)


func play() -> void:
	if not telling(LONG):
		begin()
	super()
