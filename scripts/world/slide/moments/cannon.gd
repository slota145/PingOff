extends SlideMoment
## A shot into the sky: into a cannon (a volcano, a rocket...), a moment in the dark, bang, up to the clouds, once round on them and back down on a rainbow.

const DOOR := 12.0
## Where the origin of the model is, and how the barrel leans.
const GUN := 14.83
const LEAN := deg_to_rad(60.0)
const BARREL := 7.5
const SKY := 37.0
## The barrel in the model: where its middle line begins, how far it is to the edge of the muzzle.
const FOOT := Vector3(0, 0.5, 1.15)
const MOUTH := 9.15
## Seconds: the head pops out and looks round, ducks, the fuse burns, bang.
const LOOK := 0.35
const DUCK := 1.15
const FUSE := 1.38
const BANG := 2.35
const R := 10.0
const RAINBOW: Array[Color] = [Color("#ff5250"), Color("#ff9a35"), Color("#ffdf3e"), Color("#5cd868"), Color("#43b0ff"), Color("#9d74ff")]

var _in := 0.0
var _out := 0.0
var _on := 0.0
var _off := 0.0
var _middle := Vector3.ZERO
var _gun: MeshInstance3D
var _cord: MeshInstance3D
var _rubber: Array[ShaderMaterial] = []
## Seconds since it swallowed the penguin and since the bang, and to the next spark.
var _gulped := -1.0
var _shot := -1.0
var _spark := 0.0


func shape() -> void:
	speed = 22.0
	grip = 75.0
	var base: Vector3 = track.place(from, 0.0)
	var points := PackedVector3Array()
	var x := 0.0
	while x < GUN - 5.0 * sin(LEAN):
		points.append(Vector3(base.x, base.y, -(from + x)))
		x += 0.3
	for k in 21:
		var a := LEAN * k / 20.0
		points.append(Vector3(base.x, base.y + 5.0 * (1.0 - cos(a)), -(from + GUN - 5.0 * sin(LEAN) + 5.0 * sin(a))))
	var foot := points[-1]
	for k in range(1, 26):
		points.append(foot + Vector3(0, sin(LEAN), -cos(LEAN)) * BARREL * k / 25.0)
	_in = 0.0
	var muzzle := points[-1]
	# up and over to the clouds
	var sky := Vector3(base.x, base.y + SKY, -(from + 42.0))
	var a_ := Vector3(0, sin(LEAN), -cos(LEAN)) * 52.0
	var b_ := Vector3(0, -0.10, -1.0) * 34.0
	for k in range(1, 121):
		var t := k / 120.0
		points.append((2 * t * t * t - 3 * t * t + 1) * muzzle + (t * t * t - 2 * t * t + t) * a_ + (3 * t * t - 2 * t * t * t) * sky + (t * t * t - t * t) * b_)
	# once round
	_middle = sky + Vector3(side * R, 0, 0)
	for k in range(1, 181):
		var a := TAU * k / 180.0
		points.append(_middle + Vector3(-side * R * cos(a), -6.5 * smoothstep(0.0, 1.0, k / 180.0), -R * sin(a)))
	# and down
	var high := points[-1].y - base.y
	var rest := to - from - 42.0
	for k in range(1, 221):
		var t := k / 220.0
		points.append(Vector3(base.x, base.y + high * (1.0 - smoothstep(0.0, 1.0, t) * 0.75 - t * 0.25 * (2.0 - t)), -(from + 42.0 + rest * t)))
	points = _soft(points, 6)
	var ups := PackedVector3Array()
	var halves := PackedFloat32Array()
	var gone := 0.0
	var long_ := 0.0
	for k in points.size() - 1:
		long_ += points[k].distance_to(points[k + 1])
	for k in points.size():
		if k > 0:
			gone += points[k].distance_to(points[k - 1])
		var way := (points[mini(k + 1, points.size() - 1)] - points[maxi(k - 1, 0)]).normalized()
		var bank := Vector3.ZERO
		if points[k].y > base.y + SKY - 9.0 and absf(points[k].x - base.x) > 0.01:
			bank = (_middle - points[k]) * Vector3(1, 0, 1) / R * 0.42 * smoothstep(0.0, 5.0, absf(points[k].x - base.x))
		ups.append((Vector3.UP + bank).slide(way).normalized())
		halves.append(lerpf(ROAD, 2.3, smoothstep(0.0, DOOR - 2.0, gone)) if gone < 60.0 else lerpf(2.9, ROAD, smoothstep(long_ - 26.0, long_ - 4.0, gone)))
	_line(points, ups, halves)
	_in = DOOR
	_out = _find(-from - GUN - BARREL * cos(LEAN))
	_on = _find(-from - 40.5)
	_off = _find(-from - 42.5, _on + 45.0)
	gaps = [Vector2(_in, _on)]
	stop = _out - 0.8
	wait = BANG
	beats = [[0.02, "pop"], [LOOK + 0.35, "look"], [FUSE, "fuse"]]
	events = [[_in, "load"], [_out - 0.6, "boom"], [_on - 2.0, "clouds"], [_off + 2.0, "rainbow"]]


