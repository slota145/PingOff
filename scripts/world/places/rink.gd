extends Place
## Penguins skate: rounds, figures of eight, pirouettes together, and now and then a funny fall. The bulbs run round the ice.

const WIDE := Vector2(2.35, 1.5)  # the round, half axes
const EIGHT := Vector2(2.4, 1.5)
const CHANGE := 6.1  # only in this phase (radians) the round can become an eight and back without a crash
const CHANGING := 1.6  # and it takes so long (radians)
const FALL := 2.3  # seconds of spinning on the belly

## Everybody follows the same programme with a different phase, so nobody ever bumps into anybody.
var _phase := 0.0
var _line := 0.0  # 0 = evenly round the ice, 1 = one after another
var _eight := 0.0  # 0 = rounds, 1 = figures of eight
var _eight_next := false
var _change := -1.0  # the phase when the change began
var _clock := 0.0
var _spin := 0.0  # seconds left of the pirouette
var _next_spin := 5.0
var _party := 0.0
var _slots: Array[int] = [0, 0, 0, 0]  # who skates with this phase
var _bulbs: Array[StandardMaterial3D] = []
var _glide: AudioStreamPlayer


func _build() -> void:
	seats = 4
	guests = 3
	tall = 3.0
	var mesh := node("Bulbs") as MeshInstance3D
	for i in mesh.mesh.get_surface_count():
		var look := mesh.mesh.surface_get_material(i).duplicate() as StandardMaterial3D
		mesh.set_surface_override_material(i, look)
		_bulbs.append(look)
	mesh.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_glide = loop("glide", -17.0)


func _live(delta: float) -> void:
	_party = maxf(0.0, _party - delta)
	for i in _bulbs.size():
		var on := fposmod(_time * (3.4 if _party > 0.0 else 1.1) - i, 4.0) < 1.5
		_bulbs[i].emission_energy_multiplier = lerpf(_bulbs[i].emission_energy_multiplier, 1.7 if on else 0.12, 1.0 - exp(-10.0 * delta))
	var skaters := users().filter(func(who: Resident) -> bool: return who.away).size()
	if skaters == 0:
		_glide.stop()
	elif not _glide.playing:
		_glide.play()
	# the programme
	_clock += delta
	var eights := fposmod(_clock, 26.0) > 12.0
	_line = move_toward(_line, 1.0 if eights or _eight > 0.0 else 0.0, delta / 2.0)
	if _change >= 0.0:
		var done := clampf((_phase - _change) / CHANGING, 0.0, 1.0)
		_eight = done if _eight_next else 1.0 - done
		if done >= 1.0:
			_change = -1.0
	elif _line >= 1.0 and eights != (_eight > 0.5) and absf(angle_difference(_phase, CHANGE)) < 0.05:
		_change = _phase
		_eight_next = eights
	_next_spin -= delta
	if _next_spin <= 0.0 and _change < 0.0:
		_next_spin = randf_range(5.0, 7.5)
		_spin = 1.7
		if skaters > 0:
			sound("skate", -9.0, 1.3)
	_spin = maxf(0.0, _spin - delta)
	_phase += delta * (0.95 if _spin <= 0.0 else 0.0) * lerpf(1.0, 0.8, _eight)


func _process(delta: float) -> void:
	super(delta)
	if not seen and _glide.playing:
		_glide.stop()


func _tapped() -> void:
	_party = 6.0
	_next_spin = minf(_next_spin, 3.5)
	sound("bell", -9.0, 1.2)


## Whether somebody else with this number (get_instance_id) plays here now; numbers, because a penguin may leave the bay for good.
func _busy(number: int, me: Resident) -> bool:
	return users().any(func(who: Resident) -> bool: return who != me and who.get_instance_id() == number)


## Where the skater with this number is; a little later for the direction.
func _place_of(slot: int, later := 0.0) -> Vector3:
	var a := _phase + later + slot * TAU * lerpf(0.25, 0.14, _line)
	var at := Vector2(sin(a) * WIDE.x, cos(a) * WIDE.y).lerp(Vector2(sin(a) * EIGHT.x, sin(a * 2.0) * EIGHT.y), _eight)
	return point("ice") + Vector3(at.x, 0, at.y)


