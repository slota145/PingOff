class_name BattleMarks
extends Control
## Over the heads of the penguins: hearts on a plate in the colour of the team, and how many fish they carry. The player also sees its snowballs.

const HEART := preload("res://assets/ui/battle_heart.png")
const FISH := preload("res://assets/ui/battle_fish.png")
const STAR := preload("res://assets/ui/battle_star.png")

const CROWN := preload("res://assets/ui/battle_crown.png")
const PLATE: Array[Color] = [Color(0.10, 0.36, 0.78, 0.85), Color(0.86, 0.38, 0.06, 0.85), Color(0.78, 0.12, 0.14, 0.85)]

var camera: Camera3D
var actors: Array[BattleActor] = []
## On the big maps: who wears the crown, and arrows at the edge of the screen to the friends and, when nobody else is in sight, to the nearest rival.
var battle: BattleRound
var _alone := 0.0
## In the storm: 0..1, snow comes in from the edges.
var storm := 0.0
## The own safe has just been hit: seconds an arrow points at it.
var alarm := 0.0
var _frost: GradientTexture2D
var _font: Font = load("res://ui/fonts/baloo2_800.ttf")
var _plates: Array[StyleBoxFlat] = []


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	for color in PLATE:
		var plate := StyleBoxFlat.new()
		plate.bg_color = color
		plate.set_corner_radius_all(14)
		_plates.append(plate)


func _process(delta: float) -> void:
	_alone += delta
	alarm = maxf(0.0, alarm - delta)
	if visible:
		queue_redraw()


func _draw() -> void:
	for actor in actors:
		if not is_instance_valid(actor) or not actor.visible:
			continue
		var who := actor.fighter
		var at := camera.unproject_position(actor.position + Vector3(0, (2.2 if actor.is_player else 1.95) + (actor.penguin.position.y if who.leap > 0.0 else 0.0), 0))
		var big := 27.0 if actor.is_player else 22.0
		var wide := who.hearts * (big + 1.0) + 12.0
		if who.playing():
			_plates[who.side()].draw(get_canvas_item(), Rect2(at - Vector2(wide / 2.0, big / 2.0 + 4.0), Vector2(wide, big + 7.0)))
			var left := who.health / who.most * who.hearts
			for i in who.hearts:
				var box := Rect2(at + Vector2((i - who.hearts / 2.0) * (big + 1.0) + 0.5, -big / 2.0), Vector2(big, big * 0.86))
				draw_texture_rect(HEART, box, false, Color(0.05, 0.12, 0.30, 0.55))
				var full := clampf(left - i, 0.0, 1.0)
				if full > 0.0:
					var picture := HEART.get_size()
					draw_texture_rect_region(HEART, Rect2(box.position, Vector2(box.size.x * full, box.size.y)), Rect2(Vector2.ZERO, Vector2(picture.x * full, picture.y)))
			if actor.is_player:
				for i in 3:
					var dot := at + Vector2((i - 1) * 22.0, big / 2.0 + 13.0)
					draw_circle(dot, 7.5, Color(0.08, 0.25, 0.5, 0.75), true, -1.0, true)
					draw_circle(dot, 5.5 * clampf(who.ammo - i, 0.0, 1.0), Color.WHITE, true, -1.0, true)
		if battle and battle.crown == who:
			var tall := big * 1.7 + 2.0 * sin(Time.get_ticks_msec() * 0.006)
			draw_texture_rect(CROWN, Rect2(at - Vector2(tall * 0.6, big / 2.0 + 4.0 + tall), Vector2(tall * 1.2, tall)), false)
		if who.power > 0 and who.playing():  # stars from crates
			var box := Rect2(at + Vector2(wide / 2.0 - 4.0, -big), Vector2(big, big) * 2.0)
			draw_texture_rect(STAR, box, false)
			var count := str(who.power)
			var middle := box.get_center() - Vector2(_font.get_string_size(count, HORIZONTAL_ALIGNMENT_LEFT, -1, 27).x / 2.0, -10.0)
			draw_string_outline(_font, middle, count, HORIZONTAL_ALIGNMENT_LEFT, -1, 27, 9, Color("#26486b"))
			draw_string(_font, middle, count, HORIZONTAL_ALIGNMENT_LEFT, -1, 27)
		if who.fish > 0:
			var box := Rect2(at + Vector2(-34, -big / 2.0 - 36.0), Vector2(38, 29))
			draw_texture_rect(FISH, box, false)
			var text := str(who.fish)
			draw_string_outline(_font, box.position + Vector2(40, 27), text, HORIZONTAL_ALIGNMENT_LEFT, -1, 32, 10, Color("#26486b"))
			draw_string(_font, box.position + Vector2(40, 27), text, HORIZONTAL_ALIGNMENT_LEFT, -1, 32)
	if battle and battle.heist and not battle.fighters.is_empty():
		_safes()
	if battle and battle.together > 0 and not battle.fighters.is_empty():
		_point()


