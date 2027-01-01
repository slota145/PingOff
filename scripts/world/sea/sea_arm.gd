class_name SeaArm
extends Node3D
## One arm of the Kraken: it can take any pose, slap and bow. The bending is done in assets/shaders/sea_arm.gdshader with the same numbers as in tip().

const SPAN := 17.0
## lean, bend, curl, how deep its foot is under the water, sway
const POSES: Dictionary[String, Array] = {
	"rest": [1.25, -2.1, 3.1, 1.2, 0.22],
	"wave": [0.15, -0.35, 1.6, 2.0, 0.5],
	"ready": [-0.42, -0.1, 1.5, 1.0, 0.12],
	"flat": [1.50, 0.10, -0.15, -0.4, 0.05],
	"limp": [1.35, 0.15, 0.9, 1.4, 0.05],
	"gone": [0.9, -0.6, 2.0, 16.0, 0.1],
	"hold": [-0.10, 0.35, 1.9, 0.5, 0.06],
	"up": [0.10, -0.30, 1.5, 1.5, 0.30],
	"bow": [0.62, 0.45, 0.35, 1.5, 0.0],
}

var look: ShaderMaterial
var size := 1.0
var snow := 0.0
var flash := 0.0
## Now, as in POSES.
var now: Array[float] = [0.9, -0.6, 2.0, 16.0, 0.1]
var _beat := randf() * TAU


func _init(size_ := 1.0) -> void:
	size = size_
	var model := SeaKit.model("kraken_arm")
	look = ShaderMaterial.new()
	look.shader = load("res://assets/shaders/sea_arm.gdshader")
	for part: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false) + ([model] if model is MeshInstance3D else []):
		part.material_override = look
		part.custom_aabb = AABB(Vector3(-18, -18, -18), Vector3(36, 36, 36))
	add_child(model)
	scale = Vector3.ONE * size


## On the way to a pose; quick = how much of the way in a second.
func go(delta: float, pose: String, quick := 5.0) -> void:
	var to: Array = POSES[pose]
	var k := 1.0 - exp(-quick * delta)
	for i in 5:
		now[i] = lerpf(now[i], to[i], k)
	_beat += delta * 2.4
	flash = maxf(0.0, flash - delta * 4.0)
	_show()


func set_pose(pose: String) -> void:
	now.assign(POSES[pose])
	_show()


func _show() -> void:
	look.set_shader_parameter("lean", now[0])
	look.set_shader_parameter("bend", now[1])
	look.set_shader_parameter("curl", now[2])
	look.set_shader_parameter("sway", now[4])
	look.set_shader_parameter("beat", _beat)
	look.set_shader_parameter("snow", snow)
	look.set_shader_parameter("flash", flash)
	visible = now[3] < 15.0


## On the water there, its front to an angle.
func stand(at: Vector2, yaw: float, clock: float) -> void:
	position = Vector3(at.x, SeaWaves.height(at, clock) - now[3] * size, at.y)
	rotation = Vector3(0, yaw, 0)
	scale = Vector3.ONE * size


## A point of the arm in the world, t = 0..1 of its length.
func point(t: float) -> Vector3:
	var p := Vector3.ZERO
	for i in 8:
		var q := (i + 0.5) * t / 8.0
		var a := now[0] + now[1] * q + now[2] * q * q * q * q
		p += Vector3(0, cos(a), sin(a)) * SPAN * t / 8.0
	return position + Basis(Vector3.UP, rotation.y) * p * size


# --- an arm that comes when it is called ---

var _age := -1.0
var _slammed := false


## Comes up, falls after so many seconds and goes away again.
static func call_to(parent: Node, at: Vector2, yaw: float, world: SeaWorld) -> SeaArm:
	var arm := SeaArm.new(1.15)
	parent.add_child(arm)
	arm._age = 0.0
	arm.set_meta("world", world)
	arm.set_pose("gone")
	arm.stand(at, yaw, world.clock)
	return arm


func _process(delta: float) -> void:
	if _age < 0.0:
		return
	_age += delta
	var world: SeaWorld = get_meta("world")
	if _age < SeaAmmo.CALL - 0.2:
		go(delta, "ready", 7.0)
	elif _age < SeaAmmo.CALL + 1.0:
		go(delta, "flat", 19.0)
	else:
		go(delta, "gone", 3.0)
		if _age > SeaAmmo.CALL + 2.8:
			queue_free()
	stand(Vector2(position.x, position.z), rotation.y, world.clock)
