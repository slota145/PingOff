class_name IceBox
extends StyleBox
## Paints the icy frames, buttons and bars from assets/ui/ice.png (tools/ui/make_ui.py) in any size: snow, icicles and corners are never stretched.
## Everybody takes them from Ice.

## Parts of the picture: name -> Rect2.
static var _places: Dictionary[String, Rect2] = {}
static var _sheet: Texture2D

## Frames with snow: how wide the corners are, where the snow lies (its left end and the top of the frame in its picture), the piece of snow
## that repeats in the middle, how thick the rim is, how round it is inside, and how far the snow sticks out (left, top).
const FRAMES: Dictionary[String, Dictionary] = {
	"window": {"corner": 92.0, "snow": Vector2(20, 33), "wave": Vector2(156, 283), "rim": 33.0, "round": 48.0, "out": Vector2(9, 21)},
	"card": {"corner": 72.0, "snow": Vector2(14, 27), "wave": Vector2(97, 165), "rim": 20.0, "round": 37.0, "out": Vector2(6, 18)},
}
## Wide things: the left end, the right end.
const WIDE: Dictionary[String, Vector2] = {
	"orange": Vector2(208, 122), "blue": Vector2(208, 122), "plate": Vector2(208, 122), "ribbon": Vector2(262, 196), "trough": Vector2(246, 60),
}

## "window", "card", "orange", "blue", "plate", "ribbon", "trough" or "gold" (what fills the trough).
var kind := "card"
## Frames: how big the rim is compared with the author's picture. Wide things are as big as their height.
var size := 0.55
var fill := Color("#fffaf0")
## Instead of the orange line inside the rim.
var line := Color.TRANSPARENT
var snow := true
var glow := false
var frost := false
var tint := Color.WHITE
## Shown under the rim and the snow.
var picture: Texture2D
var picture_tint := Color.WHITE
var _flat: StyleBoxFlat


static func make(kind_: String, size_ := 0.55) -> IceBox:
	var box := IceBox.new()
	box.kind = kind_
	box.size = size_
	return box


static func _part(what: String) -> Rect2:
	if _places.is_empty():
		_sheet = load("res://assets/ui/ice.png")
		var list: Dictionary = (load("res://assets/ui/ice.json") as JSON).data
		for name_: String in list:
			_places[name_] = Rect2(list[name_][0], list[name_][1], list[name_][2], list[name_][3])
	return _places[what]


## The place inside the rim, without the snow that sticks out.
func inside(rect: Rect2) -> Rect2:
	var frame := FRAMES[kind]
	return _body(rect).grow(-float(frame.rim) * size)


func _body(rect: Rect2) -> Rect2:
	var out: Vector2 = Vector2(FRAMES[kind].out) * size
	return Rect2(rect.position + out, rect.size - Vector2(out.x * 2.0, out.y))


func _draw(item: RID, rect: Rect2) -> void:
	if rect.size.x < 4.0 or rect.size.y < 4.0:
		return
	if kind == "gold":
		_draw_gold(item, rect)
	elif WIDE.has(kind):
		var part := _part(kind)
		_strip(item, part, rect, WIDE[kind].x, WIDE[kind].y)
	else:
		_draw_frame(item, rect)


func _draw_frame(item: RID, rect: Rect2) -> void:
	var frame := FRAMES[kind]
	var body := _body(rect)
	if glow:
		var light := _part("glow")
		_nine(item, light, body.grow(28.0 * size), 104.0, size)
	var hole := body.grow(-float(frame.rim) * size)
	RenderingServer.canvas_item_add_rect(item, hole.grow(-1.0), fill)
	if picture:
		var from := Vector2(picture.get_size())
		var wide := minf(from.x, from.y * hole.size.x / hole.size.y)  # it covers the hole
		var part := Vector2(wide, wide * hole.size.y / hole.size.x)
		RenderingServer.canvas_item_add_texture_rect_region(item, hole, picture.get_rid(), Rect2((from - part) / 2.0, part), picture_tint)
	if frost:
		var ice := _part("frost")
		RenderingServer.canvas_item_add_rect(item, hole.grow(-1.0), Color(0.62, 0.76, 0.88, 0.45))
		_nine(item, ice, hole.grow(4.0 * size), 66.0, size)
	_nine(item, _part(kind), body, frame.corner, size)
	if line.a > 0.0:
		if _flat == null:
			_flat = StyleBoxFlat.new()
			_flat.draw_center = false
		_flat.border_color = line
		_flat.set_border_width_all(maxi(3, roundi(10.0 * size)))
		_flat.set_corner_radius_all(int(float(frame.round) * size))
		_flat.draw(item, hole)
	if snow:
		var at: Vector2 = frame.snow
		var white := _part(kind + "_snow")
		var wave: Vector2 = frame.wave
		_waves(item, white, Rect2(body.position - at * size, Vector2(body.size.x + (white.size.x - _part(kind).size.x) * size, white.size.y * size)), wave.x, wave.y)


