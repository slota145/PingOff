class_name Buddy
extends Pet
## What the animals of the snow (crab, seal, bear, fox, hare...) have in common: parts that glide from pose to pose, blinking eyes, a mind of
## its own (whim), an eye for penguins, and quiet places at the edge of the bay. Every animal draws its poses in pose().


## A part of the model with its rest place: pose() sets the goals every frame, the part glides there.
class Limb:
	var node: Node3D
	var rest: Transform3D
	var turn := Vector3.ZERO
	var shift := Vector3.ZERO
	var size := Vector3.ONE
	var to_turn := Vector3.ZERO
	var to_shift := Vector3.ZERO
	var to_size := Vector3.ONE

	func _init(of: Node3D) -> void:
		node = of
		rest = of.transform

	func forget() -> void:
		to_turn = Vector3.ZERO
		to_shift = Vector3.ZERO
		to_size = Vector3.ONE

	## At once, without gliding.
	func put(new_turn: Vector3, new_shift: Vector3) -> void:
		turn = new_turn
		to_turn = new_turn
		shift = new_shift
		to_shift = new_shift

	func settle(k: float) -> void:
		turn = turn.lerp(to_turn, k)
		shift = shift.lerp(to_shift, k)
		size = size.lerp(to_size, k)
		node.transform = Transform3D(rest.basis * Basis.from_euler(turn).scaled_local(size), rest.origin + shift)


const SNOW := Color("#f6fbff")
## With more animals than this on the snow, the others doze at the edges by turns.
const AWAKE := 7

## What it does now and for how many seconds already; afterwards comes a new idea.
var doing := "idle"
var clock := 0.0
var lasts := 2.0
var walked := 0.0
## 0 standing .. 1 walking, smoothed.
var pace := 0.0
## open, shut or happy.
var eyes := "open"
## The penguin it looks at, follows or sits by. It may be gone any time (sent to the igloo): always ask is_instance_valid first.
var friend: Resident
## The quickness of the parts: more for sudden moves.
var quick := 14.0
## How fast it walks (metres in a second).
var gait := 0.8
var whole: Limb
var body: Limb
var head: Limb
var limbs: Array[Limb] = []
var _eye: Array[Node3D] = []
var _shut: Array[Node3D] = []
var _eye_rest: Array[Transform3D] = []
var _blink := 2.0
var _delta := 0.0
var _then := "idle"
var _then_lasts := 2.0
var _gaze := Vector2.ZERO
var _gaze_to := Vector2.ZERO
var _next_gaze := 0.0
var _crowded := 0.0
var _again := false
var _after := 0.0
var _mound: MeshInstance3D
## Its turn to doze, because so many others are up.
var _dozing := false
var _aside := Vector3.ZERO
var _look_aside := randi() % 4
# the present flight
var _sky: Curve3D
var _flown := 0.0
var _wind := 0.0
var _wind_most := 2.0
var _alarmed := false
## Leaning into a turn in the air.
var bank := 0.0