## A bar over each safe. An arrow at the edge shows where the other safe is, or the own one while somebody throws at it.
func _safes() -> void:
	var screen := Rect2(Vector2.ZERO, size.max(Vector2(80, 80))).grow(-20.0)
	for safe in battle.heist.safes:
		var place := Vector3(safe.at.x, 2.35, safe.at.y)
		var at := camera.unproject_position(place)
		var color := PLATE[0 if safe.team == 0 else 2]
		if screen.has_point(at):
			var bar := Rect2(at - Vector2(62, 13), Vector2(124, 26))
			_plates[0 if safe.team == 0 else 2].draw(get_canvas_item(), bar)
			draw_rect(Rect2(bar.position + Vector2(8, 7), Vector2(108, 12)), Color(0.05, 0.12, 0.30, 0.6))
			draw_rect(Rect2(bar.position + Vector2(8, 7), Vector2(108.0 * safe.part(), 12)), Color("#ffd23c"))
			if safe.team == 1 and battle.fighters[0].cracks == 0:  # throw here!
				_drop(at - Vector2(0, 62 + 12.0 * sin(_alone * 7.0)), PI / 2.0, Color("#ffb400"), 1.3)
		elif safe.team == 1:
			_arrow(camera.unproject_position(Vector3(safe.at.x, 0.7, safe.at.y)), color, 1.15)
		elif alarm > 0.0:
			_arrow(camera.unproject_position(Vector3(safe.at.x, 0.7, safe.at.y)), color, 1.3 + 0.2 * sin(_alone * 16.0))


func _point() -> void:
	var me := battle.fighters[0]
	if battle.royal and storm > 0.0:
		if _frost == null:
			_frost = GradientTexture2D.new()
			_frost.fill = GradientTexture2D.FILL_RADIAL
			_frost.fill_from = Vector2(0.5, 0.5)
			_frost.fill_to = Vector2(1.0, 1.0)
			_frost.gradient = Gradient.new()
			_frost.gradient.offsets = PackedFloat32Array([0.45, 1.0])
			_frost.gradient.colors = PackedColorArray([Color(0.9, 0.96, 1.0, 0.0), Color(0.9, 0.96, 1.0, 0.95)])
		draw_texture_rect(_frost, Rect2(Vector2.ZERO, size), false, Color(1, 1, 1, storm))
		if me.playing():  # this way out
			var from := camera.unproject_position(Vector3(me.at.x, 0.7, me.at.y))
			var way := (camera.unproject_position(Vector3(battle.royal.middle.x, 0.7, battle.royal.middle.y)) - from).normalized()
			_drop(from + way * (118.0 + 10.0 * sin(_alone * 9.0)), way.angle(), Color("#28b7ff"), 1.7)
	var screen := Rect2(Vector2.ZERO, size.max(Vector2(80, 80))).grow(-20.0)
	var rival: BattleFighter = null
	var least := INF
	for who in battle.fighters:
		if who == me or not who.playing():
			continue
		var at := camera.unproject_position(Vector3(who.at.x, 0.7, who.at.y))
		if who.team == me.team:
			if not screen.has_point(at):
				_arrow(at, PLATE[0], 1.0)
		elif who.visible:
			if screen.has_point(at):
				_alone = 0.0
			elif who.at.distance_squared_to(me.at) < least:
				least = who.at.distance_squared_to(me.at)
				rival = who
	if rival and _alone > 0.8:
		_arrow(camera.unproject_position(Vector3(rival.at.x, 0.7, rival.at.y)), PLATE[2], 1.25 + 0.12 * sin(_alone * 7.0))


## A drop with a point, at the edge of the screen on the way to there.
func _arrow(to: Vector2, color: Color, big: float) -> void:
	var middle := size / 2.0
	var way := to - middle
	var room := middle - Vector2(74, 70)
	var at := middle + way * minf(room.x / maxf(absf(way.x), 1.0), room.y / maxf(absf(way.y), 1.0))
	_drop(at, way.angle(), color, big)


func _drop(at: Vector2, turn: float, color: Color, big: float) -> void:
	draw_set_transform(at, turn, Vector2.ONE * big)
	for grow: float in [5.0, 0.0]:
		var paint := Color.WHITE if grow > 0.0 else Color(color, 1.0)
		draw_circle(Vector2.ZERO, 20.0 + grow, paint, true, -1.0, true)
		draw_colored_polygon(PackedVector2Array([Vector2(12, -16 - grow * 1.1), Vector2(38 + grow * 1.6, 0), Vector2(12, 16 + grow * 1.1)]), paint)
	draw_set_transform(Vector2.ZERO)