## Corners as they are, the rest gets longer.
func _nine(item: RID, part: Rect2, rect: Rect2, corner: float, scale: float) -> void:
	var c := minf(corner * scale, minf(rect.size.x, rect.size.y) / 2.0)
	var to_x := [rect.position.x, rect.position.x + c, rect.end.x - c, rect.end.x]
	var to_y := [rect.position.y, rect.position.y + c, rect.end.y - c, rect.end.y]
	var from_x := [part.position.x, part.position.x + corner, part.end.x - corner, part.end.x]
	var from_y := [part.position.y, part.position.y + corner, part.end.y - corner, part.end.y]
	for y in 3:
		for x in 3:
			_piece(item, Rect2(to_x[x], to_y[y], to_x[x + 1] - to_x[x], to_y[y + 1] - to_y[y]),
				Rect2(from_x[x], from_y[y], from_x[x + 1] - from_x[x], from_y[y + 1] - from_y[y]))


## The snow: both ends, and between them the same wave there and back as often as it fits.
func _waves(item: RID, part: Rect2, rect: Rect2, from: float, to: float) -> void:
	var left := from * size
	var right := (part.size.x - to) * size
	var middle := rect.size.x - left - right
	var count := maxi(1, roundi((middle / ((to - from) * size) - 1.0) / 2.0) * 2 + 1)
	var step := middle / count
	_piece(item, Rect2(rect.position, Vector2(left, rect.size.y)), Rect2(part.position, Vector2(from, part.size.y)))
	for i in count:
		var to_rect := Rect2(rect.position.x + left + step * i, rect.position.y, step, rect.size.y)
		if i % 2 == 1:
			to_rect.size.x = -step  # turned over
		_piece(item, to_rect, Rect2(part.position + Vector2(from, 0), Vector2(to - from, part.size.y)))
	_piece(item, Rect2(rect.end.x - right, rect.position.y, right, rect.size.y), Rect2(part.position + Vector2(to, 0), Vector2(part.size.x - to, part.size.y)))


## A wide thing: both ends as they are, the middle gets longer.
func _strip(item: RID, part: Rect2, rect: Rect2, left: float, right: float) -> void:
	var scale := rect.size.y / part.size.y
	var across := minf(scale, rect.size.x / (left + right + 6.0))
	_piece(item, Rect2(rect.position, Vector2(left * across, rect.size.y)), Rect2(part.position, Vector2(left, part.size.y)))
	_piece(item, Rect2(rect.position.x + left * across, rect.position.y, rect.size.x - (left + right) * across, rect.size.y),
		Rect2(part.position + Vector2(left, 0), Vector2(part.size.x - left - right, part.size.y)))
	_piece(item, Rect2(rect.end.x - right * across, rect.position.y, right * across, rect.size.y), Rect2(part.position + Vector2(part.size.x - right, 0), Vector2(right, part.size.y)))


## What fills the trough lies inside of it.
func _draw_gold(item: RID, rect: Rect2) -> void:
	var part := _part("gold")
	var slot := Rect2(rect.position + rect.size.y * Vector2(0.20, 0.32), Vector2(rect.size.x - rect.size.y * 0.40, rect.size.y * 0.50))
	if slot.size.x < 2.0:
		return
	var end := minf(slot.size.y / part.size.y * 40.0, slot.size.x / 2.0)
	_piece(item, Rect2(slot.position, Vector2(end, slot.size.y)), Rect2(part.position, Vector2(40, part.size.y)))
	_piece(item, Rect2(slot.position.x + end, slot.position.y, slot.size.x - end * 2.0, slot.size.y), Rect2(part.position + Vector2(40, 0), Vector2(part.size.x - 40.0, part.size.y)))
	_piece(item, Rect2(slot.end.x - end, slot.position.y, -end, slot.size.y), Rect2(part.position, Vector2(40, part.size.y)))


func _piece(item: RID, rect: Rect2, from: Rect2) -> void:
	if absf(rect.size.x) > 0.01 and rect.size.y > 0.01:
		RenderingServer.canvas_item_add_texture_rect_region(item, rect, _sheet.get_rid(), from, tint)
