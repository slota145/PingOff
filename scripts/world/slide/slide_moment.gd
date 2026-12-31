class_name SlideMoment
extends RefCounted
## A great moment of the belly slide that has a way of its own: a loop, a spring, a tunnel. It takes the penguin over at "from" metres of the track
## and gives it back at "to"; between them a place is q (metres along this way), u (to the side, as on the track) and h (above the ice).
## Only numbers: other threads ask, too. Where the moments are and which: SlideTrack.spots; who rides through them: slide_moments.gd.

const STEP := 0.4
const ROAD := 3.7

var kind := ""
var track: Node3D
var from := 0.0
var to := 0.0
## Which way it goes round: -1 or 1.
var side := 1.0
## How long the way is.
var long := 0.0
## Metres in a second.
var speed := 21.0
## Where the middle of the track is here (x in the world).
var middle := 0.0
## It lies on the track itself and has no ice of its own (the steep hill).
var ground := false
## The coins: {kind, q, u, h, worth, node, base}.
var prizes: Array[Dictionary] = []
## Pieces of the way without ice of its own: from and to in q. The ice gets thin where it ends.
var gaps: Array[Vector2] = []
## How fast the speed follows pace().
var grip := 22.0
## What happens on the way (slide_moments.gd: _happens()): [q, what].
var events: Array[Array] = []
## Here the penguin waits (in the barrel of the cannon) so many seconds; what happens meanwhile: [seconds, what].
var stop := -1.0
var wait := 0.0
var held := 0.0
var beats: Array[Array] = []
## A turbo run: who comes fast gets a wilder way. Set by go_fast(), only when nobody has begun yet.
var turbo := false
## The coins of a turbo run, hidden until then, and the light under the belly: its nodes and their material.
var fast_prizes: Array[Dictionary] = []
var glows: Array[MeshInstance3D] = []
var glow_look: ShaderMaterial
var road_look: ShaderMaterial
## Another moment that takes the place of this one in a turbo run, or null = this one can do it itself.
var twin: SlideMoment
var _at := PackedVector3Array()
var _up := PackedVector3Array()
var _half := PackedFloat32Array()


static func make(which: String, slide: Node3D, begin: float, end: float, way: float, fast := false) -> SlideMoment:
	var one: SlideMoment = (load("res://scripts/world/slide/moments/%s.gd" % which) as GDScript).new()
	one.kind = which
	one.turbo = fast
	one.track = slide
	one.from = begin
	one.to = end
	one.side = way
	one.middle = slide.place(begin, 0.0).x
	one.shape()
	return one


# --- to change ---

## Fills the way: calls _line() with places, directions up and half widths.
func shape() -> void:
	pass


## Where the coins are: [q, u, h, worth].
func coins() -> Array[Array]:
	return []


## The cross-section, across = -1..1: metres to the right and up from the middle of the ice.
func across(_q: float, a: float, half: float) -> Vector2:
	return Vector2(a * half, 0.304 * a * a)


## Metres in a second at a place.
func pace(_q: float) -> float:
	return speed


## Must it go exactly at pace() here? Everywhere else who comes fast stays fast.
func holds(_q: float) -> bool:
	return false


## Never faster than this here: in a narrow round one would see nothing at all.
func limit(_q: float) -> float:
	return 62.0


## A flight so high that it may last: metres of the way a second, no more. The speedometer does not count it as braking.
func glide(_q: float) -> float:
	return INF


## Once in every frame while the penguin is on this way.
func live(_delta: float, _q: float, _ride: Node3D) -> void:
	pass


## How the penguin stands while it waits (its heart), seen from the camera.
func posture(_eye: Vector3) -> Transform3D:
	return Transform3D.IDENTITY


## How long it gets in the air: 1 = as always.
func stretch(_q: float) -> float:
	return 1.0


## Another colour of the ice here and there (a = -1..1 across it), and light that lies on it.
func tint(_q: float, usual: Color, _a := 0.0) -> Color:
	return usual


## Does the penguin fly here?
func air(_q: float) -> bool:
	return false


## Is it inside of something?
func hidden(_q: float) -> bool:
	return false


## Do rockets push it?
func rockets(_q: float) -> bool:
	return false


## How it turns in the air, on top of the way: round x, y and z.
func spin(_q: float) -> Vector3:
	return Vector3.ZERO


