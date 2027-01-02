extends HeroRobot
## The robot spider that turns into a fighter plane. Its eight feet stand where they were put and step one after another, on streets, roofs and walls.

const ABOVE := {"JawL": "Head", "JawR": "Head", "SpinL": "PodL", "SpinR": "PodR", "NozzleL": "PodL", "NozzleR": "PodR", "FinL": "PodL", "FinR": "PodR",
	"WingAL": "PodL", "WingAR": "PodR", "WingBL": "WingAL", "WingBR": "WingAR", "WingCL": "WingBL", "WingCR": "WingBR", "Frame": "Canopy"}
## How long the three pieces of a leg are.
const A := 1.12
const B := 1.30
const C := 1.52
## How high the heart is over the ground.
const HIGH := 1.30
## Where the feet like to stand: out to the side and ahead.
const STAND: Array[Vector2] = [Vector2(1.75, 2.75), Vector2(2.75, 1.15), Vector2(2.75, -0.75), Vector2(1.85, -2.45)]

var _legs: Array[Array] = []
var _feet: Array[Vector3] = []
var _from: Array[Vector3] = []
var _steps := PackedFloat32Array()
var _shot := 0.0
var _flames: Array[MeshInstance3D] = []
var _up := Vector3.UP
var _ahead := Vector3.BACK
var _roll := 0.0
var _twirl := 0.0
var _sink := 0.0
var _last := Vector3.INF
var _fresh := true
var _turbo := 0.0
var _hover := 0.0


