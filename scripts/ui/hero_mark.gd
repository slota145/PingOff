class_name HeroMark
extends Control
## A round picture over a place in the city; out of sight it waits at the edge of the screen with an arrow.

var art: Texture2D
var color := Color("#ffc928")
var wide := 36.0
var _way := Vector2.ZERO
var _time := 0.0


func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	hide()


## to = where it is (INF: nothing); edge = also shown when it is out of sight.
func point(camera: Camera3D, to: Vector3, view: Vector2, edge: bool) -> void:
	visible = to != Vector3.INF
	if not visible:
		return
	var local := camera.global_transform.affine_inverse() * to
	var at := Vector2.ZERO
	var inner := Rect2(Vector2(80, 310), view - Vector2(240, 580))
	var seen := local.z < -1.0
	if seen:
		at = camera.unproject_position(to)
		seen = inner.grow(70.0).has_point(at)
	if not seen and not edge:
		hide()
		return
	var far := camera.global_position.distance_to(to)
	if seen:
		_way = Vector2.DOWN
	else:
		var way := Vector2(local.x, -local.y * 0.6)
		if local.z > 0.0:
			way.y = absf(way.y) * 0.3
		way = way.normalized() if way.length() > 0.01 else Vector2.RIGHT
		var half := inner.size / 2.0
		at = inner.get_center() + way * minf(half.x / maxf(absf(way.x), 0.001), half.y / maxf(absf(way.y), 0.001))
		_way = way
	if at.x > view.x - 480.0 and at.y > view.y - 410.0:  # not under the buttons
		at.y = view.y - 410.0
	if at.x > view.x - 270.0 and at.y > view.y - 466.0:  # nor under the robot
		at.y = view.y - 466.0
	if at.x < 250.0 and at.y < 425.0:  # nor under the counters
		at.y = 425.0
	position = at if seen else position.lerp(at, 0.25)
	modulate.a = 0.95 if far > 17.0 else 0.0
	_time += 1.0 / 60.0
	queue_redraw()


## Two marks never lie on each other.
func keep_off(other: HeroMark) -> void:
	if visible and other.visible and position.distance_to(other.position) < 96.0:
		var below := position.y >= other.position.y and other.position.y + 98.0 < get_viewport_rect().size.y - 230.0
		position.y = other.position.y + (98.0 if below or other.position.y < 340.0 else -98.0)


func _draw() -> void:
	var r := wide * (1.0 + 0.06 * sin(_time * 6.0))
	var tip := _way * (r + 22.0)
	var side := _way.orthogonal() * 17.0
	draw_colored_polygon(PackedVector2Array([tip, _way * (r - 2.0) + side, _way * (r - 2.0) - side]), color)
	draw_circle(Vector2.ZERO, r + 5.0, color, true, -1.0, true)
	if art:
		draw_texture_rect(art, Rect2(Vector2(-r, -r), Vector2(r, r) * 2.0), false)