## Other things of ice, counted on other threads: work(box) puts the arrays of a mesh there.
func others() -> Array[Callable]:
	return []


func shine(_q: float) -> Color:
	return Color(0.17, 0.19, 0.22)


## How many columns of points the ice has.
func columns() -> int:
	return 13


## Where the camera is and where it looks.
func view(q: float, u: float, _h: float) -> Array[Vector3]:
	var back := frame(q - 5.0)
	var ahead := frame(q + 5.5)
	return [back.origin + back.basis.y * 2.95 + back.basis.x * u * 0.6, ahead.origin + ahead.basis.y * 0.6 + ahead.basis.x * u * 0.45]


## How much the picture leans.
func sway(_q: float, _u: float) -> float:
	return 0.0


## Things beside the way: {name of a model in slide_moments.glb: places}. See SlideTheme.moment_thing().
func props() -> Dictionary[String, Array]:
	return {}


## Is this place needed, so that nothing of the climate may stand here? x = metres to the right of the middle of the track.
func clear_of(_s: float, x: float) -> bool:
	return absf(x) < 6.5


# --- a way of several pieces (moments/fork.gd) ---

## All the pieces that need ice, coins and things.
func parts() -> Array[SlideMoment]:
	return [self]


## The piece the penguin goes on to at the end of this one, null = back to the track.
func next(_u: float) -> SlideMoment:
	return null


## Moves who is steering against something that cannot be passed.
func guide(_q: float, u: float) -> float:
	return u


## How high the ramps of this way throw the penguin.
func lift(_q: float) -> float:
	return 0.0


## More things than props(): nodes for track.keep().
func furnish(_theme: SlideTheme) -> void:
	pass


# --- a turbo run ---

## Can one go through it with turbo?
func wild() -> bool:
	return true


## Is the way itself another one then? Then make() is asked for a twin.
func has_twin() -> bool:
	return false


## Where the ice lights up: [from, to, how much of its width, metres above it, is it a road of light in the air?].
func lights() -> Array[Array]:
	return [[0.0, long, 0.95, 0.07, false]]


## How many metres the light stays behind the penguin, and how far a road of light runs ahead.
func tail() -> float:
	return 34.0


## Where a ring of colour bursts and plays the next note: metres.
func rings() -> Array[float]:
	return []


## Do the rings stay where they are? Only where the camera looks from the side.
func stands() -> bool:
	return false


## What else is different: events.
func _change() -> void:
	pass


## The one that takes the penguin through with turbo.
func go_fast() -> SlideMoment:
	var one := twin if twin else self
	for part in one.parts():
		part.turbo = true
		part._change()
		part.events.sort_custom(func(a: Array, b: Array) -> bool: return a[0] < b[0])
	for mine in parts():
		for prize in mine.prizes:
			if is_instance_valid(prize.node):
				(prize.node as Node).queue_free()
		mine.prizes.clear()
	for part in one.parts():
		part.prizes = part.fast_prizes
		part.fast_prizes = []
		part.prizes.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return a.q < b.q)
		for prize in part.prizes:
			if is_instance_valid(prize.node):
				(prize.node as Node3D).show()
		for node in part.glows:
			if is_instance_valid(node):
				node.show()
	return one


## The light comes along; also when the penguin is already past the end.
func light_to(q: float) -> void:
	if glow_look:
		glow_look.set_shader_parameter("head", q)
	if road_look:
		road_look.set_shader_parameter("head", q + 26.0)


## The arrays of the light for SlideTrack.grow().
func light(box: Array, begin: float, end: float, part: float, high: float) -> void:
	const MANY := 9
	var rows := maxi(2, ceili((end - begin) / 0.9))
	var points := PackedVector3Array()
	var spots := PackedVector2Array()
	var colors := PackedColorArray()
	var index := PackedInt32Array()
	for j in rows + 1:
		var q := lerpf(begin, end, float(j) / rows)
		var there := smoothstep(0.0, 4.0, minf(q - begin, end - q))
		for i in MANY:
			var a := 2.0 * i / (MANY - 1) - 1.0
			points.append(on(q, a * part * ROAD, high).origin)
			spots.append(Vector2(a, q))
			colors.append(Color(1, 1, 1, there))
			if j < rows and i < MANY - 1:
				var p := j * MANY + i
				index.append_array(PackedInt32Array([p, p + MANY, p + 1, p + 1, p + MANY, p + MANY + 1]))
	var arrays: Array = []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = points
	arrays[Mesh.ARRAY_TEX_UV] = spots
	arrays[Mesh.ARRAY_COLOR] = colors
	arrays[Mesh.ARRAY_INDEX] = index
	box.append(arrays)


