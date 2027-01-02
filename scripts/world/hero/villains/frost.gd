extends VillainMachine
## Baron Mróz on his snow blower: tracks that run, a screw of ice, a bent pipe that turns to the hero.

var _kick := 0.0
var _spin := 0.0
var _steam := 0.0


func build() -> void:
	_take("machine_frost", {"TrackL": "Body", "TrackR": "Body", "CleatsTop": "Body", "CleatsLow": "Body", "Engine": "Body", "Turret": "Body", "Hood": "Body", "Auger": "Body"})
	_pieces = {"cannon": [_parts.Turret], "auger": [_parts.Hood, _parts.Auger], "engine": [_parts.Engine]}
	_seat("foe_baron", _parts.Body, Vector3(0, 5.45, -2.6), 2.0)


func shoot() -> void:
	_kick = 1.0


func _move(delta: float) -> void:
	if _parts.is_empty():
		return
	var along := fposmod(who.walked, 0.62)
	_parts.CleatsTop.position.z = _rest.CleatsTop.z + along
	_parts.CleatsLow.position.z = _rest.CleatsLow.z - along
	_kick = maxf(0.0, _kick - delta * 3.5)
	var rush := who.prank == "charge" and who.state in ["aim", "do"]
	_spin = lerpf(_spin, 0.0 if who.state == "open" else 22.0 if rush or who.state == "come" else 4.0, 1.0 - exp(-4.0 * delta))
	if who.has("auger"):
		_parts.Auger.rotation.x += _spin * delta
	if who.has("cannon"):
		var off := view.game.body.at - who.at
		var turned := clampf(wrapf(atan2(off.x, off.z) - who.turn, -PI, PI), -2.4, 2.4) if who.prank in ["balls", "men"] and who.state in ["aim", "do"] else 0.25 * sin(_time * 0.8)
		_parts.Turret.rotation = Vector3(-0.22 * _kick + (0.35 if who.state == "open" else 0.0), lerp_angle(_parts.Turret.rotation.y, turned, 1.0 - exp(-6.0 * delta)), 0)
		_parts.Turret.scale = Vector3(1.0 + 0.14 * _kick, 1.0 - 0.12 * _kick, 1.0 + 0.14 * _kick)
	var tilt := Vector3.ZERO
	match who.state:
		"come":  # out of the street, nose first
			var t := clampf(who.time / 1.5, 0.0, 1.0)
			position.y += lerpf(-17.0, 0.0, t) + 5.0 * sin(PI * clampf((who.time - 1.0) / 0.9, 0.0, 1.0))
			tilt.x = -0.7 * (1.0 - smoothstep(0.9, 1.9, who.time))
		"aim":
			if rush:
				tilt.x = 0.05 * sin(_time * 40.0)
				position -= who.front() * 2.2 * smoothstep(0.2, 1.2, who.time)
		"do":
			tilt.x = -0.06 if rush else 0.0
		"open":
			tilt.z = 0.05 * sin(_time * 3.0)
	if who.prank == "steam" and who.state in ["aim", "do"]:
		tilt = Vector3(0.03 * sin(_time * 47.0), 0, 0.03 * cos(_time * 43.0))
	tilt.z += 0.04 * sin(_time * 55.0) * _pain
	_parts.Body.rotation = tilt
	_parts.Body.position = _rest.Body + Vector3(0, 0.07 * sin(_time * 24.0), 0)
	_steam -= delta
	if _steam <= 0.0 and who.has("engine") and who.at.distance_to(view.eye) < 130.0:
		_steam = 0.14 if who.state != "open" else 0.06
		for s: float in [-1.0, 1.0]:
			view.puff(who.place(2.5 * s, 13.0, -10.8), 1 if who.state != "open" else 3, 5.0, Color.WHITE if who.state != "open" else Color(0.62, 0.64, 0.7), 0.9, 1.2, 22.0)
	if who.state == "do" and rush and who.has("auger"):
		view.puff(who.place(0, 1.0, 10.5), 6, 16.0, Color.WHITE, 0.6, 0.7, 60.0, who.front() + Vector3.UP)