## Never backwards, also while it goes round.
func s_at(q: float) -> float:
	if q > _on and q < _off:
		return from + lerpf(40.5, 42.5, (q - _on) / (_off - _on))
	return clampf(-frame(clampf(q, 0.0, long)).origin.z, from, to)


func air(q: float) -> bool:
	return q > _in and q < _on


func hidden(q: float) -> bool:
	return q > _in + 0.8 and (q < stop or held > FUSE and q < _out - 0.2)


func holds(q: float) -> bool:
	return q > _in - 3.0 and q < _out - 0.4


func pace(q: float) -> float:
	if q < _in:
		return 20.0
	if q < stop:
		return 17.0
	if q < _on:
		return lerpf(56.0, 19.0, smoothstep(0.0, 0.75, (q - _out) / (_on - _out)))
	return lerpf(19.0, 31.0, smoothstep(_off, _off + 30.0, q))


func spin(q: float) -> Vector3:
	var t := (q - _out) / (_on - _out)  # first like a screw, and up there one slow somersault
	return Vector3(TAU * smoothstep(0.58, 0.97, t), 0, side * 3.0 * TAU * (1.0 - pow(1.0 - clampf(t / 0.6, 0.0, 1.0), 1.7)))


func glide(q: float) -> float:
	var t := (q - _out) / (_on - _out)
	return lerpf(62.0, 26.0, smoothstep(0.03, 0.26, t) * (1.0 - smoothstep(0.82, 1.0, t))) if turbo and t > 0.0 and t < 1.0 else INF


## With turbo it shoots far over the clouds, right into the fireworks.
func lift(q: float) -> float:
	var t := (q - _out) / (_on - _out)
	return 15.0 * pow(sin(PI * pow(t, 1.8)), 2.0) if turbo and t > 0.0 and t < 1.0 else 0.0


func lights() -> Array[Array]:
	return [[0.0, _in, 0.92, 0.07, false], [_on + 1.0, long, 0.95, 0.07, false]]


func rings() -> Array[float]:
	var all: Array[float] = []
	for k in 6:
		all.append(lerpf(_out, _on, 0.12 + k * 0.15))
	return all


func _change() -> void:
	for k in 6:
		events.append([lerpf(_out, _on, 0.25 + 0.13 * k), "firework"])
	for k in 5:
		events.append([lerpf(_on, long, 0.1 + 0.18 * k), "firework"])


func stretch(q: float) -> float:
	return 1.0 + 0.55 * smoothstep(_out - 0.9, _out + 1.5, q) * (1.0 - smoothstep(_out + 5.0, _out + 22.0, q))


