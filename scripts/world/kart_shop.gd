extends Node3D
## The workshop where a kart gets its looks (docs/references/kart_workshop.jpg): the kart turns on the platform, a tap puts something on it at once,
## what is not bought yet is only tried on.

const EYE := Vector3(0, 2.7, 8.2)
const FLOOR := -0.25
const LOOK_AT := Vector3(0, 0.55, 0)

@onready var camera: Camera3D = %Camera
@onready var hud: KartShopHud = %Hud

var car: KartCar
## What is tried on: kind and id, "" = nothing.
var tried := ["", ""]
var _table: Node3D
var _mechanic: Penguin
var _driver: Penguin
var _turn := 0.6
var _spin := 0.35
var _held := false
var _age := 0.0
var _next_joy := 6.0
var _run := 0.0
var _blast := 0.0


func _ready() -> void:
	ShaderWarm.run()
	Game.music.play("kart_song")
	var room := KartLook.room()
	add_child(room)
	_table = room.find_child("Turntable", true, false) as Node3D
	if _table == null:
		_table = Node3D.new()
		room.add_child(_table)
	_light()
	_mechanic = Slide._penguin("mechanic" if Penguin.SHAPES.has("mechanic") else "kaniek")
	add_child(_mechanic)
	_mechanic.position = Vector3(3.5, FLOOR, 0.9)
	_mechanic.rotation.y = -0.35
	hud.back_pressed.connect(go_back)
	hud.tapped.connect(try_on)
	hud.bought.connect(buy)
	hud.car_chosen.connect(_on_car)
	hud.kind_changed.connect(_drop)
	hud.turned.connect(func(by: float) -> void:
		_held = true
		_spin = by * 6.0
		_turn += by * 0.012)
	hud.let_go.connect(func() -> void: _held = false)
	_build()
	hud.show_kind("wheel")
	_mechanic.trick("wave")


func _light() -> void:
	var air := WorldEnvironment.new()
	var look := Environment.new()
	look.background_mode = Environment.BG_COLOR
	look.background_color = Color("#6fa6d8")
	look.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	look.ambient_light_color = Color("#d3e2fb")
	look.ambient_light_energy = 0.62
	air.environment = look
	add_child(air)
	var sun := DirectionalLight3D.new()
	sun.rotation = Vector3(-1.05, 0.35, 0)
	sun.light_color = Color("#fff1d6")
	sun.light_energy = 0.85
	sun.light_specular = 0.3
	sun.shadow_enabled = Game.shadows()
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL
	sun.directional_shadow_max_distance = 26.0
	add_child(sun)


## The kart as it would look with what is tried on.
func _build() -> void:
	var look := Save.kart_look(Save.kart.car)
	if tried[0] != "":
		look[tried[0]] = tried[1]
	if car:
		_driver.get_parent().remove_child(_driver)
		car.queue_free()
	else:
		var species: String = load("res://scripts/world/kart.gd").favourite
		_driver = Slide._penguin(species if species in Save.penguins else Save.penguins[0])
		var shape: Dictionary = Penguin.SHAPES[_driver.species]
		_driver.scale = Vector3.ONE * clampf(KartActor.TALL / (float(shape.head_z) + float(shape.head)), 0.72, 1.45)
	car = KartCar.make(Save.kart.car, look)
	car.snow = Color(1, 1, 1, 0)
	_table.add_child(car)
	car.seat().add_child(_driver)


func _on_car(id: String) -> void:
	if not Save.has_kart(id):
		return
	Save.kart.car = id
	Save.save_game()
	tried = ["", ""]
	_build()
	_puff(Color.WHITE)
	Sounds.play(self, Catalog.KART_HORNS.get(id, "kart_horn"), -6.0)
	hud.refresh(tried)


