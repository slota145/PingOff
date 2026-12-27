class_name FloeArena
extends RefCounted
## The three small arenas for teams and "everyone for oneself" (docs/references/floe_castle.jpg, floe_port.jpg, floe_candy.jpg): their ground and what
## stands where. Both halves are the same, turned by half a circle (x -> -x, z -> -z), so that both teams have equal chances. After a change:
## godot --headless --path . -s res://tools/floe/bake.gd

const MAPS: Array[String] = ["castle", "port", "candy"]
## The ground of the court and of the two bases.
const COURT := 1.2
const BASE := 2.4
## Middle of the base of the first team (blue); the other one is opposite.
const HOME := Vector2(-29, 0)
const HOME_WIDE := 9.5
const COURT_WIDE := Vector2(24, 19)
## Nobody gets farther than this.
const EDGE := Vector2(46, 28)
## The water in the middle: half sizes.
const POOL: Dictionary[String, Vector2] = {"castle": Vector2(7.5, 5.0), "port": Vector2(9.6, 5.6), "candy": Vector2(10.5, 10.5)}

## What there is of its own, like FloeLayout.KINDS; front = +z. [x, z, half x, half z, low, top, lean, thick]: a ramp that rises along x.
const KINDS: Dictionary[String, Dictionary] = {
	# castle
	"wall": {"parts": [[0.0, 0.0, 3.0, 1.2, 0.0, 3.0], [0.0, -1.05, 3.0, 0.18, 3.0, 3.75]]},
	"gate": {"parts": [[-2.35, 0.0, 0.65, 1.2, 0.0, 3.0], [2.35, 0.0, 0.65, 1.2, 0.0, 3.0], [0.0, 0.0, 3.0, 1.2, 2.45, 3.0], [0.0, -1.05, 3.0, 0.18, 3.0, 3.75]]},
	"tower": {"parts": [[0.0, 0.0, 2.3, -4.0, 9.0]]},
	"wall_ramp": {"parts": [[0.0, 0.0, 3.6, 1.2, 0.0, 1.5, 0.4167]]},
	"slide": {"parts": [[0.0, 0.0, 3.6, 0.95, 0.0, 1.55, -0.40, 0.4], [0.0, 1.0, 3.6, 0.12, 0.0, 1.95, -0.40, 0.9], [0.0, -1.0, 3.6, 0.12, 0.0, 1.95, -0.40, 0.9]], "push": 6.5},
	"snow_wall": {"parts": [[0.0, 0.0, 1.7, 0.6, 0.0, 1.35]]},
	"ice_cubes": {"parts": [[-0.75, 0.0, 0.72, 0.72, 0.0, 1.4], [0.8, 0.1, 0.72, 0.72, 0.0, 1.4], [0.0, 0.0, 0.7, 0.7, 1.4, 2.7]]},
	"ice_bridge": {"parts": [[-5.4, 0.0, 3.6, 1.9, 0.0, 0.625, 0.1736, 0.45], [5.4, 0.0, 3.6, 1.9, 0.0, 0.625, -0.1736, 0.45], [0.0, 0.0, 1.9, 1.9, 0.8, 1.25],
		[0.0, 1.85, 1.9, 0.14, 0.75, 1.95], [0.0, -1.85, 1.9, 0.14, 0.75, 1.95]]},
	"big_fountain": {"parts": [[0.0, 0.0, 2.0, -3.0, 1.6], [0.0, 0.0, 0.6, 1.6, 4.2]]},
	"banner": {"parts": [[0.0, 0.0, 0.15, 0.0, 3.4]], "thin": true},
	"base_wall": {"parts": [[0.0, 0.0, 1.9, 0.35, 0.0, 1.0]]},
	# port
	"base_wall_port": {"parts": [[0.0, 0.0, 1.9, 0.35, 0.0, 1.0]]},
	"galleon": {"parts": [[0.0, 0.0, 6.6, 2.3, -3.0, 1.5], [0.0, 2.2, 1.0, 0.14, 1.5, 2.2], [-5.0, 2.2, 1.4, 0.14, 1.5, 2.2], [5.0, 2.2, 1.4, 0.14, 1.5, 2.2],
		[0.0, -2.2, 1.0, 0.14, 1.5, 2.2], [-5.0, -2.2, 1.4, 0.14, 1.5, 2.2], [5.0, -2.2, 1.4, 0.14, 1.5, 2.2], [0.0, 0.0, 0.35, 1.5, 11.0]]},
	"plank": {"parts": [[0.0, 0.0, 2.7, 1.0, 0.0, 0.75, 0.2963, 0.25]]},
	"dock": {"parts": [[0.0, 0.0, 6.0, 1.7, 1.55, 1.8], [0.0, -1.6, 6.0, 0.12, 1.8, 2.6]]},
	"dock_ramp": {"parts": [[0.0, 0.0, 2.6, 1.7, 0.0, 0.9, 0.3462]]},
	"lookout": {"parts": [[0.0, 0.0, 2.0, 0.0, 7.5]]},
	"crates": {"parts": [[-0.62, 0.0, 0.6, 0.6, 0.0, 1.2], [0.64, 0.05, 0.6, 0.6, 0.0, 1.2], [0.0, 0.0, 0.6, 0.6, 1.2, 2.35]]},
	"barrels": {"parts": [[-0.6, 0.0, 0.58, 0.0, 1.3], [0.62, 0.1, 0.58, 0.0, 1.3], [0.0, 0.95, 0.55, 0.0, 1.3]]},
	"net": {"parts": [[0.0, 0.0, 1.9, 0.22, 0.0, 1.5]]},
	"rope": {"parts": [[0.0, 0.0, 0.8, 0.0, 0.85]]},
	# candy
	"base_wall_candy": {"parts": [[0.0, 0.0, 1.9, 0.35, 0.0, 1.0]]},
	"pot": {"parts": [[0.0, 0.0, 3.1, 0.0, 4.4]]},
	"ring": {"parts": [[0.0, 0.0, 6.2, -3.0, 0.8]]},
	"cookie": {"parts": [[0.0, 0.0, 3.0, 1.5, 0.0, 0.12, -0.0667, 0.4]]},
	"belt": {"parts": [[0.0, 0.0, 6.0, 1.7, 1.2, 1.8], [0.0, -1.62, 6.0, 0.14, 1.8, 2.5]], "push": 3.2},
	"belt_ramp": {"parts": [[0.0, 0.0, 2.6, 1.7, 0.0, 0.9, 0.3462]]},
	"candy_tower": {"parts": [[0.0, 0.0, 2.2, 0.0, 7.5]]},
	"jelly_cube": {"parts": [[0.0, 0.0, 1.05, 1.05, 0.0, 1.2]]},
	"choc_wall": {"parts": [[0.0, 0.0, 1.7, 0.45, 0.0, 1.5]]},
	"candy_ball": {"parts": [[0.0, 0.0, 0.9, 0.0, 1.7]]},
}