## The middle line of the barrel, metres from its beginning.
func _barrel(far: float) -> Vector3:
	return Vector3(_at[0].x, _at[0].y - 0.1, -(from + GUN)) + FOOT + _aim() * far


static func _aim() -> Vector3:
	return Vector3(0, sin(LEAN), -cos(LEAN))


## Up comes the head, a look to both sides, and quickly down again.
func posture(eye: Vector3) -> Transform3D:
	var up := 1.0 - pow(1.0 - clampf(held / 0.26, 0.0, 1.0), 3.0)
	up += 0.30 * sin(clampf(held / LOOK, 0.0, 1.0) * PI)
	up *= 1.0 - smoothstep(DUCK, FUSE - 0.04, held)
	up += 0.12 * sin(smoothstep(DUCK - 0.16, DUCK + 0.02, held) * PI)
	var at := _barrel(MOUTH + lerpf(-2.0, 0.22, up))
	var to := (eye - at).slide(_aim()).normalized()
	var turned := 0.85 * sin(smoothstep(LOOK, DUCK - 0.12, held) * TAU)
	var front := to.rotated(_aim(), turned)
	return Transform3D(Basis(_aim().cross(front), _aim(), front) * Basis(Vector3.BACK, 0.16 * sin(turned * 2.2)), at)


## Its own node of rubber: it swallows, blows itself up, trembles and spits.
func furnish(theme: SlideTheme) -> void:
	_gun = MeshInstance3D.new()
	_gun.mesh = SlideTheme.moment_model(theme.gun)
	_rubber.clear()
	for i in _gun.mesh.get_surface_count():
		var look := ShaderMaterial.new()
		look.shader = load("res://assets/shaders/slide_gun.gdshader")
		look.set_shader_parameter("barrel", _aim())
		look.set_shader_parameter("foot", FOOT)
		look.set_shader_parameter("glow", 1.0 if _gun.mesh.surface_get_material(i).resource_name == "paint_glow" else 0.0)
		_gun.set_surface_override_material(i, look)
		_rubber.append(look)
	_gun.position = Vector3(_at[0].x, _at[0].y - 0.1, -(from + GUN))
	track.keep(_gun, to + 4.0, true)
	if theme.gun == "GunDino":
		return  # a volcano needs no fuse
	_cord = MeshInstance3D.new()
	var stick := CylinderMesh.new()
	stick.top_radius = 0.09
	stick.bottom_radius = 0.09
	stick.height = 1.0
	stick.radial_segments = 8
	var brown := StandardMaterial3D.new()
	brown.albedo_color = Color("#f3e2b8")
	stick.material = brown
	_cord.mesh = stick
	_gun.add_child(_cord)


