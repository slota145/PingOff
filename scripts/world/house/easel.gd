extends Furniture
## The easel: every visit ends with a new picture: a fish, a penguin, a rainbow.

const PAINTING := preload("res://assets/shaders/painting.gdshader")
const SIZE := Vector2(0.86, 0.96)
const ROWS := 7.0

var _canvas: Node3D
var _arts: Array[Node3D] = []
var _looks: Array[ShaderMaterial] = []
var _brush: Node3D
var _brush_at: Transform3D
var _now := 0
## How much of the picture is there, 0..1, and how fast it grows.
var _done := 1.0
var _quick := 0.3
var _hand := 0.0


func setup() -> void:
	stay = Vector2(7.5, 9.0)
	_canvas = node("Canvas")
	_brush = node("Brush")
	_brush_at = _brush.transform
	for i in 3:
		_arts.append(node("Art%d" % i))
		var look := ShaderMaterial.new()
		look.shader = PAINTING
		look.set_shader_parameter("rows", ROWS)
		look.set_shader_parameter("size", SIZE)
		look.set_shader_parameter("done", 1.0)
		(_arts[i] as MeshInstance3D).set_surface_override_material(0, look)
		_looks.append(look)
		_arts[i].visible = i == 0


func live(delta: float) -> void:
	var painting := _done < 1.0
	_hand = move_toward(_hand, 1.0 if painting else 0.0, delta * 3.5)
	if painting:
		_done = minf(_done + _quick * delta, 1.0)
		_looks[_now].set_shader_parameter("done", _done)
		if _done >= 1.0:
			_finished()
	if _hand <= 0.0:
		_brush.transform = _brush_at.translated(Vector3(0, 0.015 * maxf(0.0, sin(time * 0.9) - 0.7) * absf(sin(time * 14.0)), 0))
		return
	var row := minf(floorf(_done * ROWS), ROWS - 1.0)
	var u := clampf(_done * ROWS - row, 0.0, 1.0)
	u = 1.0 - u if int(row) % 2 == 1 else u
	var tip := Vector3((u - 0.5) * SIZE.x, SIZE.y * (1.0 - (row + 0.5) / ROWS) + 0.05 * sin(time * 30.0), 0.05)
	tip = _canvas.transform * tip
	var work := Transform3D(Basis.from_euler(Vector3(0.0, -1.05, -0.25)), tip)
	_brush.transform = _brush_at.interpolate_with(work, smoothstep(0.0, 1.0, _hand))


## An empty canvas and the next picture.
func paint(seconds: float) -> void:
	if _done < 1.0:
		_quick = maxf(_quick, 1.0 / seconds)
		return
	_arts[_now].hide()
	_now = (_now + 1) % 3
	_done = 0.0
	_quick = 1.0 / seconds
	_looks[_now].set_shader_parameter("done", 0.0)
	_arts[_now].show()
	Sounds.play(self, "brush", -11.0, 1.1)


func _finished() -> void:
	Sounds.play(self, "success", -12.0, 1.1)
	for i in 5:
		twinkle(_canvas.transform * Vector3(randf_range(-0.5, 0.5), randf_range(0.1, 1.0), 0.15), 0.18)
	for who in guests():
		who.trick("hop")
		MenuBay.hearts(house, who, 3)


func arrive(_who: Resident, _slot: Node3D) -> void:
	paint(4.2)


func at_work(who: Resident, _slot: Node3D, t: float, delta: float) -> void:
	if _done < 1.0:
		who.wings = 0.40 + 0.16 * sin(t * 11.0)
		who.lean = Vector2(0.05, 0.08 * sin(t * 3.0))
		if fmod(t, 1.3) < delta:
			Sounds.play(self, "brush", -17.0, randf_range(1.0, 1.3))
	else:
		who.wings = move_toward(who.wings, 0.0, delta * 2.0)
		who.lean = who.lean.move_toward(Vector2.ZERO, delta)


func leave(who: Resident, _slot: Node3D) -> void:
	who.wings = 0.0
	who.lean = Vector2.ZERO


func play() -> void:
	paint(1.8)  # the brush can do it alone
	super()