func setup() -> void:
	whole = limb("")
	body = limb("Body")
	for side: String in ["L", "R"]:
		_eye.append(model.find_child("Eye" + side))
		_shut.append(model.find_child("Shut" + side))
		_eye_rest.append(_eye[-1].transform)
		for mesh: Node3D in [_eye[-1], _shut[-1]]:  # nobody sees the shadow of an eye
			if mesh is GeometryInstance3D:
				(mesh as GeometryInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	parts()
	var land := randi() % enclosure.map.banks.size()
	position = nook(land)
	rotation.y = randf_range(-0.6, 0.6)
	lasts = randf_range(0.5, 3.0)
	pose(0.0)
	_show(1.0)


## The part of this name; an empty name = the whole animal.
func limb(called: String) -> Limb:
	var one := Limb.new(model.find_child(called) as Node3D if called != "" else model)
	limbs.append(one)
	return one


# --- every animal has its own ---

func parts() -> void:
	head = limb("Head")


## Sets the goals of the parts for this moment (they were all forgotten before).
func pose(_step: float) -> void:
	pass


## An idea for the next minute.
func whim() -> void:
	rest_somewhere()


## The trick for the player.
func trick() -> void:
	pass


## How it spends the time when there are too many up on the snow.
func doze() -> void:
	rest_somewhere("rest", 28.0)


## High over the snow: nobody is in its way there, and it is in nobody's way (birds and things that float).
func aloft() -> bool:
	return false


## Leaves what it was doing: things used for it disappear.
func leave(_what: String) -> void:
	pass


## May the crowd move it now?
func patient() -> bool:
	return doing in ["idle", "look", "rest", "sit"]


# --- life ---

func begin(what: String, seconds: float) -> void:
	leave(doing)
	_way = PackedVector3Array()
	doing = what
	clock = 0.0
	lasts = seconds
	eyes = "open"
	quick = 14.0
	swimmer = aloft()
	if _mound:
		_mound.hide()


## Goes there and then does something.
func go_and(to: Vector3, speed: float, what := "idle", seconds := 2.0) -> void:
	begin("walk", 30.0)
	_then = what
	_then_lasts = seconds
	go(to, speed)


func play() -> void:
	if leaping():
		_again = true
		return
	trick()


func leap(to: Vector3, seconds := 0.8) -> void:
	begin("leap", 9.0)
	super(to, seconds)


func _process(delta: float) -> void:
	_delta = delta
	super(delta)
	if leaping():
		clock += delta
	if unseen or not visible or not _on_screen():
		return
	for one in limbs:
		one.forget()
	pace = move_toward(pace, 1.0 if going() else 0.0, delta * 5.0)
	_look_round(delta)
	pose(delta)
	_show(1.0 - exp(-quick * delta))


## The camera sees it, or nearly.
func _on_screen() -> bool:
	var camera := enclosure.camera
	var at := camera.global_transform.affine_inverse() * global_position
	var half := camera.get_viewport().get_visible_rect().size
	var high := tan(deg_to_rad(camera.fov) / 2.0) * -at.z
	return at.z < 1.0 and absf(at.y) < high + 1.6 and absf(at.x) < high * half.x / maxf(half.y, 1.0) + 1.6


func live(delta: float) -> void:
	clock += delta
	if doing == "fly":
		_soar(delta)
		return
	if doing == "leap":
		land()
	elif going():
		if watching() and doing != "swim":
			begin("look", 1.5)
			return
		walked += step(delta)
		settle_down(delta)
	elif doing == "walk":
		begin(_then, _then_lasts)
	elif doing == "follow":
		_follow()
	elif clock > lasts:
		if watching():
			begin("look", 1.5)
		elif doing in ["idle", "look", "rest", "sit"]:
			_dozing = not _dozing and _too_many()
			if _dozing:
				doze()
			else:
				whim()
		else:
			begin("idle", randf_range(0.6, 1.8))
	_make_room(delta)


## On the snow, whatever the height of the corners of its way.
func settle_down(delta: float) -> void:
	position.y = lerpf(position.y, enclosure.map.height_at(position), 1.0 - exp(-12.0 * delta))


## Down from a leap.
func land() -> void:
	puff(10)
	begin("idle", 0.6)
	if _again:
		_again = false
		trick()


## Enough animals are up and about.
func _too_many() -> bool:
	if enclosure.pets.size() <= AWAKE:
		return false
	var up := 0
	for pet in enclosure.pets:
		if pet != self and pet is Buddy and not (pet as Buddy)._dozing and not (pet as Buddy).aloft():
			up += 1
	return up >= AWAKE


## An egg or a care is going on: it stays where it is and watches.
func watching() -> bool:
	return enclosure.egg.active or is_instance_valid(enclosure.care.who)


func rest_somewhere(what := "rest", seconds := 8.0) -> void:
	go_and(nook(enclosure.map.land_at(position)), gait, what, randf_range(0.7, 1.3) * seconds)


## A place at the edge of the snow, away from the others and from the busy places.
func nook(land_number: int) -> Vector3:
	var map := enclosure.map
	var best := position
	var most := -INF
	for i in 14:
		var at := map.random_place(land_number)
		var good := randf() * 0.6
		for k in 8:
			good += 0.0 if map.is_free(at + Vector3(cos(k * PI / 4.0), 0, sin(k * PI / 4.0)) * 0.6) else 0.16
		var near := 1.6
		for who in enclosure.residents:
			near = minf(near, who.position.distance_to(at))
		for pet in enclosure.pets:
			if pet != self:
				near = minf(near, pet.position.distance_to(at))
		good += near * 1.4
		if enclosure.pets.size() > AWAKE:  # the middle is for the penguins
			good += minf(at.distance_to(Enclosure.CARE_SPOT), 7.0) * 0.14
		if at.distance_to(Enclosure.CARE_SPOT) < 2.0 or map.banks.any(func(bank: PackedVector3Array) -> bool: return bank[0].distance_to(at) < 0.9) \
				or (not map.climb.is_empty() and map.climb[0].distance_to(at) < 0.9):
			good -= 1.2
		if good > most:
			most = good
			best = at
	return best


## Penguins do not look where they go: it moves aside.
func _make_room(delta: float) -> void:
	if swimmer:
		return
	_look_aside += 1
	if _look_aside % (12 if unseen else 4) == 0:  # looking at everybody costs time
		_aside = Vector3.ZERO
		for who in enclosure.residents:
			if not who.away and who.visible:
				_aside += _push(who.position, 0.34 + radius * 0.75)
		for pet in enclosure.pets:
			if pet != self and not pet.swimmer:
				_aside += _push(pet.position, (pet.radius + radius) * 0.75)
	var away := _aside
	var free := enclosure.map.is_free(position) or doing == "swim"
	if going() and doing != "swim" and away != Vector3.ZERO:
		var to := position + away.limit_length(1.0) * delta * 0.7
		if enclosure.map.is_free(to):
			position = to
	_crowded = _crowded + delta if not free or (away != Vector3.ZERO and not going()) else 0.0
	if _crowded > 0.5 and not free and (going() or patient()):  # something has been put here
		_crowded = 0.0
		leap(enclosure.map.free_near(position))
	elif _crowded > 0.5 and patient() and not watching():
		_crowded = 0.0
		go_and(nook(enclosure.map.land_at(position)), gait * 1.3, "look", 2.0)


func _push(other: Vector3, near: float) -> Vector3:
	var gap := position - other
	if absf(gap.y) > 0.6:
		return Vector3.ZERO
	gap.y = 0.0
	var far := gap.length()
	return gap / maxf(far, 0.01) * (near - far) / near if far < near else Vector3.ZERO


# --- flying ---

## Flies through these points (the first one is here, the last one where it lands) and then does something.
func soar(points: PackedVector3Array, speed: float, what := "idle", seconds := 2.0) -> void:
	begin("fly", 60.0)
	_then = what
	_then_lasts = seconds
	swimmer = true
	_alarmed = enclosure.egg.active
	_sky = Curve3D.new()
	_sky.bake_interval = 0.1
	for i in points.size():
		var along := (points[mini(i + 1, points.size() - 1)] - points[maxi(i - 1, 0)]) / 6.0
		_sky.add_point(points[i], -along, along)
	_flown = 0.0
	_wind = 0.5
	_wind_most = speed


## Over there in an arc, over the heads of the penguins.
func fly_to(to: Vector3, speed: float, what := "idle", seconds := 2.0, high := 2.1) -> void:
	var up := clampf(position.distance_to(to) * 0.8, 0.8, high)
	soar([position, position.lerp(to, 0.25) + Vector3(0, up * 0.85, 0), position.lerp(to, 0.7) + Vector3(0, up, 0), to + Vector3(0, 0.25, 0), to], speed, what, seconds)


## Metres to the end of the flight.
func left_to_fly() -> float:
	return _sky.get_baked_length() - _flown


func _soar(delta: float) -> void:
	if enclosure.egg.active and not _alarmed:  # no tricks in front of the egg
		fly_to(nook(enclosure.map.land_at(position)), _wind_most, "look", 3.0)
		return
	_alarmed = enclosure.egg.active
	var left := left_to_fly()
	_wind = move_toward(_wind, clampf(left * 1.7, 0.45, _wind_most), delta * (3.0 if left > 1.5 else 8.0))
	_flown += _wind * delta
	if left <= _wind * delta:
		position = _sky.get_point_position(_sky.point_count - 1)
		bank = 0.0
		touch_down()
		return
	var next := _sky.sample_baked(_flown, true)
	var way := next - position
	position = next
	var level := Vector2(way.x, way.z).length()
	if level > 0.001 and level > absf(way.y) * 0.25:
		var turn := angle_difference(rotation.y, atan2(way.x, way.z)) * (1.0 - exp(-7.0 * delta))
		rotation.y += turn
		bank = lerpf(bank, clampf(-turn / maxf(delta, 0.001) * 0.32, -0.7, 0.7), 1.0 - exp(-6.0 * delta))


## The end of a flight.
func touch_down() -> void:
	begin(_then, _then_lasts)
	if not swimmer:
		puff(6)


# --- penguins ---

## Those strolling or standing near by hop.
func hop_up(far: float, count := 5) -> void:
	if watching() or enclosure.building:
		return
	for who in enclosure.residents:
		if count > 0 and who.position.distance_to(position) < far and who.walking() and who.toy == "" and who != enclosure._slide_user \
				and not is_instance_valid(who.carried) and not who.busy:
			count -= 1
			var to := position - who.position
			who.stop()
			who.steps.append({"trick": "hop"})
			who.steps.append({"face": atan2(to.x, to.z)})
			who.steps.append({"trick": ["hop", "flap"].pick_random()})



## Sits by a sleeping one, or walks after somebody for a while. False when nobody fits.
func visit() -> bool:
	var map := enclosure.map
	var here := map.land_at(position)
	var near := enclosure.residents.filter(func(who: Resident) -> bool:
		return who.on_ground() and enclosure.island.at(who.position) == null and map.land_at(who.position) == here)
	near.shuffle()
	for who: Resident in near:
		if who.stance == "nap":
			for angle: float in [1.4, -1.4, 0.8, -0.8]:
				var side := who.rotation.y + angle
				var at := who.position + Vector3(sin(side), 0, cos(side)) * (0.62 + radius)
				if map.is_free(at):
					friend = who
					go_and(at, gait, "rest", 7.0)
					return true
	if near.is_empty():
		return false
	friend = near[0]
	begin("follow", randf_range(5.0, 9.0))
	return true


func _follow() -> void:
	if clock > lasts or not is_instance_valid(friend) or not friend.on_ground() or watching():
		begin("look", 1.5)
		return
	_after -= _delta
	if _after > 0.0 or friend.position.distance_to(position) < 1.25:
		return
	_after = 0.5
	# a new way is a new walk, but the time of following goes on
	var left := lasts - clock
	var back := (position - friend.position).normalized() * 0.95
	go(friend.position + back, gait * 1.25)
	clock = 0.0
	lasts = left


## The eyes and the head go to penguins near by, to the player, or anywhere.
func _look_round(delta: float) -> void:
	_next_gaze -= delta
	if _next_gaze <= 0.0:
		_next_gaze = randf_range(0.9, 2.6)
		var turn := randf_range(-0.7, 0.7)
		var roll := randf()
		if watching():
			var at := enclosure.egg.position if enclosure.egg.active else enclosure.care.who.position
			turn = _angle_to(at)
		elif is_instance_valid(friend) and friend.position.distance_to(position) < 3.0 and roll < 0.6:
			turn = _angle_to(friend.position)
		elif roll < 0.4:
			turn = wrapf(-facing(), -PI, PI)
		elif roll < 0.8:
			friend = null
			for who in enclosure.residents:
				if who.position.distance_to(position) < 2.6 and (friend == null or randf() < 0.4):
					friend = who
			if friend:
				turn = _angle_to(friend.position)
		_gaze_to = Vector2(clampf(turn, -0.95, 0.95), randf_range(-0.12, 0.1))
	_gaze = _gaze.lerp(_gaze_to * (0.35 if going() else 1.0), 1.0 - exp(-6.0 * delta))


## The way its nose points.
func facing() -> float:
	return rotation.y


func _angle_to(at: Vector3) -> float:
	return wrapf(atan2(at.x - position.x, at.z - position.z) - facing(), -PI, PI)


## Turns to the player for a trick.
func face_player(delta: float, angle := 0.0) -> void:
	rotation.y = lerp_angle(rotation.y, angle, 1.0 - exp(-7.0 * delta))


# --- drawing ---

func _show(k: float) -> void:
	for one in limbs:
		one.settle(k)
	_blink -= _delta
	if _blink < -0.13:
		_blink = randf_range(1.5, 5.0)
	var open := eyes == "open" and _blink > 0.0
	for i in 2:
		_eye[i].visible = open
		_shut[i].visible = not open
		if not open:
			var turn := Basis.IDENTITY if eyes != "happy" else Basis(Vector3.BACK, PI)
			_shut[i].transform = Transform3D(_eye_rest[i].basis * turn, _eye_rest[i].origin)


## Did this moment of the present doing pass just now?
func passed(moment: float) -> bool:
	return clock >= moment and clock - _delta < moment


## 0..1 between two moments, smoothly.
func span(from: float, to: float) -> float:
	return smoothstep(from, to, clock)


## Up between a and b, down between c and d.
func hump(a: float, b: float, c: float, d: float) -> float:
	return smoothstep(a, b, clock) * (1.0 - smoothstep(c, d, clock))


## The whole animal turned round a point at this height, which moves by shift.
func tumble(turn: Vector3, height: float, shift := Vector3.ZERO) -> void:
	var middle := Vector3(0, height, 0)
	whole.put(turn, middle + shift - Basis.from_euler(turn) * middle)


func say(clip: String, volume := -9.0, pitch := 1.0) -> void:
	if not unseen:
		Sounds.play(self, clip, volume, pitch * randf_range(0.96, 1.05))


## Glittering specks thrown from a point in the space of the animal, in a direction of that space.
func glitter(at: Vector3, amount: int, color: Color, speed := 1.5, way := Vector3.UP, spread := 60.0, time_ := 0.9, fall := -2.0, size := 0.025) -> void:
	if not unseen:
		Puff.burst(enclosure, position + basis * at, amount, spread, speed, color, size, time_, basis * way, fall)


func puff(amount: int, at := Vector3.ZERO, speed := 2.0) -> void:
	if not unseen:
		Puff.burst(enclosure, position + at + Vector3(0, 0.06, 0), amount, 65.0, speed, SNOW, 0.035, 0.6)


## A heap of snow round something dug in.
func mound(size: float, forward := 0.0) -> void:
	if _mound == null:
		_mound = MeshInstance3D.new()
		_mound.mesh = _heap()
		add_child(_mound)
	_mound.show()
	_mound.position.z = forward
	_mound.scale = Vector3(size, size * 0.8, size)


## A ring of lumps with a hollow in the middle.
static func _heap() -> ArrayMesh:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	var rows := [[0.35, 0.05], [0.62, 0.26], [0.95, 0.17], [1.25, -0.06]]
	const AROUND := 14
	for row: Array in rows:
		for i in AROUND:
			var a := TAU * i / AROUND
			var lump := 1.0 + 0.13 * sin(a * 3.0 + 0.5) + 0.07 * sin(a * 5.0)
			tool.add_vertex(Vector3(cos(a) * row[0] * lump, float(row[1]) * lump, sin(a) * row[0] * lump))
	for j in rows.size() - 1:
		for i in AROUND:
			var k := (i + 1) % AROUND
			for index: int in [j * AROUND + i, (j + 1) * AROUND + k, j * AROUND + k, j * AROUND + i, (j + 1) * AROUND + i, (j + 1) * AROUND + k]:
				tool.add_index(index)
	tool.generate_normals()
	var mesh := tool.commit()
	var look := StandardMaterial3D.new()
	look.albedo_color = Color("#eef5fd")
	look.roughness = 0.9
	mesh.surface_set_material(0, look)
	return mesh