func _play(who: Resident, _hurry: bool) -> void:
	var me := who.get_instance_id()
	for i in 4:
		if _slots[i] == me:
			_slots[i] = 0
	var gap := point("gap")
	walk(who, gap.x - position.x + randf_range(-0.8, 0.8), gap.z - position.z)
	enter(who)
	var ride_ := {"slot": -1, "from": Vector3.ZERO, "long": randf_range(10.0, 14.0), "fall": randf_range(3.0, 7.5) if randf() < 0.6 else 99.0, "push": 0.0}
	who.steps.append({"act": func(time: float, delta: float) -> bool:
		if ride_.slot < 0:
			for i in 4:
				if not _busy(_slots[i], who):
					ride_.slot = i
					_slots[i] = me
					break
			if ride_.slot < 0:
				return true
			ride_.from = who.position
			sound("jump", -14.0)
		return _skate(who, ride_, time, delta)})
	who.steps.append({"call": func() -> void:
		if ride_.slot >= 0:
			_slots[ride_.slot] = 0
		who.lean = Vector2.ZERO
		leave(who, (who.position.x - position.x) * 0.8, 3.0, ["wave", "spin", "hop"].pick_random())})


func _skate(who: Resident, ride_: Dictionary, time: float, delta: float) -> bool:
	var here := _place_of(ride_.slot)
	var next := _place_of(ride_.slot, 0.06)
	var after := _place_of(ride_.slot, 0.12)
	var t := clampf(time / 0.7, 0.0, 1.0)
	who.position = (ride_.from as Vector3).lerp(here, t) + Vector3.UP * sin(t * PI) * 0.6
	var yaw := atan2(next.x - here.x, next.z - here.z)
	var bend := angle_difference(yaw, atan2(after.x - next.x, after.z - next.z))
	who.eyes = "happy"
	var lying := time - float(ride_.fall)
	if lying >= 0.0 and lying < FALL:  # oops! on the belly, round and round
		if who.stance != "belly":
			who.stance = "belly"
			who.lean = Vector2.ZERO
			who.quack()
			sound("slide", -8.0, 1.2)
			puff(who.position + Vector3(0, 0.2, 0), 18, 80.0, 2.6, Color("#eefaff"), 0.06)
		who.rotation.y = yaw + 5.0 * TAU * (1.0 - pow(1.0 - lying / FALL, 2.0))
		return false
	if who.stance == "belly":  # up again, as if nothing had happened
		who.stance = "stand"
		sound("jump", -14.0, 1.2)
	if _spin > 0.0 and t >= 1.0:
		who.rotation.y += delta * 15.0 * sin(clampf(_spin / 1.7, 0.0, 1.0) * PI)
		who.lean = who.lean.lerp(Vector2.ZERO, 1.0 - exp(-8.0 * delta))
		who.wings = lerpf(who.wings, 1.0 if ride_.slot % 2 == 0 else 0.45, 1.0 - exp(-8.0 * delta))
		if int(_spin * 8.0) != int((_spin + delta) * 8.0):
			puff(who.position, 3, 80.0, 1.6, Color("#eefaff"), 0.04, 0.4)
		return false
	# long pushes from one foot to the other, leaning into the curve
	var before: float = ride_.push
	ride_.push = before + delta * 4.2
	var push := sin(float(ride_.push) + ride_.slot)
	who.rotation.y = lerp_angle(who.rotation.y, yaw + push * 0.22, 1.0 - exp(-9.0 * delta))
	who.lean = who.lean.lerp(Vector2(0.16, clampf(-bend * 1.6, -0.3, 0.3) + push * 0.13), 1.0 - exp(-7.0 * delta))
	who.wings = lerpf(who.wings, 0.38 + 0.14 * push, 1.0 - exp(-6.0 * delta))
	if t >= 1.0 and int(float(ride_.push) / PI) != int(before / PI) and int(float(ride_.push) / PI) % 2 == ride_.slot % 2:
		sound("skate", -21.0, randf_range(1.0, 1.25))
	return time > float(ride_.long) and here.z > point("ice").z + 0.9
