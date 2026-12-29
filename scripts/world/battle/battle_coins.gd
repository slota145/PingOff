class_name BattleCoins
extends MultiMeshInstance3D
## Fish coins that jump out of something and roll over the snow (a safe, the yeti's chest).

const COINS := 110
const FALL := -13.0

class Coin:
	var at: Vector3
	var speed: Vector3
	var turn: Vector3
	var age := 9.0
	var long := 1.0

var _coins: Array[Coin] = []
var _next := 0


func _init() -> void:
	multimesh = MultiMesh.new()
	multimesh.transform_format = MultiMesh.TRANSFORM_3D
	multimesh.mesh = BattleMeshes._merge(BattleModel.make("fishcoin"))
	multimesh.instance_count = COINS
	multimesh.visible_instance_count = 0
	custom_aabb = AABB(Vector3(-16, -1, -12), Vector3(32, 12, 24))
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	for i in COINS:
		_coins.append(Coin.new())


## front: where to, about.
func throw(from: Vector3, front: Vector3, count: int, strong := 1.0) -> void:
	for i in count:
		var coin := _coins[_next]
		_next = (_next + 1) % COINS
		coin.at = from
		coin.speed = (front.rotated(Vector3.UP, randf_range(-1.1, 1.1)) * randf_range(1.2, 3.4) + Vector3(0, randf_range(3.8, 7.0), 0)) * strong
		coin.turn = Vector3(randf() * TAU, randf() * TAU, randf_range(6.0, 13.0))
		coin.age = 0.0
		coin.long = randf_range(1.1, 1.6) * (1.5 if strong > 1.0 else 1.0)


func _process(delta: float) -> void:
	var shown := 0
	for coin in _coins:
		if coin.age >= coin.long:
			continue
		coin.age += delta
		coin.speed.y += FALL * delta
		coin.at += coin.speed * delta
		if coin.at.y < 0.16 and coin.speed.y < 0.0:
			coin.at.y = 0.16
			coin.speed *= Vector3(0.6, -0.42, 0.6)
		var size := 0.62 * clampf((coin.long - coin.age) * 5.0, 0.01, 1.0)
		multimesh.set_instance_transform(shown, Transform3D(Basis(Vector3.UP, coin.turn.y + coin.age * 3.0) * Basis(Vector3.RIGHT, coin.turn.x + coin.age * coin.turn.z * clampf(absf(coin.speed.y), 0.1, 1.0)) * Basis.from_scale(Vector3.ONE * size), coin.at))
		shown += 1
	multimesh.visible_instance_count = shown
