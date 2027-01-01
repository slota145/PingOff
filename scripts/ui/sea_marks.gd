class_name SeaMarks
extends Control
## Little round pictures over treasures, ships and piers; the chosen one also shows the way when it is out of sight. Also how much snow lies on whom.

## [{kind, at: Vector3, chosen}]
var marks: Array[Dictionary] = []
var camera: Camera3D
## [{at: Vector3, part: 0..1, mine}]
var bars: Array[Dictionary] = []
var _time := 0.0
var _art: Dictionary[String, Texture2D] = {}

const PICTURES: Dictionary[String, String] = {"treasure": "treasure", "bottle": "chest", "rescue": "rescue", "parcel": "parcel", "pier": "pier", "ship": "rival", "whale": "whale", "dig": "shovel", "help": "steps", "play": "star",
	"ships": "ship_galleon", "aboard": "ship", "below": "below", "ladder": "ladder", "globe": "globe", "map": "map", "bed": "bed", "soup": "soup", "hammock": "hammock", "music": "music", "dice": "dice",
	"barrel": "barrel", "chest": "chest", "storm": "storm", "kraken": "kraken", "whirl": "whirl", "dolphins": "dolphin", "rainbow": "rainbow", "friend": "shake"}


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)


static func picture(kind: String) -> Texture2D:
	return load("res://assets/ui/sea_%s.png" % PICTURES.get(kind, "star"))


func _process(delta: float) -> void:
	_time += delta
	queue_redraw()


func _draw() -> void:
	if not is_instance_valid(camera):
		return
	var middle := size / 2.0
	for mark in marks:
		if not _art.has(mark.kind):
			_art[mark.kind] = load("res://assets/ui/%s.png" % mark.file) if mark.has("file") else picture(mark.kind)
		var behind := camera.is_position_behind(mark.at)
		var there := camera.unproject_position(mark.at)
		if behind:
			there = middle + (middle - there).normalized() * 3000.0
			there.y = maxf(there.y, middle.y)
		var seen := not behind and there.x > 30 and there.y > 30 and there.x < size.x - 30 and there.y < size.y - 30
		if not seen and not mark.chosen and not mark.has("edge"):
			continue
		var r := 40.0 if mark.chosen else 27.0
		var way := (there - middle).normalized()
		if not seen:
			var room := middle - Vector2(110, 120)
			there = middle + way * minf(room.x / maxf(absf(way.x), 0.001), room.y / maxf(absf(way.y), 0.001))
			there.y = minf(there.y, size.y * 0.50)  # over the thumbs
			if there.x < 170.0:  # under the medal
				there.y = maxf(there.y, minf(300.0, size.y * 0.50))
		there.y += 6.0 * sin(_time * 3.0)
		if mark.has("edge") and not mark.chosen:  # a surprise shows from everywhere where it is
			r = 34.0
			draw_circle(there, r + 5.0, Color("#8fe6ff"), true, -1.0, true)
			if not seen:
				var side := way.orthogonal()
				draw_colored_polygon(PackedVector2Array([there + way * (r + 28.0), there + way * (r + 2.0) + side * 17.0, there + way * (r + 2.0) - side * 17.0]), Color("#8fe6ff"))
		if mark.chosen:
			draw_circle(there, r + 8.0, Color("#ffd23c"), true, -1.0, true)
			var point := way if not seen else Vector2.DOWN
			var side := point.orthogonal()
			draw_colored_polygon(PackedVector2Array([there + point * (r + 36.0), there + point * (r + 4.0) + side * 22.0, there + point * (r + 4.0) - side * 22.0]), Color("#ffd23c"))
		if mark.has("file"):
			draw_circle(there, r + 2.0, Color.WHITE, true, -1.0, true)
		draw_texture_rect(_art[mark.kind], Rect2(there - Vector2.ONE * r, Vector2.ONE * r * 2.0), false, Color(1, 1, 1, 1.0 if mark.chosen else 0.92))
		if mark.has("all"):  # how many are found already
			for i: int in mark.all:
				var dot := there + Vector2((i - (mark.all - 1) * 0.5) * 30.0, -r - 24.0)
				draw_circle(dot, 13.0, Color.WHITE, true, -1.0, true)
				draw_circle(dot, 9.0, Color("#3fc45a") if i < mark.have else Color("#b9cfe0"), true, -1.0, true)
	for bar in bars:
		if camera.is_position_behind(bar.at):
			continue
		var there := camera.unproject_position(bar.at)
		there = there.clamp(Vector2(130, 130), size - Vector2(130, 60))
		var box := Rect2(there - Vector2(88, 15), Vector2(176, 30))
		var frame := StyleBoxFlat.new()
		frame.bg_color = Color("#2f6fae") if bar.mine else Color("#a2453a")
		frame.border_color = Color.WHITE
		frame.set_border_width_all(4)
		frame.set_corner_radius_all(15)
		draw_style_box(frame, box)
		if bar.part > 0.02:
			var snow := StyleBoxFlat.new()
			snow.bg_color = Color("#f4fbff")
			snow.set_corner_radius_all(10)
			draw_style_box(snow, Rect2(box.position + Vector2(6, 6), Vector2(maxf(20.0, (box.size.x - 12) * float(bar.part)), 18)))
		for i in 3:  # a flake at its end
			var way := Vector2.from_angle(PI * i / 3.0) * 19.0
			draw_line(box.position + Vector2(-6, 15) - way, box.position + Vector2(-6, 15) + way, Color.WHITE, 6.0, true)
