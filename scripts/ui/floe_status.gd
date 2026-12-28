class_name FloeStatus
extends Control
## What one needs to know at a glance on the island: hearts of both friends, the two launchers, how many pairs are left, a small map, whom the next
## snowball will hit and where the friend is. Pictures and bars, hardly any words.

signal slot_pressed(i: int)

const MAP := Vector2(248, 144)
const SLOT := 104.0
## The small arenas are wider than the island map is.
const ARENA := Vector2(236, 144)

var game: FloeRound
var camera: Camera3D
## With a cross to aim (FloeAim).
var aiming := "help"
## Of the own team: the number of the penguin -> its picture.
var _faces: Dictionary[int, Texture2D] = {}
var _guns: Dictionary[String, Texture2D] = {}
var _cube: Texture2D = load("res://assets/ui/floe_cube.png")
var _map := Image.new()
var _map_texture: ImageTexture
var _drowned: Dictionary[int, bool] = {}
## The points of the small map on every piece of ice.
var _spots: Dictionary[int, PackedInt32Array] = {}
var _time := 0.0
var _hurt := 0.0
var _hit := 0.0
## The cross lies on a head.
var head := false
var _ding := 0.0
var _ding_at := Vector3.ZERO
var _pop := 0.0
var _left := 0
var _font: Font
## A short match (or null on the island), the pictures of all its penguins, and which number has just grown.
var match_: FloeMatch
var boss: FloeBoss
var _king_face: Texture2D
var _all: Array[Texture2D] = []
var _grown := -1
var _coins := 0
var _coin_time := 0.0


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_anchors_preset(Control.PRESET_FULL_RECT)
	_font = get_theme_default_font()
	_map = (load("res://assets/ui/floe_map.png") as Texture2D).get_image()
	_map_texture = ImageTexture.create_from_image(_map)


func set_up(round_: FloeRound, view: Camera3D) -> void:
	game = round_
	camera = view
	_faces = {}
	for who: FloeFighter in [game.me] + game.mates(game.me):
		_faces[who.index] = load("res://assets/ui/penguin_%s.png" % who.species)
	_left = game.teams
	if not round_ is FloeMatch:
		for y in FloeLand.LONG:
			for x in FloeLand.WIDE:
				var cell := FloeLand.cell_index(FloeLand.FROM + Vector2(x, y))
				if not _spots.has(cell):
					_spots[cell] = PackedInt32Array()
				_spots[cell].append(y * FloeLand.WIDE + x)
	match_ = round_ as FloeMatch
	boss = round_ as FloeBoss
	if boss:
		_king_face = load("res://assets/ui/floe_mode_boss.png")
	if match_:
		for who in game.fighters:
			_all.append(load("res://assets/ui/penguin_%s.png" % who.species))
		_map = (load("res://assets/ui/floe_map_%s.png" % game.land.map) as Texture2D).get_image()
		_map_texture = ImageTexture.create_from_image(_map)


## Somebody has made a snowman.
func point(_who: FloeFighter, by: FloeFighter) -> void:
	if by:
		_grown = by.team
		_pop = 1.0


func hurt() -> void:
	_hurt = 1.0


## A coin of the last ice cube has arrived: a small counter over the slots for a moment.
func coin() -> void:
	_coins = _coins + 1 if _coin_time > 0.0 else 1
	_coin_time = 1.6


## A ball of the player has hit somebody.
## A star and DING! over the head that was hit.
func ding(at: Vector3) -> void:
	_ding_at = at
	_ding = 1.0


func hit() -> void:
	_hit = 1.0


func _process(delta: float) -> void:
	_time += delta
	_hurt = maxf(0.0, _hurt - delta * 2.5)
	_hit = maxf(0.0, _hit - delta * 5.0)
	_ding = maxf(0.0, _ding - delta * 1.4)
	_pop = maxf(0.0, _pop - delta * 2.0)
	_coin_time = maxf(0.0, _coin_time - delta)
	if not game:
		return
	var left := game.teams_left()
	if left != _left and not match_:
		_left = left
		_pop = 1.0
	var changed := false
	for i in game.sinking:
		if not _drowned.has(i):
			_drowned[i] = true
			changed = true
			for spot in _spots.get(i, PackedInt32Array()):
				_map.set_pixel(spot % FloeLand.WIDE, spot / FloeLand.WIDE, Color(0, 0, 0, 0))
	if changed:
		_map_texture.update(_map)
	queue_redraw()