## [kind, x, z, turn in degrees, height above the ground or NAN]: only one half, the other one is the same turned round.
const CASTLE: Array[Array] = [
	["ice_bridge", 0, 0, 0, 1.2, true], ["big_fountain", 0, -3.6, 0, 0.0],
	# along the north: the walk on the wall from the blue base past a tower and the gate to the orange one
	["gate", 0, -17, 0], ["wall", -6, -17, 0], ["wall", 6, -17, 0], ["wall", -11.6, -15.4, 32], ["gate", -16.7, -12.2, 32], ["wall_ramp", -22.2, -8.8, 32],
	["wall", 11.6, -15.4, -32], ["gate", 16.7, -12.2, -32], ["wall_ramp", 22.2, -8.8, 148],
	["tower", -9.6, -20, 0], ["tower", 9.6, -20, 0],
	["slide", -9.2, -11.7, -58], ["slide", 9.2, -11.7, 238],
	["snow_wall", -13, -5, 55], ["snow_wall", 13, -5.5, 125], ["ice_cubes", -15, 2.5, 20], ["snow_wall", -9, 9.5, 20], ["ice_cubes", 3.5, -10.5, 10],
	["base_wall", -20.2, -4.6, 90], ["base_wall", -20.2, 4.6, 90],
	["banner", -34, -7.5, 60], ["banner", -37.6, -3, 80], ["banner", -37.6, 3, 100], ["banner", -34, 7.5, 120], ["banner", -20.4, -2.2, 90], ["banner", -20.4, 2.2, 90],
	["snow_wall", -25, 0, 90], ["heap", -33, -5.5, 0], ["heap", -32, 6.2, 0],
]
const PORT: Array[Array] = [
	["galleon", 0, 0, 22, 1.3, true], ["plank", -8.55, 3.45, 22],
	["dock", 0, -16.4, 0], ["dock_ramp", -8.5, -16.4, 0], ["dock_ramp", 8.5, -16.4, 180],
	["lookout", -14.5, -14.5, 30], ["lookout", 14.5, -14.5, -30], ["palm", -19.5, -11, 0], ["palm", 19.5, -10.5, 90], ["palm", 4.5, 12.8, 40],
	["crates", -14, -4, 25], ["barrels", -12.5, 7.5, 0], ["crates", 9.5, -9.8, 70], ["net", -17, 3.2, 80], ["barrels", 15, -4.5, 60], ["rope", -7.5, -10.5, 0], ["net", -5, 14, 10],
	["base_wall_port", -20.2, -4.6, 90], ["base_wall_port", -20.2, 4.6, 90],
	["banner", -34, -7.5, 60], ["banner", -37.6, -3, 80], ["banner", -37.6, 3, 100], ["banner", -34, 7.5, 120], ["banner", -20.4, -2.2, 90], ["banner", -20.4, 2.2, 90],
	["crates", -25, 0, 90], ["barrels", -33, -5.5, 0], ["rope", -32, 6.2, 0],
]
const CANDY: Array[Array] = [
	["pot", 0, 0, 0, 0.8, true], ["ring", 0, 0, 0, 0.0, true],
	["cookie", -8.6, 0, 0, 1.0], ["cookie", -5.0, -7.4, -56, 1.0], ["cookie", 5.0, -7.4, 236, 1.0],
	["belt", 0, -16.4, 0], ["belt_ramp", -8.5, -16.4, 0], ["belt_ramp", 8.5, -16.4, 180],
	["candy_tower", -14.5, -14.5, 30], ["candy_tower", 14.5, -14.5, -30],
	["jelly_cube", -14, -5, 25], ["jelly_cube", -13, 6.5, 60], ["jelly_cube", 11.5, -10, 10], ["choc_wall", -16.5, 1.5, 85], ["choc_wall", 16, -5, 110], ["choc_wall", -7, 13, 15],
	["candy_ball", -9.5, -12.5, 0], ["candy_ball", 5.4, -13.0, 0], ["candy_ball", -17.5, 8.5, 0],
	["base_wall_candy", -20.2, -4.6, 90], ["base_wall_candy", -20.2, 4.6, 90],
	["banner", -34, -7.5, 60], ["banner", -37.6, -3, 80], ["banner", -37.6, 3, 100], ["banner", -34, 7.5, 120], ["banner", -20.4, -2.2, 90], ["banner", -20.4, 2.2, 90],
	["choc_wall", -25, 0, 90], ["candy_ball", -33, -5.5, 0], ["jelly_cube", -32, 6.2, 0],
]
const THINGS: Dictionary[String, Array] = {"castle": CASTLE, "port": PORT, "candy": CANDY}
## Where launchers and drinks grow back: [x, z, height over the sea], half of them; the first of every map is a chest in the middle or up high.
const TREATS: Dictionary[String, Array] = {
	"castle": [[0, -17, 4.2], [0, 0, 2.6], [-12, 0, 1.2], [-6, -7.5, 1.2], [-17, 7, 1.2], [6, -14, 1.2], [-13.8, -14, 4.2]],
	"port": [[0, -16.2, 3.0], [2.6, 0.9, 2.8], [-15, 0, 1.2], [-10, -8, 1.2], [-16, 8, 1.2], [6.5, -12, 1.2], [-3.4, 1.6, 2.8]],
	"candy": [[0, -16.2, 3.0], [0, -4.6, 0.8], [-13, 0.8, 1.2], [-11, -8.5, 1.2], [-16, 4.5, 1.2], [7, -12.5, 1.2], [-4.4, 1.6, 0.8]],
}