## A tap on a card: "" takes this kind off.
func try_on(kind: String, id: String) -> void:
	if Save.has_look(kind, id):
		tried = ["", ""]
		Save.dress_kart(Save.kart.car, kind, id)
		_joy(id != "")
	else:
		tried = [kind, id]
	_build()
	_show(kind, id)
	hud.refresh(tried)


## The big button: what is tried on belongs to the player.
func buy() -> void:
	if tried[0] == "" or Catalog.KART_LOOKS[tried[0]][tried[1]] < 0:
		return
	if not Save.buy_look(tried[0], tried[1]):
		hud.too_poor()
		_mechanic.trick("wave")
		return
	var kind: String = tried[0]
	var id: String = tried[1]
	tried = ["", ""]
	Save.dress_kart(Save.kart.car, kind, id)
	_build()
	_show(kind, id)
	hud.refresh(tried)
	Sounds.play(self, "kart_upgrade", -3.0)
	Sounds.play(self, "success", -6.0)
	Buzz.go(60, 0.6)
	_joy(true)
	for color: Color in [Color("#ff5f6d"), Color("#ffd23c"), Color("#5fd0ff")]:
		Puff.burst(self, _table.global_position + Vector3(0, 1.2, 0), 16, 90.0, 5.0, color, 0.09, 0.9)


## What was only tried on does not stay when the player looks at something else.
func _drop() -> void:
	if tried[0] != "":
		tried = ["", ""]
		_build()
		hud.refresh(tried)


## Turns the kart so that the new thing can be seen.
func _show(kind: String, id: String) -> void:
	car.bounce(0.9)
	_puff(KartLook.PAINTS.get(id, Color.WHITE) if kind == "paint" else Color("#fff3c4"))
	Sounds.play(self, {"paint": "kart_spray", "sticker": "bubble_pop", "smoke": "kart_boost"}.get(kind, "kart_wrench"), -7.0)
	_spin = 0.35
	if kind == "smoke":
		_run = 4.0 if id != "" else 0.0
	elif id == "jets":
		_blast = 1.6
		Sounds.play(self, "kart_boost", -9.0)
	var to: float = {"wheel": 0.95, "paint": 0.6, "sticker": 0.75, "tail": 2.35, "smoke": 2.2}[kind]
	var from := _turn
	to = from + angle_difference(from, to)
	var tween := _table.create_tween()
	tween.tween_method(func(t: float) -> void:
		if not _held:
			_turn = t, from, to, 0.55).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)


func _puff(color: Color) -> void:
	Puff.burst(self, _table.global_position + Vector3(0, 0.7, 0), 22, 90.0, 4.0, color, 0.10, 0.6)


func _joy(big: bool) -> void:
	_mechanic.trick("hop" if big else "wave")
	if big:
		_driver.quack()


func _process(delta: float) -> void:
	_age += delta
	if not _held:
		_spin = lerpf(_spin, 0.35, 1.0 - exp(-1.6 * delta))
		_turn += _spin * delta
	_table.rotation.y = _turn
	_run = maxf(0.0, _run - delta)
	car.speed = lerpf(car.speed, 9.0 if _run > 0.0 else 0.0, 1.0 - exp(-4.0 * delta))
	_blast = maxf(0.0, _blast - delta)
	car.boost = lerpf(car.boost, 1.0 if _blast > 0.0 else 0.0, 1.0 - exp(-8.0 * delta))
	if _age > _next_joy:
		_next_joy = _age + randf_range(5.0, 9.0)
		_mechanic.trick(["wave", "flap", "hop"].pick_random())
	# on narrow screens a step back, on wide ones the same height
	camera.position = EYE + Vector3(0.10 * sin(_age * 0.4), 0, 0)
	camera.look_at(LOOK_AT)


func go_back() -> void:
	if hud.close_window():
		return
	Game.go(Game.KART)


func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_GO_BACK_REQUEST and is_node_ready():
		go_back()


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_cancel"):
		get_viewport().set_input_as_handled()
		go_back()
