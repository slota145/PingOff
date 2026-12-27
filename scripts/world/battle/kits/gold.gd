extends BattleKitchen
## Gold: a golden ball that flashes where it ends; everybody near sees stars for a moment. The star: a golden ball as great as a small sun rolls
## over the arena, and its light protects the friends.

const THROW := {"snow": 8.5, "speed": 4.1, "load": 1.45, "pause": 0.36, "range": 8.4, "aim": "line",
	"throw": [{"do": "shots", "shot": {"look": "gold_orb", "fly": 12.5, "size": 0.30, "damage": 2.05, "push": 3.0}}]}
const STAR := {"need": 9.0, "aim": "line", "reach": 8.0, "long": 0.7, "blocks": [{"do": "shots", "at": 0.12, "shot": {"look": "gold_orb", "fly": 7.5, "size": 0.65, "grow": 1.25, "damage": 2.5, "heavy": true, "roll": true, "far": 18.0, "dizzy": 1.4}},
	{"do": "shield", "radius": 5.0, "seconds": 1.8}]}
const LOOKS := {"gold_orb": ["goldorb", 0.25, "roll", ["#ffffff"]]}
const SPLATS := {"gold_orb": [Color("#ffd84d"), "gold_ting", -13.0, 1.0]}
const CLIPS: Array[String] = ["gold_ting", "gold_sun"]
const THROW_SOUND: Array = ["throw", -13.0, 1.1]
const STAR_SOUND: Array = ["gold_sun", -3.0, 1.0]
const STAR_MOVE := "raise"
const FLASH := 1.75

## Where it has flashed, for the picture.
var _flash_at := Vector2.INF
var _sun: BattleShot
var _rays: MeshInstance3D
var _glow: MeshInstance3D
var _light: MeshInstance3D
var _stars: Array[MeshInstance3D] = []
var _age := 9.0
var _time := 0.0
var _glitter: CPUParticles3D


func burst(shot: BattleShot) -> void:
	if shot.look != "gold_orb" or shot.heavy:
		return
	_flash_at = shot.at
	for who in enemies():
		if who.at.distance_to(shot.at) < FLASH:
			battle._touch_with(who, {"dizzy": 1.2})


func step(_delta: float) -> void:
	_sun = null
	for shot in battle.shots:
		if shot.alive and shot.owner == me and shot.heavy:
			_sun = shot
	if _sun:
		for friend in friends():
			if friend.at.distance_to(_sun.at) < 3.0:
				friend.safe = maxf(friend.safe, 0.7)


## Rays from the middle, radius 1, in the X-Y plane; they fade outwards.
static func rays(count: int, half: float) -> ArrayMesh:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in count:
		var a := i * TAU / count
		var wide := half * (1.0 if i % 2 == 0 else 0.6)
		var long := 1.0 if i % 2 == 0 else 0.78
		for one: Array in [[Vector3.ZERO, 0.95], [Vector3(cos(a - wide), sin(a - wide), 0) * long, 0.0], [Vector3(cos(a + wide), sin(a + wide), 0) * long, 0.0]]:
			tool.set_color(Color(1, 1, 1, one[1]))
			tool.set_normal(Vector3.BACK)
			tool.add_vertex(one[0])
	return tool.commit()


func ready() -> void:
	if (field as BattleShows)._props.has("gold"):  # the old wall of ice is not needed any more
		(field as BattleShows)._props["gold"].hide()
		(field as BattleShows)._props.erase("gold")
	_rays = piece(rays(16, 0.11), BattleMeshes.film(Color("#ffe066")))
	_glow = piece(BattleMeshes.disc(0.0, 0.9, 28), BattleMeshes.film(Color(1.0, 0.85, 0.25, 0.75)))
	_light = piece(BattleMeshes.disc(0.0, 0.9, 28), BattleMeshes.film(Color(1.0, 0.86, 0.30, 0.8)))
	for i in 5:
		_stars.append(piece(BattleMeshes.star_shape(0.24, 0.04), BattleMeshes.film(Color("#fff3a8"))))
	_glitter = spray(BattleMeshes.star_shape(0.12, 0.03), 26, 0.8, 1.3, 2.6, 180.0, -1.0, 0.9)
	_glitter.color = Color("#ffe27a")


func show(delta: float) -> void:
	_time += delta
	_age += delta
	if _flash_at != Vector2.INF:
		_age = 0.0
		_light.position = spot3(_flash_at, 0.09)
		_glow.set_meta("at", _flash_at)
		_flash_at = Vector2.INF
	var sun := _sun != null and _sun.alive and _sun.heavy and not battle.over
	var flash := _age < 0.42
	_rays.visible = sun or flash
	_glow.visible = sun
	_light.visible = flash
	_glitter.emitting = sun
	for star in _stars:
		star.visible = flash
	if flash:
		var t := _age / 0.42
		var at: Vector2 = _glow.get_meta("at")
		_light.scale = Vector3(FLASH, 1, FLASH) * minf(1.0, 0.4 + t * 2.5)
		(_light.material_override as StandardMaterial3D).albedo_color.a = 0.9 * (1.0 - t)
		for i in 5:
			var out := Vector2.from_angle(i * TAU / 5.0 + 0.3) * FLASH * 0.75 * (1.0 - (1.0 - t) * (1.0 - t))
			_stars[i].position = spot3(at + out, 0.5 + 0.5 * sin(t * PI))
			_stars[i].basis = Basis(Vector3.RIGHT, -0.6) * Basis(Vector3.BACK, t * 3.0) * Basis.from_scale(Vector3.ONE * maxf(0.05, 1.3 * (1.0 - t)))
		if not sun:
			_rays.position = spot3(at, 0.6)
			_rays.basis = Basis(Vector3.RIGHT, -0.75) * Basis(Vector3.BACK, t * 0.8) * Basis.from_scale(Vector3.ONE * (0.6 + 1.6 * t))
			(_rays.material_override as StandardMaterial3D).albedo_color.a = 1.0 - t * t
	if sun:
		var size := _sun.radius
		var at := spot3(_sun.at, size)
		_rays.position = at + Vector3(0, -0.2, -size * 0.7)
		_rays.basis = Basis(Vector3.RIGHT, -0.75) * Basis(Vector3.BACK, _time * 0.9) * Basis.from_scale(Vector3.ONE * size * (2.5 + 0.15 * sin(_time * 12.0)))
		(_rays.material_override as StandardMaterial3D).albedo_color.a = 0.95
		_glow.position = spot3(_sun.at, 0.08)
		_glow.scale = Vector3(3.0, 1, 3.0)
		_glitter.position = at


static func move(what: String) -> PenguinMove:
	return gesture(what)
