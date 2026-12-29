class_name KartMoverActor
extends Node3D
## The picture of one KartMover: assets/models/kart/mover_<kind>.glb (tools/blender/kart_movers.py) with its moving parts.

## How high its origin hangs over the road.
const UP: Dictionary[String, float] = {"saucer": 2.6, "asteroid": 1.9, "puffer": 1.75, "spook": 0.55}
## These look back at those who come from behind.
const LOOKS_BACK: Array[String] = ["snowball", "asteroid", "saucer", "donut", "ginger", "jelly", "crab", "puffer", "octo", "spook", "jack"]

var mover: KartMover
var track: KartTrack
## The bell of the train has rung this time.
var rang := false
var _model: Node3D
var _parts: Dictionary[String, Node3D] = {}
var _shadow: MeshInstance3D
var _time := 0.0
var _hop := 0.0
## Sent away by somebody strong: seconds since then, -1 = no.
var _fly := -1.0
var _size := 1.0
var _lamps: Array[Node3D] = []


func set_up(one: KartMover, way: KartTrack) -> void:
	mover = one
	track = way
	_model = KartKit.model("mover_" + one.kind)
	add_child(_model)
	for part: Node3D in _model.find_children("*", "Node3D", true, false):
		_parts[str(part.name)] = part
	for see_through: String in ["Glass", "Beam"]:
		if _parts.has(see_through):
			var part := _parts[see_through] as MeshInstance3D
			part.material_override = _clear(see_through == "Beam")
			part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_shadow = MeshInstance3D.new()
	_shadow.mesh = KartKit.shadow(1.9)
	_shadow.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_shadow.top_level = true
	add_child(_shadow)
	if one.kind == "train":
		_make_crossing()
	pose(0.0)


## A little railway across the road with a tunnel on both sides and lamps that blink before the train comes.
func _make_crossing() -> void:
	var way := KartActor.direction(track, mover.s, 0.0)
	var over := track.at(mover.s, 0.0)
	var rails := KartKit.light("rails")
	rails.top_level = true
	add_child(rails)
	rails.global_transform = Transform3D(Basis(Vector3.UP, atan2(-way.z, way.x)), over + Vector3.UP * 0.03)
	for side: float in [-1.0, 1.0]:
		var tunnel := KartKit.model("tunnel")
		tunnel.top_level = true
		add_child(tunnel)
		var out := Vector3(-way.z, 0, way.x) * side
		tunnel.global_transform = Transform3D(Basis(Vector3.UP, atan2(-out.x, -out.z)), over + out * (KartMover.OUTSIDE - 1.5))
		var post := KartKit.model("crossing")
		post.top_level = true
		add_child(post)
		var foot := track.at(mover.s - 5.0, side * (track.half_at(mover.s - 5.0) + 1.3))
		post.global_transform = Transform3D(Basis(Vector3.UP, atan2(way.x, way.z)), foot)
		for lamp: String in ["LampA", "LampB"]:
			_lamps.append(post.find_child(lamp, true, false) as Node3D)


static func _clear(shines: bool) -> StandardMaterial3D:
	var look := StandardMaterial3D.new()
	look.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	look.albedo_color = Color(0.80, 1.0, 0.62, 0.42) if shines else Color(0.72, 0.93, 1.0, 0.26)
	look.roughness = 0.05
	look.rim_enabled = true
	look.rim = 1.0
	look.rim_tint = 0.2
	if shines:
		look.emission_enabled = true
		look.emission = Color(0.55, 0.85, 0.35)
	return look


## Somebody ran into it: it hops; somebody strong: it flies away over the hills and comes back later.
func hit(strong: bool) -> void:
	if strong:
		_fly = 0.0
	else:
		_hop = 1.0


