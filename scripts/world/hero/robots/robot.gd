class_name HeroRobot
extends Node3D
## The picture of a robot of the heroes: one machine whose parts fold from an animal (shape 0) into a vehicle (shape 1). What a robot is made of and how it folds
## is said in robots/<id>.gd; the rules are in hero_body.gd (robot, machine).

## A sound it makes by itself.
signal noise(clip: String)
## A foot of the great one has come down.
@warning_ignore("unused_signal")
signal trod(at: Vector3)

## Seconds from one shape to the other.
const CHANGE := 0.85

static var _metal: StandardMaterial3D

var shape := 0.0
var _parts: Dictionary[String, Node3D] = {}
var _rest: Dictionary[String, Vector3] = {}
var _time := 0.0
## How it stands: what is up and ahead for it, and how it leans.
var _up := Vector3.UP
var _ahead := Vector3.BACK
var _roll := 0.0
var _pitch := 0.0
var _fresh := true


static func make(id: String) -> HeroRobot:
	var out := (load("res://scripts/world/hero/robots/%s.gd" % id) as GDScript).new() as HeroRobot
	out.build()
	return out


static func metal() -> StandardMaterial3D:
	if _metal == null:
		_metal = StandardMaterial3D.new()
		_metal.vertex_color_use_as_albedo = true
		_metal.metallic = 0.05
		_metal.metallic_specular = 0.6
		_metal.roughness = 0.38
	return _metal


func build() -> void:
	pass


## Takes the parts of a model; above = {part: the part it hangs on}.
func _take(id: String, above: Dictionary) -> void:
	var model := CityKit.make(id)
	for part: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
		_parts[str(part.name)] = part
		_rest[str(part.name)] = part.position
		_shine(part)
	for name in _parts:
		var part := _parts[name]
		part.get_parent().remove_child(part)
		part.owner = null
	for name in _parts:
		if above.has(name):
			_parts[above[name]].add_child(_parts[name])
		else:
			add_child(_parts[name])
	for name: String in above:  # from now on the places count from the part it hangs on
		_parts[name].set_meta("from", _rest[above[name]])
	for name: String in above:
		_rest[name] -= _parts[name].get_meta("from")
	for name in _parts:
		_parts[name].position = _rest[name]
	model.queue_free()


func _shine(part: MeshInstance3D) -> void:
	for i in part.mesh.get_surface_count():
		var look := part.mesh.surface_get_material(i) as StandardMaterial3D
		if look and look.resource_name != "paint_glow":
			part.mesh.surface_set_material(i, metal())


## One more piece of a model that comes several times.
func _piece(model: String, name: String, shadow := true) -> MeshInstance3D:
	var part := MeshInstance3D.new()
	part.mesh = CityKit.mesh(model, name)
	_shine(part)
	if not shadow:
		part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(part)
	return part


## How far a part is on its way: it starts at a and is there at b.
func _k(a: float, b: float) -> float:
	return smoothstep(a, b, shape)


## Puts a part k of the way from the animal (moved, turned) to its place in the vehicle.
func _fold(name: String, k: float, moved: Vector3, turned: Vector3, size := 1.0) -> void:
	_parts[name].transform = Transform3D(Basis.from_euler(turned * (1.0 - k)).scaled_local(Vector3.ONE * lerpf(size, 1.0, k)), _rest[name] + moved * (1.0 - k))


## The same with a place of its own in the axes of the robot; bow = a way round on the way.
func _place(name: String, k: float, at: Vector3, turned: Vector3, size := 1.0, bow := Vector3.ZERO) -> void:
	_parts[name].transform = Transform3D(Basis.from_euler(turned * (1.0 - k)).scaled_local(Vector3.ONE * lerpf(size, 1.0, k)), at.lerp(_rest[name], k) + bow * sin(PI * k))


## k of the way from a place of the animal to the place in the tank.
func _blend(name: String, k: float, from: Transform3D, size: float, bow := Vector3.ZERO, at := Vector3.INF, small := 1.0) -> void:
	var to := _rest[name] if at == Vector3.INF else at
	var turned := Basis(from.basis.get_rotation_quaternion().slerp(Quaternion.IDENTITY, k))
	_parts[name].transform = Transform3D(turned.scaled_local(Vector3.ONE * lerpf(size, small, k)), from.origin.lerp(to, k) + bow * sin(PI * k))