func _slot_at(i: int) -> Rect2:
	return Rect2(Vector2(size.x / 2.0 - SLOT - 8.0 + i * (SLOT + 16.0), size.y - SLOT - 4.0), Vector2(SLOT, SLOT))


func _input(event: InputEvent) -> void:
	var touch := event as InputEventScreenTouch
	if not touch or not touch.pressed or not game or not is_visible_in_tree():
		return
	var at := get_global_transform_with_canvas().affine_inverse() * touch.position
	for i in 2:
		if _slot_at(i).grow(8.0).has_point(at):
			slot_pressed.emit(i)
			get_viewport().set_input_as_handled()


func _draw() -> void:
	if not game:
		return
	if _hurt > 0.0:
		for i in 6:
			draw_rect(Rect2(Vector2.ONE * (i * 14.0 - 40.0), size - Vector2.ONE * (i * 28.0 - 80.0)), Color(0.75, 0.93, 1.0, 0.16 * _hurt), false, 16.0)
	var me := game.me
	_person(Vector2(0, 0), me, _faces[me.index], 1.0)
	if boss:
		_king_bar()
		_king_marks(me)
	elif match_:
		_score()
	else:
		var low := 112.0
		for one in game.mates(me):
			_person(Vector2(4, low), one, _faces[one.index], 0.72)
			low += 82.0
		_pairs()
	_show_coins()
	_small_map()
	if me.state == "play" or me.state == "fall":
		_slots(me)
		_marks(me)
	if me.state == "down":
		_melting(me)
	_draw_ding()


func _person(at: Vector2, who: FloeFighter, face: Texture2D, big: float) -> void:
	var r := 46.0 * big
	var middle := at + Vector2(r + 4.0, r + 4.0)
	var bar := Rect2(middle + Vector2(r * 0.7, -15.0 * big), Vector2(258.0 * big, 32.0 * big))
	_pill(bar.grow(5.0 * big), Color(0.10, 0.25, 0.44, 0.75))
	var part := who.life / FloeFighter.LIFE
	if part > 0.02 and who.state != "out":
		_pill(Rect2(bar.position, Vector2(maxf(bar.size.y, bar.size.x * part), bar.size.y)), Color("#ff5d6c") if part < 0.3 else Color("#6fdc6a"))
	if who.shield > 1.0:
		var blue := Rect2(bar.position + Vector2(r * 0.4, 30.0 * big), Vector2((bar.size.x - r * 0.4) * who.shield / 100.0, 15.0 * big))
		_pill(blue.grow(3.0 * big), Color(0.10, 0.25, 0.44, 0.75))
		_pill(blue, Color("#55c8ff"))
	draw_circle(middle, r + 4.0, Color.WHITE, true, -1.0, true)
	draw_circle(middle, r, Color("#8fd3f7") if who.state != "out" else Color("#8a97a6"), true, -1.0, true)
	var box := face.get_size() * (r * 1.85) / maxf(face.get_size().x, face.get_size().y)
	draw_texture_rect(face, Rect2(middle - box / 2.0, box), false, Color.WHITE if who.state != "out" else Color(0.5, 0.55, 0.6))
	if who.state == "down":
		draw_texture_rect(_cube, Rect2(middle - Vector2.ONE * r * 1.15, Vector2.ONE * r * 2.3), false, Color(1, 1, 1, 0.75 + 0.25 * sin(_time * 8.0)))


func _pill(box: Rect2, color: Color) -> void:
	var r := box.size.y / 2.0
	draw_circle(box.position + Vector2(r, r), r, color, true, -1.0, true)
	if box.size.x > r * 2.0:
		draw_circle(box.position + Vector2(box.size.x - r, r), r, color, true, -1.0, true)
		draw_rect(Rect2(box.position + Vector2(r, 0), box.size - Vector2(r * 2.0, 0)), color)