func pose(delta: float) -> void:
	_time += delta
	_hop = maxf(0.0, _hop - delta * 1.8)
	var kind := mover.kind
	var way := KartActor.direction(track, mover.s, mover.turn)
	var home := track.at(mover.s, mover.u)
	var up: float = UP.get(kind, 0.0)
	var looks := way
	if kind in LOOKS_BACK:
		looks = -KartActor.direction(track, mover.s, 0.0)
	var slope := -atan(track.slope_at(mover.s)) * cos(mover.turn) * (-1.0 if kind in LOOKS_BACK else 1.0)
	var lean := 0.0
	var gone := mover.gone
	if _fly >= 0.0:
		_fly += delta
		if _fly > 1.1 and mover.away - KartMover.FLOWN + _fly > 0.0:
			_size = 0.0
		if _fly >= KartMover.FLOWN:
			_fly = -1.0
	else:
		_size = move_toward(_size, 1.0, delta * 2.5)
	var size := _size * mover.size
	var flying := _fly >= 0.0 and _fly < 1.1
	position = home + Vector3.UP * (up + 0.9 * sin(_hop * PI))
	if flying:
		var out := KartActor.direction(track, mover.s, 0.0)
		position += out * 26.0 * _fly + Vector3.UP * (17.0 * _fly - 6.0 * _fly * _fly)
		lean = _fly * 11.0
		size *= 1.0 - 0.55 * _fly
	match kind:
		"snowball":
			_parts.Ball.rotation.x = -gone / 1.6
			_parts.Face.rotation = Vector3(0.05 * sin(_time * 7.0), 0.0, 0.10 * sin(_time * 4.0))
		"plow", "train":
			for part in _parts:
				if part.begins_with("Wheel"):
					_parts[part].rotation.x = gone / maxf(_parts[part].position.y, 0.3)
			position.y += 0.03 * absf(sin(_time * 14.0))
			if kind == "train":
				_parts.Puff.position = Vector3(0, 4.6 + fmod(_time, 0.8) * 1.4, 1.85 - fmod(_time, 0.8) * 2.2)
				_parts.Puff.scale = Vector3.ONE * (0.5 + fmod(_time, 0.8))
				var ring := mover.warns()
				for i in _lamps.size():
					if is_instance_valid(_lamps[i]):
						_lamps[i].visible = ring and (fmod(_time, 0.6) < 0.3) == (i % 2 == 0)
		"robot":
			var step := sin(_time * 5.0)
			_parts.LegL.rotation.x = 0.55 * step
			_parts.LegR.rotation.x = -0.55 * step
			_parts.ArmL.rotation.x = -0.6 * step - 0.3
			_parts.ArmR.rotation.x = 0.6 * step - 0.3
			_parts.Key.rotation.z = _time * 4.0
			_parts.Head.rotation.y = 0.45 * sin(_time * 1.3)
			position.y += 0.10 * absf(cos(_time * 5.0))
			lean += 0.05 * sin(_time * 5.0)
		"tricera":
			for i in 4:
				_parts["Leg%d" % i].rotation.x = 0.5 * sin(_time * 8.0 + (0.0 if i in [0, 3] else PI))
			_parts.Head.rotation = Vector3(0.10 * sin(_time * 8.0), 0.35 * sin(_time * 1.7), 0.06 * sin(_time * 4.0))
			position.y += 0.06 * absf(sin(_time * 8.0))
		"egg":
			_parts.LegL.rotation.x = 0.95 * sin(_time * 13.0)
			_parts.LegR.rotation.x = -0.95 * sin(_time * 13.0)
			_parts.Body.rotation = Vector3(0.10, 0, 0.09 * sin(_time * 13.0))
			position.y += 0.22 * absf(cos(_time * 13.0))
		"donut":
			_parts.Ball.rotation.z = mover.u / 1.88
			_parts.Face.rotation = Vector3(0.05 * sin(_time * 7.0), 0.0, 0.06 * sin(_time * 5.0))
			lean += 0.06 * sin(_time * 3.1)
			position.y += 0.05 * absf(sin(_time * 9.0))
		"ginger":
			var pace := sin(_time * 8.0)
			_parts.LegL.rotation = Vector3(0.45 * pace, 0, 0.12 + 0.30 * pace)  # sideways, with its face to the drivers
			_parts.LegR.rotation = Vector3(-0.45 * pace, 0, -0.12 + 0.30 * pace)
			_parts.ArmL.rotation = Vector3(0, 0, 0.35 + 0.45 * sin(_time * 4.0))
			_parts.ArmR.rotation = Vector3(0, 0, -0.35 + 0.45 * sin(_time * 4.0))
			_parts.Head.rotation = Vector3(0, 0.30 * sin(_time * 1.6), 0.10 * sin(_time * 8.0))
			position.y += 0.16 * absf(cos(_time * 8.0))
			lean += 0.09 * pace
		"jelly":  # it hops; squashed when it lands, long in the air
			var beat := absf(sin(_time * 3.4))
			var flat := 0.24 * pow(1.0 - beat, 3.0) - 0.10 * beat + 0.04 * sin(_time * 17.0) * (1.0 - beat)
			position.y += 0.55 * beat
			for part: Node3D in [_parts.Body, _parts.Face]:
				part.scale = Vector3(1.0 + flat, 1.0 - flat, 1.0 + flat)
				part.rotation = Vector3(0.05 * sin(_time * 6.8), 0, 0.09 * sin(_time * 3.4))
		"crab":  # sideways, of course; its claws snap
			for i in 6:
				_parts["Leg%d" % i].rotation = Vector3(0, 0, 0.42 * sin(_time * 12.0 + i * 2.1)) + Vector3(0.18 * cos(_time * 12.0 + i * 2.1), 0, 0)
			for side: String in ["L", "R"]:
				var way_ := 1.0 if side == "L" else -1.0
				var lift := 0.22 * sin(_time * 3.2 + way_)
				_parts["Arm" + side].rotation = Vector3(0, 0, lift * way_)
				var claw := _parts["Claw" + side]
				if not claw.has_meta("home"):
					claw.set_meta("home", claw.position)
				var shoulder := _parts["Arm" + side].position
				var from_: Vector3 = claw.get_meta("home")
				claw.position = shoulder + (from_ - shoulder).rotated(Vector3.BACK, lift * way_)
				claw.rotation = Vector3(0, 0, lift * way_ - way_ * 0.55 * maxf(0.0, sin(_time * 8.0 + way_ * 0.6)))
				_parts["Eye" + side].rotation = Vector3(0.10 * sin(_time * 2.3), 0, 0.14 * sin(_time * 5.0 + way_))
			position.y += 0.10 * absf(sin(_time * 12.0))
			lean += 0.05 * sin(_time * 6.0)
		"puffer":  # it takes a deep breath and lets it out again
			var full := smoothstep(-0.2, 0.9, sin(_time * 2.0))
			var big := 0.86 + 0.34 * full + 0.02 * sin(_time * 21.0) * full
			for part in _parts:
				if not _parts[part].has_meta("home"):
					_parts[part].set_meta("home", _parts[part].position)
				_parts[part].position = (_parts[part].get_meta("home") as Vector3) * big
			_parts.Body.scale = Vector3.ONE * big
			_parts.FinL.rotation = Vector3(0, 0.55 * sin(_time * 11.0), 0.20 * sin(_time * 11.0))
			_parts.FinR.rotation = Vector3(0, -0.55 * sin(_time * 11.0), -0.20 * sin(_time * 11.0))
			_parts.Tail.rotation = Vector3(0, 0.45 * sin(_time * 7.0), 0)
			position.y += 0.22 * sin(_time * 2.6) + 0.12 * full
			lean += 0.10 * sin(_time * 1.9)
		"octo":  # its arms run in a wave round it
			for i in 8:
				var a := TAU * (i + 0.5) / 8.0 - PI / 2.0
				var axis := Vector3(sin(a), 0, cos(a))  # across the arm
				_parts["Arm%d" % i].basis = Basis(axis, 0.24 * sin(_time * 5.0 + i * 1.7) + 0.06) * Basis(Vector3.UP, 0.18 * cos(_time * 5.0 + i * 1.7))
			var breath := 0.05 * sin(_time * 5.0)
			_parts.Body.scale = Vector3(1.0 - breath, 1.0 + breath, 1.0 - breath)
			_parts.Body.rotation = Vector3(0.05 * sin(_time * 2.4), 0.22 * sin(_time * 1.4), 0.07 * sin(_time * 2.5))
			position.y += 0.16 * absf(sin(_time * 2.5))
		"spook":  # it floats, waves with both arms and turns its head
			_parts.ArmL.rotation = Vector3(0, 0, 0.30 + 0.45 * sin(_time * 6.0))
			_parts.ArmR.rotation = Vector3(0, 0, -0.30 + 0.45 * sin(_time * 6.0))
			_parts.Tail.rotation = Vector3(0.10 * sin(_time * 2.0), 0.40 * sin(_time * 3.4), 0)
			var tall := 0.05 * sin(_time * 3.0)
			for part: Node3D in [_parts.Body, _parts.Face]:
				part.scale = Vector3(1.0 - tall, 1.0 + tall, 1.0 - tall)
			_parts.Bow.rotation = Vector3(0, 0, 0.16 * sin(_time * 6.0))
			position.y += 0.30 * sin(_time * 2.2)
			lean += 0.12 * sin(_time * 1.7)
		"jack":  # it runs on its short legs
			var run := sin(_time * 14.0)
			_parts.LegL.rotation = Vector3(0.6 * run, 0, 0.15 + 0.55 * run)  # sideways, with its face to the drivers
			_parts.LegR.rotation = Vector3(-0.6 * run, 0, -0.15 + 0.55 * run)
			_parts.Body.rotation = Vector3(0.08, 0, 0.10 * run)
			position.y += 0.26 * absf(cos(_time * 14.0))
		"knight":  # it marches and looks about proudly
			var march := sin(_time * 6.0)
			_parts.LegL.rotation.x = 0.60 * march
			_parts.LegR.rotation.x = -0.60 * march
			_parts.ArmL.rotation = Vector3(-0.75 * march, 0, 0.10)
			_parts.ArmR.rotation = Vector3(0.75 * march, 0, -0.10)
			_parts.Head.rotation = Vector3(0.05 * sin(_time * 12.0), 0.50 * sin(_time * 1.5), 0)
			_parts.Scarf.rotation.z = 0.06 * march
			position.y += 0.10 * absf(cos(_time * 6.0))
			lean += 0.05 * march
		"saucer":
			position.y += 0.22 * sin(_time * 2.2)
			lean += 0.10 * sin(_time * 1.6)
			_parts.Beam.scale = Vector3(1.0 + 0.08 * sin(_time * 7.0), 1.0, 1.0 + 0.08 * sin(_time * 7.0))
		"asteroid":
			position.y += 0.15 * sin(_time * 1.8)
			_parts.Ball.rotation = Vector3(_time * 0.7, _time * 0.4, 0)
			_parts.Sparks.rotation.z = _time * 0.8
	basis = Basis(Vector3.UP, atan2(looks.x, looks.z)) * Basis(Vector3.RIGHT, slope + (lean if flying else 0.0)) * Basis(Vector3.BACK, 0.0 if flying else lean)
	var squash := 0.16 * sin(_hop * TAU)
	_model.scale = Vector3(1.0 + squash, 1.0 - squash, 1.0 + squash) * maxf(size, 0.01)
	_model.visible = size > 0.02
	_shadow.visible = _model.visible and not flying and is_visible_in_tree()
	_shadow.global_position = home + Vector3.UP * 0.05