func live(delta: float, q: float, ride: Node3D) -> void:
	if not is_instance_valid(_gun):
		return
	if q > _in and _gulped < 0.0:
		_gulped = 0.0
	if q > stop and _shot < 0.0:
		_shot = 0.0
	_gulped += delta if _gulped >= 0.0 else 0.0
	_shot += delta if _shot >= 0.0 else 0.0
	var longer := 1.0
	var wider := 1.0
	var at := 0.0
	var swell := 0.0
	var shake := 0.0
	var power := clampf((held - DUCK) / (BANG - DUCK), 0.0, 1.0)
	if _shot >= 0.0:  # bang: long and thin, and it swings until it is still again
		var swing := exp(-4.2 * _shot) * cos(19.0 * _shot)
		longer = 1.0 + 0.34 * swing
		wider = 1.0 - 0.20 * swing
		at = lerpf(1.0, MOUTH, minf(_shot / 0.10, 1.0))
		swell = 0.45 * exp(-9.0 * _shot)
	elif power > 0.0:  # it holds its breath
		longer = 1.0 - 0.24 * smoothstep(0.0, 1.0, power)
		wider = 1.0 + 0.13 * power
		at = 1.6
		swell = 0.42 * power * power + 0.05 * sin(held * 30.0) * power
		shake = sin(held * 75.0) * power * power
	elif _gulped >= 0.0:  # a lump goes up the barrel, and the muzzle opens when the head comes out
		var t := _gulped / 0.45
		at = lerpf(-1.0, MOUTH, minf(t, 1.0))
		swell = 0.32 * (1.0 - smoothstep(1.0, 1.6, t))
		longer = 1.0 + 0.10 * sin(minf(t, 1.0) * TAU) + 0.05 * sin(held * 9.0) * exp(-3.0 * held)
	for look in _rubber:
		look.set_shader_parameter("longer", longer)
		look.set_shader_parameter("wider", wider)
		look.set_shader_parameter("swell_at", at)
		look.set_shader_parameter("swell", swell)
		look.set_shader_parameter("shake", shake)
	var burnt := clampf((held - FUSE) / (BANG - FUSE), 0.0, 1.0)
	var out := Vector3(0, cos(LEAN), sin(LEAN))
	var root := FOOT + _aim() * 1.7 + out * (2.05 + 0.35 * power)
	var left := 1.5 * (1.0 - burnt)
	var way := (out + _aim() * 0.5).normalized()
	if is_instance_valid(_cord):
		_cord.visible = _shot < 0.0 and left > 0.05
		_cord.transform = Transform3D(Basis(Vector3.RIGHT, way, Vector3.RIGHT.cross(way)) * Basis.from_scale(Vector3(1, maxf(left, 0.05), 1)), root + way * left * 0.5)
	if held > FUSE and _shot < 0.0:
		_spark -= delta
		if _spark <= 0.0:
			_spark = 0.05
			var tip := _gun.position + (root + way * left if is_instance_valid(_cord) else FOOT + _aim() * MOUTH)
			Puff.burst(ride, tip, 7, 80.0, 4.5, Color("#ffe14d") if randf() < 0.6 else Color("#ff8a2e"), 0.09, 0.35)
			if randf() < 0.4:
				Puff.burst(ride, tip, 3, 40.0, 2.0, Color("#ffffff"), 0.2, 0.7, Vector3.UP, 1.0)


func coins() -> Array[Array]:
	var all: Array[Array] = []
	for k in 3:
		all.append([2.5 + k * 3.0, 0.0, 0.0, 1])
	var many := 16 if turbo else 9
	for k in many:
		var there := _out + 5.0 + k * 4.2 * 8.0 / (many - 1)
		all.append([there, 0.0, lift(there), 5 if k == 8 or turbo and k % 4 == 0 else 1])
	var q := _on + 4.0
	while q < _off - 2.0:
		all.append([q, 1.8 * sin(q * 0.16), 0.0, 5 if turbo and fmod(q, 9.9) < 3.3 else 1])
		q += 3.3
	var k_ := 0
	while q < long - 8.0:
		all.append([q, 2.0 * sin(k_ * 0.42), 0.0, 5 if k_ % 7 == 6 else 1])
		q += 3.4
		k_ += 1
	return all


## White as a cloud up there, and then all the colours.
func tint(q: float, usual: Color, a := 0.0) -> Color:
	if q < _on:
		return usual
	var k := clampf((a + 1.0) * 0.5 * 6.0 - 0.5, 0.0, 5.0)
	var color := RAINBOW[int(k)].lerp(RAINBOW[mini(int(k) + 1, 5)], smoothstep(0.3, 0.7, k - int(k)))
	return Color("#f4f9ff").lerp(color, smoothstep(_off - 9.0, _off + 3.0, q)).lerp(usual, smoothstep(long - 16.0, long - 2.0, q))


func columns() -> int:
	return 25