## A row of little penguins, two or three for every team still there.
func _pairs() -> void:
	var three := game.pals == 3
	var step := 62.0 if three else 46.0
	var at := Vector2(size.x / 2.0 - step * (game.teams - 1) / 2.0 - 4.0, 30)
	_pill(Rect2(at - Vector2(32, 27), Vector2(step * (game.teams - 1) + 64, 54)), Color(0.10, 0.25, 0.44, 0.55))
	for i in game.teams:
		var there := i < _left
		var color := Color("#ffd23c") if i == 0 else Color.WHITE
		if not there:
			color = Color(1, 1, 1, 0.22)
		var jump := absf(sin(_pop * PI)) * 8.0 if there else 0.0
		for k in game.pals:
			var p := at + Vector2(i * step + (k - (game.pals - 1) / 2.0) * 18.0, -jump)
			draw_circle(p + Vector2(0, -7), 7.0, color, true, -1.0, true)
			draw_circle(p + Vector2(0, 6), 9.5, color, true, -1.0, true)


## Two big numbers for teams; faces in a row, the best first, for everyone alone. And how much time is left.
func _score() -> void:
	var middle := Vector2(size.x / 2.0, 40)
	var clock := middle + Vector2(0, 62)
	if game.mode == "team":
		_pill(Rect2(middle - Vector2(150, 40), Vector2(300, 80)), Color(0.10, 0.25, 0.44, 0.65))
		for i in 2:
			var at := middle + Vector2(-84 if i == 0 else 84, 0)
			var big := 1.0 + (0.35 * absf(sin(_pop * PI)) if _grown == i else 0.0)
			_pill(Rect2(at - Vector2(58, 32), Vector2(116, 64)), FloeScenery.TEAMS[i])
			_number(at, str(match_.points[i]), int(52 * big), Color.WHITE)
		_number(middle, ":", 44, Color.WHITE)
	else:
		var order := match_.ranks()
		var step := 58.0
		_pill(Rect2(middle - Vector2(step * 4.0 + 8, 40), Vector2(step * 8.0 + 16, 80)), Color(0.10, 0.25, 0.44, 0.55))
		for i in order.size():
			var team: int = order[i]
			var at := middle + Vector2((i - 3.5) * step, -8)
			draw_circle(at, 25.0, Color("#ffd23c") if team == game.me.team else Color.WHITE, true, -1.0, true)
			draw_circle(at, 21.0, Color("#8fd3f7"), true, -1.0, true)
			var face := _all[team]
			var box := face.get_size() * 38.0 / maxf(face.get_size().x, face.get_size().y)
			draw_texture_rect(face, Rect2(at - box / 2.0, box), false)
			_number(at + Vector2(0, 30), str(match_.points[team]), int(27 * (1.0 + (0.4 * absf(sin(_pop * PI)) if _grown == team else 0.0))), Color("#ffd23c") if team == game.me.team else Color.WHITE)
	# how many snowmen it takes
	var aim := clock + Vector2(116, 2)
	draw_circle(aim + Vector2(0, 5), 13.0, Color(0.08, 0.18, 0.36), true, -1.0, true)
	draw_circle(aim - Vector2(0, 10), 10.0, Color(0.08, 0.18, 0.36), true, -1.0, true)
	draw_circle(aim + Vector2(0, 5), 10.5, Color.WHITE, true, -1.0, true)
	draw_circle(aim - Vector2(0, 10), 7.5, Color.WHITE, true, -1.0, true)
	_number(aim + Vector2(34, 0), str(match_.goal()), 28, Color.WHITE)
	var left := ceili(match_.left())
	if left <= 30 and left > 0:
		_number(clock + Vector2(0, 8), str(left), 44, Color("#ff8a2a"))
	else:
		_pill(Rect2(clock - Vector2(90, 7), Vector2(180, 14)), Color(0.10, 0.25, 0.44, 0.65))
		_pill(Rect2(clock - Vector2(87, 4), Vector2(maxf(8.0, 174.0 * match_.left() / FloeMatch.LONG), 8)), Color.WHITE)