func build() -> void:
	_take("bot_spider", ABOVE)
	var glass := StandardMaterial3D.new()
	glass.albedo_color = Color(0.35, 0.85, 1.0, 0.42)
	glass.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	glass.roughness = 0.1
	(_parts["Canopy"] as MeshInstance3D).material_override = glass
	(_parts["Canopy"] as MeshInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	for small: String in ["Frame", "JawL", "JawR", "SpinL", "SpinR", "Nose1", "Nose2", "Box", "NozzleL", "NozzleR", "StabL", "StabR", "PlateL", "PlateR"]:
		(_parts[small] as MeshInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	for n in 8:
		var leg := []
		for piece: String in ["A", "B", "C"]:
			var part := MeshInstance3D.new()
			part.mesh = CityKit.mesh("bot_leg", piece)
			_shine(part)
			add_child(part)
			leg.append(part)
		_legs.append(leg)
		_feet.append(Vector3.ZERO)
		_from.append(Vector3.ZERO)
		_steps.append(1.0)
	var fire_ := StandardMaterial3D.new()
	fire_.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	fire_.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	fire_.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	fire_.disable_fog = true
	fire_.vertex_color_use_as_albedo = true
	fire_.cull_mode = BaseMaterial3D.CULL_DISABLED
	var cone := _flame()
	for side: String in ["L", "R"]:
		var flame := MeshInstance3D.new()
		flame.mesh = cone
		flame.material_override = fire_
		flame.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		flame.position = Vector3(0, 0, -0.5)
		_parts["Nozzle" + side].add_child(flame)
		_flames.append(flame)


## A tongue of light 1 m long, backwards.
static func _flame() -> Mesh:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	for layer: Array in [[0.33, 1.0, Color(0.15, 0.45, 1.0, 0.75)], [0.2, 0.62, Color(0.75, 1.0, 1.0, 1.0)]]:
		for k in 12:
			var a := TAU * k / 12.0
			var b := TAU * (k + 1) / 12.0
			var r: float = layer[0]
			for p: Array in [[a, r, 0.0, 1.0], [b, r, 0.0, 1.0], [b, r * 0.9, 0.35, 0.75], [a, r, 0.0, 1.0], [b, r * 0.9, 0.35, 0.75], [a, r * 0.9, 0.35, 0.75], [a, r * 0.9, 0.35, 0.75], [b, r * 0.9, 0.35, 0.75], [a, 0.0, 1.0, 0.0]]:
				var color: Color = layer[2]
				color.a *= p[3]
				tool.set_color(color)
				tool.add_vertex(Vector3(cos(p[0]) * p[1], sin(p[0]) * p[1], -float(p[2]) * float(layer[1])))
	return tool.commit()


func pilot() -> Vector3:
	return Vector3(0, -0.40, 1.45) if shape > 0.75 else Vector3.INF


func passenger() -> Vector3:
	return Vector3(0, 0.72 + 0.25 * (1.0 - shape), lerpf(0.6, -0.5, shape))


func fire() -> void:
	_shot = 1.0


func twirl() -> void:
	_twirl = TAU


func land(hard: float) -> void:
	_sink = clampf(hard / 36.0, 0.15, 0.7)


# --- the parts ---

## All that folds, for the shape of now.
func fold() -> void:
	var open := sin(PI * clampf(shape, 0.0, 1.0))
	_fold("Nose0", _k(0.30, 0.70), Vector3(0, -0.02, -1.16), Vector3.ZERO)
	_fold("Nose1", _k(0.40, 0.82), Vector3(0, 0, -2.3), Vector3.ZERO)
	_fold("Nose2", _k(0.50, 0.95), Vector3(0, 0.05, -3.05), Vector3.ZERO)
	_fold("Canopy", _k(0.45, 0.9), Vector3(0, -0.36, -1.1), Vector3.ZERO)
	# the head dives under the belly and looks ahead from there
	var head := _k(0.0, 0.45)
	_parts["Head"].transform = Transform3D(Basis(Vector3.RIGHT, 0.10 * (1.0 - head) + 0.5 * sin(PI * head)).scaled_local(Vector3.ONE * lerpf(1.0, 0.80, head)),
		_rest["Head"] + Vector3(0, -0.34 * sin(PI * head * 0.5), -1.05 * head))
	for s: float in [-1.0, 1.0]:
		var side := "L" if s < 0.0 else "R"
		var chew := 0.16 * sin(_time * 3.1) * (1.0 - head)
		_parts["Jaw" + side].transform = Transform3D(Basis(Vector3.RIGHT, -1.25 * head) * Basis(Vector3.BACK, s * (0.12 + chew)), _rest["Jaw" + side])
		_parts["Plate" + side].transform = Transform3D(Basis(Vector3.BACK, s * -0.1 * open) * Basis(Vector3.RIGHT, -0.95 * open), _rest["Plate" + side] + Vector3(s * 0.25, 0.10, 0) * open)
		_fold("Pod" + side, _k(0.1, 0.6), Vector3(s * 0.03, 0.22, -0.1), Vector3(0.33, s * -0.10, 0))
		_fold("Fin" + side, _k(0.35, 0.85), Vector3(s * -0.10, -0.05, 0.55), Vector3(-1.20, 0, s * 0.35))
		_fold("WingA" + side, _k(0.25, 0.75), Vector3(s * 0.06, 0, 0.0), Vector3(0, 0, s * 1.52))
		_fold("WingB" + side, _k(0.40, 0.85), Vector3.ZERO, Vector3(0, 0, s * 1.55))
		_fold("WingC" + side, _k(0.55, 1.0), Vector3(0, 0.13, 0), Vector3(0, 0, s * -3.10))
		_fold("Stab" + side, _k(0.5, 0.9), Vector3(s * -0.25, 0.05, 0.5), Vector3(0, s * 1.15, 0))
		_parts["Nozzle" + side].transform = Transform3D(Basis(Vector3.RIGHT, -1.15 * _hover), _rest["Nozzle" + side] + Vector3(0, 0, 0.84) * (1.0 - _k(0.3, 0.7)))
	var up := maxf(_shot, 0.0)
	_parts["Box"].position = _rest["Box"] + Vector3(0, -0.22 + 0.55 * smoothstep(0.0, 0.35, up), 0)


func _blades(delta: float) -> void:
	for side: String in ["L", "R"]:
		_parts["Spin" + side].rotate_object_local(Vector3.BACK, delta * (5.0 + 28.0 * shape))


## One leg through its four points, every piece as long as it is.
func _set_leg(n: int, hip: Vector3, knee: Vector3, ankle: Vector3, tip: Vector3, out: Vector3) -> void:
	var at := hip
	var ends: Array[Vector3] = [knee - hip, ankle - knee, tip - ankle]
	for k in 3:
		var way := ends[k].normalized()
		var up := (out if k > 0 else Vector3.UP)
		if absf(way.dot(up)) > 0.97:
			up = Vector3.BACK
		var side := up.cross(way).normalized()
		(_legs[n][k] as Node3D).transform = Transform3D(Basis(side, way.cross(side), way), at)
		at += way * [A, B, C][k]


static func side_of(n: int) -> float:
	return -1.0 if n % 2 == 0 else 1.0


func _hip(n: int) -> Vector3:
	return Vector3(side_of(n) * 0.80, -0.34, 0.95 - 0.52 * (n / 2))


## The legs: feet in the axes of the robot, folded away under the wings as it becomes a plane.
func _bend_legs(feet: Array[Vector3]) -> void:
	for n in 8:
		var s := side_of(n)
		var row := n / 2
		var hip := _hip(n)
		var foot := feet[n]
		var flat := Vector3(foot.x - hip.x, 0, foot.z - hip.z)
		var out := flat.normalized() if flat.length() > 0.1 else Vector3(s, 0, 0)
		# the last piece stands nearly upright, the other two bow up to it
		var ankle := foot + (Vector3.UP * 0.93 - out * 0.10 + out * 0.45 * clampf((flat.length() - 1.6) * -0.6, -0.4, 1.0)).normalized() * C
		var way := ankle - hip
		var far := clampf(way.length(), 0.3, A + B - 0.02)
		var along := way.normalized()
		ankle = hip + along * far
		var x := (A * A - B * B + far * far) / (2.0 * far)
		var high := sqrt(maxf(0.0, A * A - x * x))
		var bow := (Vector3.UP - along * along.y).normalized()
		var knee := hip + along * x + bow * high
		var tip := foot
		var k := smoothstep(0.05 + row * 0.07, 0.55 + row * 0.1, shape)
		if k > 0.0:
			var base := Vector3(s * (0.50 + 0.33 * row), -0.44 - 0.02 * row, 0.62 - 0.16 * row)
			var knee2 := base + Vector3(0, -0.04, -A)
			var ankle2 := knee2 + Vector3(0, -0.10, B)
			var tip2 := ankle2 + Vector3(0, -0.02, -C)
			var mid := Vector3(s * 0.5, -0.6, 0) * sin(PI * k)
			hip = hip.lerp(base, k)
			knee = knee.lerp(knee2, k)
			ankle = ankle.lerp(ankle2, k) + mid
			tip = tip.lerp(tip2, k) + mid
		_set_leg(n, hip, knee, ankle, tip, out.lerp(Vector3.DOWN, k))


## Where the feet stand when nothing moves.
func _standing(n: int) -> Vector3:
	var to := STAND[n / 2]
	return Vector3(side_of(n) * to.x, -HIGH, to.y)


func fresh() -> void:
	_fresh = true
	_sink = 0.7


func pose(k: float, hanging := false) -> void:
	shape = k
	fold()
	var feet: Array[Vector3] = []
	for n in 8:
		var place := _standing(n)
		feet.append(Vector3(place.x * 0.8, place.y - 0.4, place.z * 0.8) if hanging else place)
	_bend_legs(feet)
	for flame in _flames:
		flame.visible = k > 0.8
		flame.scale = Vector3(1, 1, 2.4)


# --- every frame ---

func show_at(delta: float, body: HeroBody) -> void:
	super(delta, body)
	shape = move_toward(shape, 1.0 if body.machine else 0.0, delta / CHANGE)
	_shot = maxf(0.0, _shot - delta * 1.6)
	_sink = maxf(0.0, _sink - delta * 1.5)
	_turbo = lerpf(_turbo, 1.0 if body.hold and body.machine else 0.0, 1.0 - exp(-6.0 * delta))
	var fast := body.fast()
	var up := Vector3.UP
	var roll := 0.0
	var ahead := body.front()
	var middle := body.at + Vector3(0, HIGH, 0)
	match body.state:
		"wall":
			up = body.wall
			ahead = body.speed.normalized() if fast > 2.0 else _ahead.slide(up).normalized()
			if ahead.length() < 0.5:
				ahead = Vector3.UP
			middle = body.at + Vector3(0, 1.2, 0) + up * (HIGH - body.wide())
		"fly":
			if fast > 8.0:
				ahead = body.front().slerp(body.speed.normalized(), 0.85) if body.front().dot(body.speed) > 0.0 else body.front()
			roll = body.lean * 1.15 * clampf(fast / 20.0, 0.2, 1.0)
			middle += Vector3(0, 0.08 * sin(_time * 2.2), 0)
		"air":
			ahead = (body.front() * 18.0 + Vector3(0, body.speed.y * 0.5, 0)).normalized()
		_:
			roll = body.lean * 0.12
			middle.y += 0.05 * sin(_time * 2.0) + 0.05 * sin(_time * 31.0) * clampf(fast / 20.0, 0.0, 1.0)
	if _fresh:
		_up = up
		_ahead = ahead
	_up = _up.slerp(up, 1.0 - exp(-10.0 * delta)) if _up.dot(up) > -0.98 else (_up + ahead * 0.1).normalized()
	_ahead = _ahead.slerp(ahead, 1.0 - exp(-(9.0 if body.machine else 12.0) * delta)) if _ahead.dot(ahead) > -0.98 else (_ahead + up.cross(ahead) * 0.3).normalized()
	_roll = lerpf(_roll, roll, 1.0 - exp(-7.0 * delta))
	_twirl = maxf(0.0, _twirl - delta * 11.0)
	var z := _ahead.normalized()
	var x := _up.cross(z)
	x = x.normalized() if x.length() > 0.05 else global_basis.x.normalized()
	var turned := Basis(x, z.cross(x), z).orthonormalized()
	global_transform = Transform3D(turned * Basis(Vector3.BACK, _roll + _twirl), middle - up * (0.55 * sin(_sink * PI)))
	_hover = (1.0 - smoothstep(5.0, 20.0, fast)) * smoothstep(0.7, 1.0, shape)  # standing in the air it blows down
	fold()
	_blades(delta)
	_walk(delta, body, turned, middle)
	for k in 2:
		var flame := _flames[k]
		flame.visible = shape > 0.55
		flame.scale = Vector3.ONE * (1.0 + 0.3 * _turbo)
		flame.scale.z = (0.9 + fast * 0.025 + 1.9 * _turbo) * (1.0 + 0.16 * sin(_time * 47.0 + k * 2.0)) * smoothstep(0.55, 1.0, shape)
	_fresh = false


func _walk(delta: float, body: HeroBody, turned: Basis, middle: Vector3) -> void:
	var local: Array[Vector3] = []
	var flying := body.in_air() and body.state != "wall"
	var moved := middle - _last if _last != Vector3.INF and _last.distance_to(middle) < 8.0 else Vector3.ZERO
	_last = middle
	var speed := moved / maxf(delta, 0.001)
	var fast := speed.length()
	var long := clampf(0.9 + fast * 0.07, 0.9, 2.3)  # how far a foot may stay behind
	var quick := clampf(0.20 - fast * 0.005, 0.085, 0.20)
	for n in 8:
		var place := _standing(n)
		if flying or _fresh:
			# hanging: knees up, feet swinging behind
			if flying:
				place = Vector3(place.x * 0.78, place.y - 0.35 - 0.12 * sin(_time * 7.0 + n * 1.3), place.z * 0.85 - 0.5)
			var goal := middle + turned * place
			_feet[n] = goal if _fresh else (_feet[n] + moved).lerp(goal, 1.0 - exp(-12.0 * delta))
			_steps[n] = 1.0
			local.append(global_transform.affine_inverse() * _feet[n])
			continue
		var want := _surface(body, middle + turned * place + speed * quick * 0.9 + speed.limit_length(1.0) * long * 0.45)
		if _steps[n] >= 1.0:
			var group := (n / 2 + n % 2) % 2
			var busy := false
			for k in 8:
				if (k / 2 + k % 2) % 2 != group and _steps[k] < 0.75:
					busy = true
			if _feet[n].distance_to(want) > (long if fast > 1.0 else 0.35) and not busy or _feet[n].distance_to(want) > long * 2.2:
				_from[n] = _feet[n]
				_steps[n] = 0.0
		if _steps[n] < 1.0:
			_steps[n] = minf(1.0, _steps[n] + delta / quick)
			var t := _steps[n]
			_feet[n] = _from[n].lerp(want, t) + _up * sin(PI * t) * 0.75
		local.append(global_transform.affine_inverse() * _feet[n])
	_bend_legs(local)


## The place on the street, the roof or the wall under a foot.
func _surface(body: HeroBody, at: Vector3) -> Vector3:
	if body.state == "wall":
		var hit := body.city.ray(at + body.wall * 1.6, at - body.wall * 2.6)
		return (at + body.wall * 1.6).lerp(at - body.wall * 2.6, float(hit[0])) if hit else at
	var y := maxf(body.city.ground(at.x, at.z, at.y + 1.8), HeroCity.SEA)
	return Vector3(at.x, y, at.z) if absf(y - at.y) < 2.2 else at