func view(q: float, u: float, h: float) -> Array[Vector3]:
	var both := super(q, u, h)
	var high := Vector3(0, lift(q), 0)
	both[0] += high * 0.8
	both[1] += high * 0.95
	var aside := smoothstep(2.0, _in + 1.0, q) * (1.0 - smoothstep(_out + 3.0, _out + 24.0, q))
	var gun := Vector3(_at[0].x, _at[0].y, -(from + GUN))
	var stand := gun + Vector3(-side * 11.0, 4.6, 12.0)
	var look := gun + Vector3(0, 6.2, -1.2)
	if q >= _in and q <= stop:  # near when the head comes out, and back again to see the whole gun shake
		var near := smoothstep(0.0, 1.0, (q - _in) / (stop - _in)) * (1.0 - smoothstep(DUCK, FUSE + 0.35, held))
		var mouth := _barrel(MOUTH)
		stand = stand.lerp(mouth + Vector3(-side * 4.7, 2.5, 2.9), near)
		look = look.lerp(mouth - _aim() * 0.1, near)
		stand += Vector3(side * 0.8, -0.4, -1.8) * smoothstep(FUSE + 0.2, BANG, held)
	elif q > stop and q < _on:  # the eyes follow who flies
		look = look.lerp(place(q, 0.0, lift(q)), smoothstep(_out + 1.0, _out + 12.0, q))
	both = [both[0].lerp(stand, aside), both[1].lerp(look, aside)]
	if turbo and q > _out - 1.0 and q < _on + 1.0:  # behind it all the way over the clouds, never right under it
		var t := (q - _out) / (_on - _out)
		var who := place(q, 0.0, lift(q))
		both[1] = both[1].lerp(who + Vector3(0, 1.9, -1.0), smoothstep(-0.02, 0.10, t) * (1.0 - smoothstep(0.86, 1.02, t)))
		both[0] = both[0].lerp(who + Vector3(-side * 3.2, 1.6, 8.5), smoothstep(0.0, 0.24, t) * (1.0 - smoothstep(0.84, 1.02, t)))
	return both


func sway(q: float, _u: float) -> float:
	return -side * 0.20 * smoothstep(_on - 3.0, _on + 8.0, q) * (1.0 - smoothstep(_off - 10.0, _off, q))


func props() -> Dictionary[String, Array]:
	var all: Dictionary[String, Array] = {"CloudA": [], "CloudB": [], "Rainbow": [], "Flag": []}
	for way: float in [-1.0, 1.0]:
		for x: float in [2.0, 7.0]:
			all["Flag"].append(Transform3D(Basis.IDENTITY, Vector3(_at[0].x + way * (ROAD + 1.7), _at[0].y - 0.7, -(from + x))))
	var q := _on + 0.5
	var k := 0
	while q < _off + 6.0:  # the way lies on clouds
		var here := frame(q)
		for way: float in [-1.0, 1.0]:
			var size := 0.85 + 0.25 * sin(k * 2.3 + way)
			all["CloudA"].append(Transform3D(Basis(Vector3.UP, k * 1.7 + way) * Basis.from_scale(Vector3.ONE * size), here.origin + here.basis.x * way * (half(q) + 0.75) - here.basis.y * (0.75 + 0.2 * size)))
		q += 3.1
		k += 1
	for i in 16:  # and others drift around
		var a := i * 2.4
		var far := 23.0 + 3.4 * (i % 6)
		if absf(_middle.x + cos(a) * far - _at[0].x) < 9.0:
			continue  # not where the penguin flies
		all["CloudB"].append(Transform3D(Basis(Vector3.UP, a) * Basis.from_scale(Vector3.ONE * (1.1 + 0.2 * (i % 4))), _middle + Vector3(cos(a) * far, -9.0 + 3.7 * (i % 5), sin(a) * far - 8.0)))
	var first := frame(_off + 7.0)
	all["Rainbow"].append(Transform3D(Basis.from_scale(Vector3.ONE * 0.62), first.origin + Vector3(0, -1.6, 0)))
	return all


func clear_of(s: float, x: float) -> bool:
	return absf(x) < 8.0 or s < from + 26.0 and (absf(x) < 11.0 or x * side < 0.0 and absf(x) < 18.0)