## How much of the king is left: his face and two halves, the armour and the snow. Below it the time.
func _king_bar() -> void:
	var middle := Vector2(size.x / 2.0 + 24.0, 34)
	var wide := 380.0
	var bar := Rect2(middle - Vector2(wide / 2.0, 17), Vector2(wide, 34))
	_pill(bar.grow(6), Color(0.10, 0.25, 0.44, 0.75))
	var part := boss.power()
	if part > 0.03:
		_pill(Rect2(bar.position, Vector2(maxf(34.0, wide * part), 34)), Color("#ff8a2a") if boss.act != "dizzy" else Color("#ffd23c").lerp(Color.WHITE, 0.4 + 0.4 * sin(_time * 14.0)))
	if part > 0.53:  # what the armour is worth
		_pill(Rect2(bar.position + Vector2(wide * 0.5, 0), Vector2(maxf(34.0, wide * (part - 0.5)), 34)), Color("#6fd0f5"))
	draw_line(bar.position + Vector2(wide * 0.5, -3), bar.position + Vector2(wide * 0.5, 37), Color.WHITE, 6.0)
	var box := Rect2(bar.position + Vector2(-66, -28), Vector2(92, 92))
	draw_texture_rect(_king_face, box.grow(4.0 * _hit), false)
	var clock := middle + Vector2(0, 40)
	var left := ceili(boss.left())
	if left <= 30 and left > 0 and boss.phase < 2:
		_number(clock + Vector2(0, 14), str(left), 44, Color("#ff8a2a"))
	elif boss.phase < 2:
		_pill(Rect2(clock - Vector2(90, 7), Vector2(180, 14)), Color(0.10, 0.25, 0.44, 0.65))
		_pill(Rect2(clock - Vector2(87, 4), Vector2(maxf(8.0, 174.0 * boss.left() / FloeBoss.FIGHT), 8)), Color.WHITE)


## Where to throw, which cannon is ready, and where he is when one looks away.
func _king_marks(me: FloeFighter) -> void:
	if me.state != "play" or game.over:
		return
	var hug := boss.phase == 2
	var spot := boss.king.at + Vector3(0, 2.9, 0) if hug else boss.king.middle()
	var color := Color("#ff7fb0") if hug else Color("#ffd21f")
	var frame := Rect2(Vector2(90, 150), size - Vector2(180, 310))
	var behind := camera.is_position_behind(spot)
	var at := _screen(spot)
	if behind or not Rect2(Vector2.ZERO, size).has_point(at):
		var middle := size / 2.0
		var way := (at - middle) * (-1.0 if behind else 1.0)
		if behind:
			way.y = absf(way.y)
		way = way.normalized()
		at = (middle + way * 2000.0).clamp(frame.position, frame.end)
		draw_colored_polygon(PackedVector2Array([at + way * 58.0, at + way.orthogonal() * 30.0 + way * 22.0, at - way.orthogonal() * 30.0 + way * 22.0]), color)
		draw_texture_rect(_king_face, Rect2(at - Vector2.ONE * 38.0, Vector2.ONE * 76.0), false)
	elif hug:
		_arrow(at, color, 30.0)
	elif not boss.act in ["wake", "change", "dizzy", "wave"]:
		var eye := camera.global_position - boss.king.at
		if Vector3(boss.king.core.x, 0, boss.king.core.z).dot(Vector3(eye.x, 0, eye.z)) > 0.0:  # on this side of him
			_arrow(at - Vector2(0, clampf(560.0 / maxf(1.0, eye.length()), 26.0, 90.0)), color, 24.0)
	for cannon in boss.cannons:
		var top: Vector3 = cannon.at + Vector3(0, 3.0, 0)
		if hug or cannon.wait > 0.0 or camera.is_position_behind(top):
			continue
		var there := _screen(top)
		if Rect2(Vector2.ZERO, size).has_point(there):
			_arrow(there, Color("#3fe06a"), 22.0)


func _arrow(at: Vector2, color: Color, big: float) -> void:
	at.y -= 8.0 * absf(sin(_time * 5.0))
	draw_colored_polygon(PackedVector2Array([at + Vector2(0, big * 1.35), at + Vector2(-big * 1.2, -big * 0.8), at + Vector2(big * 1.2, -big * 0.8)]), Color.WHITE)
	draw_colored_polygon(PackedVector2Array([at + Vector2(0, big), at + Vector2(-big * 0.85, -big * 0.6), at + Vector2(big * 0.85, -big * 0.6)]), color)


func _number(at: Vector2, text: String, tall: int, color: Color) -> void:
	var wide := _font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, tall).x
	var from := at + Vector2(-wide / 2.0, tall * 0.35)
	draw_string_outline(_font, from, text, HORIZONTAL_ALIGNMENT_LEFT, -1, tall, maxi(8, tall / 5), Color(0.08, 0.18, 0.36))
	draw_string(_font, from, text, HORIZONTAL_ALIGNMENT_LEFT, -1, tall, color)


