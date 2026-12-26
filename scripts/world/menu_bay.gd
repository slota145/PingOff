class_name MenuBay
extends Node3D
## The snowy bay behind the menu: Kaniek and his friends. Tapping a penguin makes it do a trick.

const HEART := preload("res://assets/icons/heart.svg")

@onready var kaniek: Penguin = %Kaniek
@onready var camera: Camera3D = %Camera
@onready var _sun: DirectionalLight3D = %Sun

var _time := 0.0
var _camera_rest: Transform3D


func _ready() -> void:
	_camera_rest = camera.transform
	Game.quality_changed.connect(_on_quality_changed)
	_on_quality_changed()
	for penguin in penguins():
		penguin.snow = Save.snow(penguin.species)
		Wear.dress(penguin, Save.worn(penguin.species))
		penguin.tapped.connect(hearts.bind(self, penguin, 5))


func _process(delta: float) -> void:
	_time += delta
	camera.position = _camera_rest.origin + Vector3(sin(_time * 0.25) * 0.10, sin(_time * 0.4) * 0.03, 0)


func penguins() -> Array[Penguin]:
	var out: Array[Penguin] = []
	out.assign(find_children("*", "Penguin", false))
	return out


func _unhandled_input(event: InputEvent) -> void:
	var click := event as InputEventMouseButton  # a finger acts as the mouse
	if click == null or not click.pressed or click.button_index != MOUSE_BUTTON_LEFT:
		return
	var nearest: Penguin = null
	for penguin in penguins():
		if penguin.hit(camera, click.position) and (nearest == null or penguin.position.z > nearest.position.z):
			nearest = penguin
	if nearest:
		nearest.poke()


## Little hearts over a penguin.
static func hearts(parent: Node3D, penguin: Penguin, count: int) -> void:
	for i in count:
		var heart := Sprite3D.new()
		heart.texture = HEART
		heart.pixel_size = 0.0022
		heart.billboard = BaseMaterial3D.BILLBOARD_ENABLED
		heart.position = penguin.position + Vector3(randf_range(-0.35, 0.35), penguin.touch_height * 1.9, 0.3)
		parent.add_child(heart)
		var tween := heart.create_tween()
		tween.tween_property(heart, "position", heart.position + Vector3(randf_range(-0.4, 0.4), randf_range(0.6, 1.1), 0), 1.1) \
			.set_delay(i * 0.07).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_QUAD)
		tween.parallel().tween_property(heart, "modulate:a", 0.0, 0.5).set_delay(0.6 + i * 0.07)
		tween.tween_callback(heart.queue_free)


func _on_quality_changed() -> void:
	_sun.shadow_enabled = Game.shadows()
