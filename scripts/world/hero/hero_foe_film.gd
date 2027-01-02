class_name HeroFoeFilm
extends HeroFilm
## Two more films of the heroes: a great foe comes into the city, and it is beaten. The rules of the foe go on meanwhile, everybody else waits.

var who: HeroVillains.Villain
var ending := false


func begin_foe(who_: HeroVillains.Villain, ending_: bool, view_: HeroView, camera_: Camera3D) -> void:
	who = who_
	ending = ending_
	id = who.id
	view = view_
	game = view.game
	camera = camera_
	_far = camera.far
	spot = Vector3(who.at.x, 0, who.at.z)
	# the eye stands in the street on the side of the hero
	var off := game.body.at - spot
	ahead = Vector3(signf(off.x), 0, 0) if absf(off.x) > absf(off.z) else Vector3(0, 0, signf(off.z) if absf(off.z) > 0.01 else 1.0)
	side = Vector3(ahead.z, 0, -ahead.x)
	who.turn = atan2(ahead.x, ahead.z)
	_signal = MeshInstance3D.new()
	add_child(_signal)
	if ending:
		_add(VillainMachine.BOOM + 0.95, _show_falls)
		_add(HeroVillains.LAST - VillainMachine.BOOM - 0.95, _show_bye)
	else:
		_add(2.0, _show_comes)
		_add(HeroVillains.COMES - 2.0, _show_face)
	_open_shot()


## A lamp beside the eye: in the shade of the houses nobody would see the faces.
func _look(from: Vector3, to: Vector3, wide := 60.0) -> void:
	super(from, to, wide)
	if _lamp == null:
		_lamp = OmniLight3D.new()
		_lamp.light_color = Color("#fff1d6")
		_lamp.light_energy = 2.2
		_lamp.omni_range = 60.0
		_lamp.omni_attenuation = 0.6
		_lamp.shadow_enabled = false
		add_child(_lamp)
	_lamp.global_position = camera.global_position + Vector3(0, 6.0, 0) + side * 5.0


func step(delta: float) -> void:
	if not _done:
		game.villains.step(delta)
	super(delta)


## Whatever is left of it happens at once.
func skip() -> void:
	if not _done:
		game.villains.step(maxf(0.0, (HeroVillains.LAST if ending else HeroVillains.COMES) - who.time))
	super()


func _up() -> float:
	return 17.0 if who.flies() else 0.0


func _show_comes(t: float, k: float, _delta: float) -> void:
	if _at("sound", 0.0):
		said.emit("foe_comes", -3.0, 1.0)
	if who.flies():
		_look(spot + ahead * 34.0 + side * 4.0 + Vector3(0, 3.0, 0), spot + Vector3(0, lerpf(58.0, 30.0, smoothstep(0.1, 1.0, k)), 0), 66.0)
		return
	var shake := 0.5 * exp(-5.0 * (t - 1.5)) if t > 1.5 else 0.0
	_look(spot + ahead * lerpf(36.0, 31.0, k) + side * 5.0 + Vector3(0, 2.6, 0), spot + Vector3(0, lerpf(15.0, 9.0, smoothstep(0.4, 0.8, k)) if who.id == "mors" else 7.0, 0) + Vector3(0, shake * sin(t * 60.0), 0), 62.0)


func _show_face(t: float, k: float, _delta: float) -> void:
	var machine: VillainMachine = view.foes.machine
	if _at("name", 0.1):
		titled.emit("FOE_" + id.to_upper(), HeroVillains.KINDS[id].color)
		said.emit(HeroVillainView.LAUGH[id], -2.0, 1.0)
		machine.laugh()
	if _at("more", 1.0):
		machine.laugh()
	var face := machine.rider.global_position + Vector3(0, {"mors": 3.1, "frost": 4.6, "gull": 3.8}[id], 0)
	_look(face + ahead * lerpf(11.0, 9.0, k) + side * lerpf(-4.5, -2.5, k) * (0.2 if who.flies() else 1.0) + Vector3(0, 1.2, 0), face + Vector3(0, -0.5, 0) - side * 0.3 * sin(t), 50.0)


func _show_falls(t: float, k: float, _delta: float) -> void:
	if _at("sound", 0.0):
		said.emit("foe_deflate" if who.flies() else "foe_end", -3.0, 1.0)
	if _at("boom", VillainMachine.BOOM):
		shook.emit(120)
	var middle := spot + Vector3(0, _up() * 0.6 + 9.0, 0)
	_look(spot + ahead * lerpf(33.0, 40.0, k) + side * lerpf(-5.5, 5.5, k) + Vector3(0, 5.0, 0), middle + Vector3(0, 0.25 * sin(t * 50.0) * k, 0), 62.0)


func _show_bye(_t: float, k: float, _delta: float) -> void:
	var machine: VillainMachine = view.foes.machine
	if not is_instance_valid(machine) or not is_instance_valid(machine.rider):
		return
	if _at("name", 0.35):
		titled.emit("FOE_BYE", HeroVillains.KINDS[id].color)
		said.emit(HeroVillainView.LAUGH[id], -6.0, 1.25)
	var face := machine.rider.global_position + Vector3(0, 6.5, 0)
	_look(face + ahead * lerpf(25.0, 21.0, k) + side * 4.0 - Vector3(0, 4.0, 0), face, 56.0)