func _small_map() -> void:
	var tall := ARENA if match_ else MAP
	var box := Rect2(Vector2(size.x - 124.0 - tall.x, 0), tall)
	draw_rect(box.grow(5), Color.WHITE)
	draw_rect(box, Color("#3d9bd6"))
	draw_texture_rect(_map_texture, box, false)
	var ring := maxf(game.ring, 3.0) * MAP.x / FloeLand.WIDE
	var heart := _on_map(box, game.heart)
	if game.ring < 100.0:
		var line := PackedVector2Array()
		for i in 49:
			line.append((heart + Vector2.from_angle(i * TAU / 48.0) * ring).clamp(box.position, box.end))
		draw_polyline(line, Color("#ff7a2e", 0.7 + 0.3 * sin(_time * 5.0)), 4.0, true)
	if game.me.state == "fly":
		var from := _on_map(box, game.whale_from + game.whale_way * maxf(game.whale, 10.0)).clamp(box.position, box.end)
		draw_line(from, _on_map(box, game.whale_from + game.whale_way * game.whale_long).clamp(box.position, box.end), Color(1, 1, 1, 0.8), 3.0)
	for crate in game.crates:
		if not crate.open:
			draw_circle(_on_map(box, crate.at), 6.0, Color("#ffc52e"))
	var shown := game.mates(game.me)
	shown.append(game.me)
	if match_:
		shown = game.fighters.filter(func(one: FloeFighter) -> bool: return one != game.me and one.team == game.me.team)
		shown.append(game.me)
		for one: Dictionary in game.loot.values():
			draw_circle(_on_map(box, Vector2(one.at.x, one.at.z)), 4.0, Catalog.COLORS[one.rarity] if one.what == "gun" else Color("#8ff0c0"))
	if boss:
		for one in boss.dangers:
			if one.kind in ["ball", "hop"]:
				draw_circle(_on_map(box, one.at), float(one.r) * box.size.x / FloeArena.EDGE.x / 2.0, Color("#ff7a14", 0.65))
		for cannon in boss.cannons:
			draw_circle(_on_map(box, Vector2(cannon.at.x, cannon.at.z)), 8.0, Color("#3fe06a") if cannon.wait <= 0.0 else Color("#8a97a6"))
		var there := _on_map(box, boss.king.ground_at())
		draw_texture_rect(_king_face, Rect2(there - Vector2.ONE * 20.0, Vector2.ONE * 40.0), false)
	for who: FloeFighter in shown:
		if who.state == "out" or match_ and who.state == "down":
			continue
		var p := _on_map(box, who.ground_at()).clamp(box.position + Vector2.ONE * 6.0, box.end - Vector2.ONE * 6.0)
		var way := Vector2(sin(who.yaw), cos(who.yaw))
		var color := Color("#ff3d5a") if who == game.me else Color("#2f7bff")
		draw_circle(p, 9.0, Color.WHITE)
		draw_circle(p, 7.0, color)
		if who == game.me:
			draw_colored_polygon(PackedVector2Array([p + way * 17.0, p + way.orthogonal() * 7.0 + way * 5.0, p - way.orthogonal() * 7.0 + way * 5.0]), color)


func _on_map(box: Rect2, at: Vector2) -> Vector2:
	if match_:
		return box.position + (at + FloeArena.EDGE) / (FloeArena.EDGE * 2.0) * box.size
	return box.position + (at - FloeLand.FROM) / Vector2(FloeLand.WIDE, FloeLand.LONG) * box.size


func _slots(me: FloeFighter) -> void:
	for i in 2:
		var box := _slot_at(i)
		var gun: Dictionary = me.bag[i] if i < me.bag.size() else {}
		var chosen := i == me.hand and not gun.is_empty()
		var color := Catalog.COLORS[gun.rarity] if gun else Color(0.10, 0.25, 0.44)
		if chosen:
			draw_circle(box.get_center(), SLOT * 0.56, Color.WHITE, true, -1.0, true)
		draw_circle(box.get_center(), SLOT * 0.49, Color(color, 0.9 if gun else 0.35), true, -1.0, true)
		if gun:
			var picture := picture_of(gun.kind)
			var wide := SLOT * (0.86 if chosen else 0.72)
			draw_texture_rect(picture, Rect2(box.get_center() - Vector2.ONE * wide / 2.0, Vector2.ONE * wide), false)


func picture_of(kind: String) -> Texture2D:
	if not _guns.has(kind):
		var file := "res://assets/ui/floe_%s.png" % kind
		_guns[kind] = load(file) if ResourceLoader.exists(file) else load("res://assets/ui/battle_button_throw.png")
	return _guns[kind]