static func inside(p: Vector2) -> float:
	var warp := p * (1.0 + 0.012 * sin(p.angle() * 14.0))
	var court := (1.0 - (warp / (COURT_WIDE + Vector2(0, 2.6))).length()) * 20.0
	var home := HOME_WIDE + 1.6 - minf(warp.distance_to(HOME), warp.distance_to(-HOME))
	return maxf(court, home)


## [height, ground], as FloeShape.at()
static func at(map: String, p: Vector2) -> Array:
	var land := inside(p)
	var sand := map != "castle"
	var ground := FloeLand.Ground.SAND if sand else FloeLand.Ground.SNOW
	var home := minf(p.distance_to(HOME), p.distance_to(-HOME))
	# the bases are higher; a broad ramp leads down to the court
	var high := lerpf(BASE, COURT, clampf((absf(p.x) - 17.2) / -4.2 + 1.0, 0.0, 1.0)) if absf(p.x) > 17.0 and absf(p.y) < 3.4 else BASE if home < HOME_WIDE else COURT
	if absf(p.x) > 21.2 and absf(p.y) < 3.4:
		high = BASE
	elif home < HOME_WIDE:
		ground = FloeLand.Ground.WOOD
	var pool := (1.0 - (p / POOL[map]).length() * (1.0 + 0.03 * sin(p.angle() * 6.0))) * minf(POOL[map].x, POOL[map].y)
	if map == "candy":  # the river runs north and south into the sea
		pool = maxf(pool, minf(2.6 + 0.4 * sin(p.y * 0.7) - absf(p.x - 0.8 * sin(p.y * 0.35)), 20.0) if absf(p.y) > 8.0 else -9.0)
	elif map == "port":
		pool = maxf(pool, 3.6 + 0.4 * sin(p.y * 0.6) - absf(p.x + 0.9 * sin(p.y * 0.3)) if absf(p.y) > 5.0 else -9.0)
	if pool > -1.2:
		high = lerpf(high, -1.6, smoothstep(-0.4, 0.9, pool))
	if land < 1.2:
		high = lerpf(-2.6, high, smoothstep(-0.8, 0.8, land))
	return [high, ground]