# --- asked by the ride ---

func s_at(q: float) -> float:
	return lerpf(from, to, clampf(q / long, 0.0, 1.0))


## The middle of the ice: x to the right, y away from the ice, -z along the way.
func frame(q: float) -> Transform3D:
	if q < 0.0 or q > long:  # on the track before it and after it: both are straight there
		var s := from + q if q < 0.0 else to + q - long
		return Transform3D(Basis(Vector3.UP, -track.heading(s)), track.place(s, 0.0))
	var k := clampf(q / long * (_at.size() - 1), 0.0, _at.size() - 1.001)
	var i := int(k)
	var ahead := _at[mini(i + 1, _at.size() - 1)] - _at[maxi(i - 1, 0)]
	var ahead_2 := _at[mini(i + 2, _at.size() - 1)] - _at[i]
	var way := ahead.lerp(ahead_2, k - i).normalized()
	var up := _up[i].lerp(_up[i + 1], k - i)
	var right := way.cross(up).normalized()
	return Transform3D(Basis(right, right.cross(way), -way), _at[i].lerp(_at[i + 1], k - i))


func half(q: float) -> float:
	var k := clampf(q / long * (_at.size() - 1), 0.0, _at.size() - 1.001)
	return lerpf(_half[int(k)], _half[int(k) + 1], k - int(k))


## The way as it lies at a place: a frame that also leans with the ice.
func on(q: float, u: float, h := 0.0) -> Transform3D:
	var here_ := frame(q)
	var wide := half(q) if q >= 0.0 and q <= long else ROAD
	var a := clampf(u / ROAD, -0.98, 0.98)
	var here := across(q, a, wide)
	var rise := across(q, a + 0.02, wide) - across(q, a - 0.02, wide)
	var right := (here_.basis.x * rise.x + here_.basis.y * rise.y).normalized()
	var up := right.cross(-here_.basis.z).normalized()
	return Transform3D(Basis(right, up, here_.basis.z), here_.origin + here_.basis.x * here.x + here_.basis.y * here.y + up * h)


func place(q: float, u: float, h := 0.0) -> Vector3:
	return on(q, u, h).origin


# --- building ---

## The same way without corners: every point is the middle of its neighbours, so many at both sides.
static func _soft(points: PackedVector3Array, many: int) -> PackedVector3Array:
	var all := PackedVector3Array()
	var last := points.size() - 1
	for i in points.size():
		var near := mini(many, mini(i, last - i))
		var sum := Vector3.ZERO
		for k in range(i - near, i + near + 1):
			sum += points[k]
		all.append(sum / (2 * near + 1))
	return all


## The first place that is so far ahead (z of the world).
func _find(z: float, after := 0.0) -> float:
	for i in _at.size():
		if _at[i].z <= z and i * long / (_at.size() - 1) >= after:
			return i * long / (_at.size() - 1)
	return long


## The pieces of the way that have ice.
func pieces() -> Array[Vector2]:
	var all: Array[Vector2] = []
	var begin := 0.0
	for gap: Vector2 in gaps + [Vector2(long, long)]:
		var many := ceili((gap.x - begin) / 60.0)
		for k in many:
			all.append(Vector2(lerpf(begin, gap.x, float(k) / many), lerpf(begin, gap.x, float(k + 1) / many)))
		begin = gap.y
	return all


## 1, but 0 where the ice ends in the air.
func _thick(q: float) -> float:
	var all := 1.0
	for gap in gaps:
		all = minf(all, smoothstep(0.0, 0.7, maxf(gap.x - q, q - gap.y)))
	return all