## The ring round the one who will be hit, and an arrow to a frozen friend.
func _marks(me: FloeFighter) -> void:
	var middle := size / 2.0
	if me.target and me.target.state == "play" and me.target.broad <= 0.0 and not camera.is_position_behind(me.target.middle()):
		var at := _screen(me.target.middle())
		var far := camera.global_position.distance_to(me.target.at)
		var r := clampf(300.0 / maxf(far, 1.0), 24.0, 80.0) * (1.0 - 0.25 * _hit)
		if aiming == "auto":  # otherwise the cross shows it
			draw_arc(at, r, 0, TAU, 40, Color(0.1, 0.25, 0.44, 0.5), 9.0, true)
			draw_arc(at, r, 0, TAU, 40, Color("#ffffff") if _hit > 0.0 else Color("#ff8a2a"), 5.0, true)
		var part := me.target.life / me.target.most
		var bar := Rect2(at + Vector2(-34, -r - 22), Vector2(68, 11))
		_pill(bar.grow(3), Color(0.10, 0.25, 0.44, 0.75))
		_pill(Rect2(bar.position, Vector2(maxf(11.0, 68.0 * part), 11)), Color("#ff6b5e"))
	elif aiming == "auto":
		draw_circle(middle + Vector2(0, -20), 5.0, Color(1, 1, 1, 0.75), true, -1.0, true)
	if aiming != "auto" and me.state == "play":
		_cross(me)
	if match_:
		_mates(me)
		return
	for friend in game.mates(me):
		_friend_mark(me, friend)


func _friend_mark(me: FloeFighter, friend: FloeFighter) -> void:
	if friend.state == "out" or friend.state == "fly" or friend.sledge >= 0 and friend.sledge == me.sledge:
		return
	var middle := size / 2.0
	var spot := friend.at + Vector3(0, 1.9, 0)
	var behind := camera.is_position_behind(spot)
	var at := _screen(spot)
	var frame := Rect2(Vector2(90, 180), size - Vector2(180, 340))
	var color := Color("#59b8ff") if friend.state != "down" else Color("#ff5d6c")
	if behind or not frame.has_point(at):
		if friend.state != "down" and friend.at.distance_to(me.at) < 14.0:
			return
		var way := (at - middle) * (-1.0 if behind else 1.0)
		if behind:
			way.y = absf(way.y)
		at = middle + way.normalized() * 2000.0
		at = at.clamp(frame.position, frame.end)
		way = way.normalized()
		draw_colored_polygon(PackedVector2Array([at + way * 46.0, at + way.orthogonal() * 26.0 + way * 14.0, at - way.orthogonal() * 26.0 + way * 14.0]), color)
	else:
		at.y -= 10.0 + 6.0 * sin(_time * 4.0)
		draw_colored_polygon(PackedVector2Array([at + Vector2(0, 14), at + Vector2(-13, -8), at + Vector2(13, -8)]), color)
	if friend.state == "down":
		draw_circle(at, 42.0, color, true, -1.0, true)
		draw_texture_rect(_cube, Rect2(at - Vector2.ONE * 36.0, Vector2.ONE * 72.0), false)
		draw_arc(at, 42.0, -PI / 2.0, -PI / 2.0 + TAU * (1.0 - friend.melt / FloeRound.MELT), 40, Color.WHITE, 7.0, true)
		if friend.helped > 0.0:
			draw_arc(at, 54.0, -PI / 2.0, -PI / 2.0 + TAU * friend.helped / FloeRound.HELP, 40, Color("#6fdc6a"), 13.0, true)


## In the very middle of the picture, for that is where the camera looks. Orange: there is somebody.
func _show_coins() -> void:
	if _coin_time <= 0.0:
		return
	var big := 1.0 + 0.35 * maxf(0.0, _coin_time - 1.45) / 0.15
	var at := Vector2(size.x / 2.0, size.y * 0.70)
	draw_texture_rect(CoinBar.COIN, Rect2(at + Vector2(-58, -30) - Vector2.ONE * 4.0 * (big - 1.0), Vector2.ONE * 60.0 * big), false, Color(1, 1, 1, minf(1.0, _coin_time * 4.0)))
	_number(at + Vector2(46, 0), "+%d" % _coins, roundi(50 * big), Color(1.0, 0.88, 0.3, minf(1.0, _coin_time * 4.0)))