## Puts everything there, both halves.
static func build(land: FloeLand) -> Array[Dictionary]:
	var out_: Array[Dictionary] = []
	for thing: Array in THINGS[land.map]:
		var kind: String = thing[0]
		var at_ := Vector2(thing[1], thing[2])
		var lift: float = thing[4] if thing.size() > 4 else NAN
		for half in 1 if thing.size() > 5 else 2:
			var where := at_ if half == 0 else -at_
			var base := _floor(kind, where) if is_nan(lift) else lift
			FloeLayout.put(land, out_, kind, where, deg_to_rad(float(thing[3])) + (PI if half else 0.0), base)
			out_[-1].team = 0 if where.x < 0.0 else 1
	return out_


## The height of the ground a thing stands on; not of the slope next to it.
static func _floor(kind: String, at_: Vector2) -> float:
	if kind == "wall_ramp":
		return COURT
	if kind.begins_with("base_wall") or kind == "banner" or minf(at_.distance_to(HOME), at_.distance_to(-HOME)) < HOME_WIDE - 1.0:
		return BASE
	return COURT


static func treats(map: String) -> Array[Vector3]:
	var out_: Array[Vector3] = []
	for one: Array in TREATS[map]:
		out_.append(Vector3(one[0], one[2], one[1]))
		if absf(one[0]) + absf(one[1]) > 0.1:
			out_.append(Vector3(-one[0], one[2], -one[1]))
	return out_


## Where penguins of a team come back.
## Where everybody starts and comes back when each plays alone: all round the arena, nobody next to anybody.
const ALONE: Array[Vector2] = [Vector2(-29, 1), Vector2(29, -1), Vector2(-15, 9), Vector2(15, -9), Vector2(-15, -7), Vector2(15, 7), Vector2(-8, 13), Vector2(8, -13)]


static func homes(team: int) -> Array[Vector2]:
	var out_: Array[Vector2] = []
	for one: Vector2 in [Vector2(-30, -3), Vector2(-30, 3), Vector2(-27.5, -5.5), Vector2(-27.5, 5.5), Vector2(-34, 0), Vector2(-28.5, 0)]:
		out_.append(one if team == 0 else -one)
	return out_