func _line(points: PackedVector3Array, ups: PackedVector3Array, halves: PackedFloat32Array) -> void:
	long = 0.0
	for i in points.size() - 1:
		long += points[i].distance_to(points[i + 1])
	var many := ceili(long / STEP)
	var i := 0
	var gone := 0.0
	for k in many + 1:
		var goal := long * k / many
		while i < points.size() - 2 and gone + points[i].distance_to(points[i + 1]) < goal:
			gone += points[i].distance_to(points[i + 1])
			i += 1
		var part := clampf((goal - gone) / maxf(points[i].distance_to(points[i + 1]), 0.0001), 0.0, 1.0)
		_at.append(points[i].lerp(points[i + 1], part))
		_up.append(ups[i].lerp(ups[i + 1], part).normalized())
		_half.append(lerpf(halves[i], halves[i + 1], part))


## The arrays of the ice for SlideTrack.grow().
func build(box: Array, begin: float, end: float) -> void:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	tool.set_custom_format(0, SurfaceTool.CUSTOM_RGBA8_UNORM)
	var rows := maxi(1, ceili((end - begin) / 0.8))
	var gap := (end - begin) / rows
	var width := 0
	for j in range(-1, rows + 2):  # one row more at both ends, only for the normals
		var q := begin + j * gap
		var line := frame(q)
		var s := s_at(q)
		var row := _row(q, s)
		width = row.size()
		var light: Color = shine(q) + track.theme_at(s).glow(track, s, 0.0)
		for column in row:
			var color: Color = column[1]
			var kind_: float = column[2]
			tool.set_color(Color(color.r, color.g, color.b, maxf(0.0, kind_)))
			tool.set_uv(Vector2(column[3], from + q))
			tool.set_custom(0, Color(light.r, light.g, light.b, 1.0 if kind_ < 0.0 else 0.0))
			var at: Vector2 = column[0]
			tool.add_vertex(line.origin + line.basis.x * at.x + line.basis.y * at.y)
	for j in rows + 2:
		for i in width - 1:
			var p := j * width + i
			for k: int in [p, p + width, p + 1, p + 1, p + width, p + width + 1]:
				tool.add_index(k)
	tool.generate_normals()
	var arrays := tool.commit_to_arrays()
	var index: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
	arrays[Mesh.ARRAY_INDEX] = index.slice((width - 1) * 6, index.size() - (width - 1) * 6)
	box.append(arrays)


## All round the ice: [place across, colour, is it ice (-1 = the painted edge), metres across].
func _row(q: float, s: float) -> Array[Array]:
	var thick := _thick(q)
	var usual: Color = track._tint(s, &"bed")
	var wall: Color = tint(q, track._tint(s, &"wall"))
	var trim: Color = track._tint(s, &"trim")
	var wide := half(clampf(q, 0.0, long))
	var top: Array[Array] = []
	var many := columns()
	for i in many:
		var a := 2.0 * i / (many - 1) - 1.0
		top.append([across(q, a, wide), tint(q, usual, a), 1.0, a * wide])
	var row: Array[Array] = []
	for way: float in [-1.0, 1.0]:
		var last := across(q, way, wide)
		var along := (last - across(q, way * 0.97, wide)).normalized()  # goes on outwards, up = away from the ice
		var up := Vector2(-along.y, along.x) * way
		var edge: Array[Array] = []
		for point: Array in [[0.0, 0.0, wall, 0.6], [0.10, 0.34, wall, 0.6], [0.10, 0.34, trim, -1.0], [0.13, 0.50, trim, -1.0], [0.26, 0.58, trim, -1.0], [0.40, 0.50, trim, -1.0], [0.44, 0.36, trim, -1.0],
				[0.44, 0.36, wall, 0.6], [0.40, -0.26, wall, 0.6]]:
			edge.append([last + along * float(point[0]) + up * float(point[1]) * thick, point[2], point[3], way * (wide + float(point[0]))])
		if way < 0.0:
			edge.reverse()
			row.append_array(edge)
			row.append_array(top)
		else:
			row.append_array(edge)
	# the back of the ice
	for k in range(many - 1, -1, -1):
		var a := 2.0 * k / (many - 1) - 1.0
		var side_ := (across(q, minf(a + 0.02, 1.0), wide) - across(q, maxf(a - 0.02, -1.0), wide)).normalized()
		row.append([across(q, a, wide) - Vector2(-side_.y, side_.x) * 0.30 * thick, wall, 0.6, a * wide])
	row.append(row[0].duplicate())
	return row