func _cross(me: FloeFighter) -> void:
	var at := get_global_transform_with_canvas().affine_inverse() * (get_viewport_rect().size / 2.0)
	var color := Color("#ffd800") if me.target and head else Color("#ff8a2a") if me.target else Color.WHITE
	if me.target and head:  # a golden star: on the head!
		_star(at, 17.0 + 2.0 * sin(_time * 9.0), Color("#ffd800"))
	var gap := (15.0 if me.target else 20.0) + 9.0 * _hit
	for i in 4:
		var way := Vector2.from_angle(i * PI / 2.0)
		draw_line(at + way * (gap - 5.0), at + way * (gap + 23.0), Color(0.08, 0.18, 0.36), 16.0, true)
		draw_line(at + way * gap, at + way * (gap + 18.0), color, 7.0, true)
	draw_circle(at, 8.0, Color(0.08, 0.18, 0.36), true, -1.0, true)
	draw_circle(at, 4.0, color, true, -1.0, true)


func _star(at: Vector2, r: float, color: Color) -> void:
	for part: Array in [[r * 1.4, Color(0.08, 0.18, 0.36, color.a)], [r, color]]:
		var points := PackedVector2Array()
		for i in 10:
			points.append(at + Vector2.from_angle(-PI / 2.0 + i * PI / 5.0) * float(part[0]) * (1.0 if i % 2 == 0 else 0.5))
		draw_colored_polygon(points, part[1])


func _draw_ding() -> void:
	if _ding <= 0.0 or camera.is_position_behind(_ding_at):
		return
	var age := 1.0 - _ding
	var big := 1.0 + 0.5 * maxf(0.0, 1.0 - age * 6.0)
	var at := _screen(_ding_at) - Vector2(0, 26.0 + 60.0 * age)
	var clear := minf(1.0, _ding * 4.0)
	_star(at - Vector2(74, 2), 25.0 * big, Color(1.0, 0.85, 0.0, clear))
	_number(at + Vector2(18, 0), "DING!", roundi(46 * big), Color(1.0, 0.9, 0.25, clear))


## A blue mark over everybody of one's own team.
func _mates(me: FloeFighter) -> void:
	for who in game.fighters:
		if who == me or who.team != me.team or who.state != "play" or camera.is_position_behind(who.at):
			continue
		var at := _screen(who.at + Vector3(0, 2.0, 0)) - Vector2(0, 8.0 + 5.0 * sin(_time * 4.0 + who.index))
		if not Rect2(Vector2.ZERO, size).grow(40.0).has_point(at):
			continue
		draw_colored_polygon(PackedVector2Array([at + Vector2(0, 16), at + Vector2(-15, -9), at + Vector2(15, -9)]), Color.WHITE)
		draw_colored_polygon(PackedVector2Array([at + Vector2(0, 11), at + Vector2(-10, -6), at + Vector2(10, -6)]), FloeScenery.TEAMS[0])


func _screen(spot: Vector3) -> Vector2:
	return get_global_transform_with_canvas().affine_inverse() * camera.unproject_position(spot)


func _melting(me: FloeFighter) -> void:
	var at := Vector2(size.x / 2.0, size.y * 0.80)
	if match_:  # three, two, one - back again
		draw_circle(at, 66.0, Color(0.10, 0.25, 0.44, 0.6), true, -1.0, true)
		draw_arc(at, 62.0, -PI / 2.0, -PI / 2.0 + TAU * clampf(me.melt / FloeMatch.BACK, 0.0, 1.0), 48, Color("#8fe3ff"), 12.0, true)
		_number(at, str(maxi(1, ceili(FloeMatch.BACK - me.melt))), 76, Color.WHITE)
		return
	draw_circle(at, 66.0, Color(0.10, 0.25, 0.44, 0.6), true, -1.0, true)
	draw_arc(at, 62.0, -PI / 2.0, -PI / 2.0 + TAU * (1.0 - me.melt / FloeRound.MELT), 48, Color("#8fe3ff"), 12.0, true)
	if me.helped > 0.0:
		draw_arc(at, 80.0, -PI / 2.0, -PI / 2.0 + TAU * me.helped / FloeRound.HELP, 48, Color("#6fdc6a"), 14.0, true)
	var face := _faces[game.friend(me).index]
	var box := face.get_size() * 96.0 / maxf(face.get_size().x, face.get_size().y)
	draw_texture_rect(face, Rect2(at - box / 2.0, box), false)