static func _at(x: float, y: float, z: float, a := 0.0, b := 0.0, c := 0.0) -> Transform3D:
	return Transform3D(Basis.from_euler(Vector3(a, b, c)), Vector3(x, y, z))


## As it looks when nobody sits in it; hanging = in the air.
func pose(k: float, _hanging := false) -> void:
	shape = k


## It has been put somewhere else: nothing trails behind.
func fresh() -> void:
	pass


func show_at(delta: float, _body: HeroBody) -> void:
	_time += delta


## It comes down hard.
func land(_hard: float) -> void:
	pass


## A roll in the air, if it can.
func twirl() -> void:
	pass


## It snaps.
func bite() -> void:
	pass


## It bellows, it has hit the ground, it stamps on it.
func roar() -> void:
	pass


func slam() -> void:
	pass


func stamp() -> void:
	pass


## In which shape it goes home.
func leaves_as() -> float:
	return 1.0


## Somebody fires from it.
func fire() -> void:
	pass


## Where the pilot sits and where a passenger sits (in the axes of the robot), and how big the pilot is there; Vector3.INF = not to be seen.
func pilot() -> Vector3:
	return Vector3.INF


func passenger() -> Vector3:
	return Vector3(0, 1, 0)


# --- for those with legs ---

## Turns softly to where it ought to stand.
func _stand(delta: float, up: Vector3, ahead: Vector3, roll: float, pitch: float, quick: float) -> Basis:
	if _fresh:
		_up = up
		_ahead = ahead
	_up = _up.lerp(up, 1.0 - exp(-11.0 * delta)).normalized() if _up.dot(up) > -0.98 else (_up + ahead * 0.1).normalized()
	_ahead = _ahead.lerp(ahead, 1.0 - exp(-quick * delta)).normalized() if _ahead.dot(ahead) > -0.98 else (_ahead + up.cross(ahead) * 0.3).normalized()
	_roll = lerpf(_roll, roll, 1.0 - exp(-7.0 * delta))
	_pitch = lerpf(_pitch, pitch, 1.0 - exp(-8.0 * delta))
	var z := _ahead.normalized()
	var x := _up.cross(z)
	x = x.normalized() if x.length() > 0.05 else global_basis.x.normalized()
	return Basis(x, z.cross(x), z).orthonormalized()


static func _along(way: Vector3, up: Vector3, thick := 1.0) -> Basis:
	if absf(way.dot(up)) > 0.98:
		up = Vector3.UP if absf(way.y) < 0.9 else Vector3.BACK
	var side := up.cross(way).normalized()
	return Basis(side * thick, way.cross(side) * thick, way)


## A limb of two pieces from a to c; bow = where its joint goes. Gives the joint.
static func _bend(a: Vector3, c: Vector3, la: float, lb: float, bow: Vector3) -> Vector3:
	var way := c - a
	var far := clampf(way.length(), absf(la - lb) + 0.05, la + lb - 0.02)
	var along := way.normalized()
	var x := (la * la - lb * lb + far * far) / (2.0 * far)
	return a + along * x + bow.slide(along).normalized() * sqrt(maxf(0.0, la * la - x * x))


## How far one run of all four takes it.
func _stride(fast: float) -> float:
	return lerpf(2.6, 7.6, smoothstep(3.0, 26.0, fast))


## Where a hand or a foot is on its round: x = ahead of its place, y = how high.
func _round(part: float, fast: float) -> Vector2:
	var t := fposmod(part, 1.0)
	var duty := lerpf(0.62, 0.34, smoothstep(3.0, 26.0, fast))  # how long it stays on the ground
	var reach := _stride(fast) * duty / 2.0
	if t < duty:
		return Vector2(lerpf(reach, -reach, t / duty), 0.0)
	var u := (t - duty) / (1.0 - duty)
	return Vector2(lerpf(-reach, reach, smoothstep(0.0, 1.0, u)), sin(PI * u))
