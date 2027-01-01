extends "res://tests/test_base.gd"
## The shipyard and the special ships: parts, looks and what is remembered of them (save.gd, sea_look.gd, sea_yard.gd), the airship, the icebreaker,
## the dragon boat, ships that hide (sea_voyage.gd).

const STEP := 1.0 / 30.0


func _trip(ship: String, at := [60.0, 200.0, 0.0], parts := {}) -> SeaVoyage:
	var trip := SeaVoyage.new(ship, ["kaniek", "chef"], {"at": at}, 3, {}, parts)
	trip.storm.waits = 9999.0
	trip.kraken.state = "away"  # not at home
	trip.kraken.waits = 99999.0
	return trip


func _run_for(trip: SeaVoyage, seconds: float) -> void:
	for i in int(seconds / STEP):
		trip.step(STEP)


func run() -> void:
	_parts()
	_saved()
	_airship()
	_icebreaker()
	_rams()
	_hides()
	_dresses()
	await _window()


func _parts() -> void:
	var plain := _trip("galleon").me
	var better := _trip("galleon", [60.0, 200.0, 0.0], {"sail": 4.4, "guns": 0.4, "hull": 1.0}).me
	check(better.top > plain.top + 4.0, "better sails are faster")
	check(better.load_time < plain.load_time * 0.65, "better guns load faster")
	check(better.holds > plain.holds * 1.7, "a better hull holds more snow")
	var last := 0.0
	for ship: String in Catalog.SHIPS:
		check(int(Catalog.SHIPS[ship]) >= last, "%s is not cheaper than the one before" % ship)
		last = Catalog.SHIPS[ship]
	for what: String in Catalog.SEA_PARTS:
		check((Catalog.SEA_PARTS[what].prices as Array).size() == (Catalog.SEA_PARTS[what].gives as Array).size(), "%s: as many prices as levels" % what)
		check(tr("SEA_PART_" + what.to_upper()) != "SEA_PART_" + what.to_upper(), "%s has a name" % what)


func _saved() -> void:
	var save: Node = root.get_node("Save")
	save.coins = 1000
	check(save.buy_sea_part("guns") and int(save.sea.parts.guns) == 1 and save.coins == 920, "a part is bought")
	check(not save.sea_parts().is_empty(), "and gives something")
	check(save.buy_sea_look("boat", "sail", "dino") and save.sea.wear.boat.sail == "dino", "a sail is bought and on")
	check(not save.buy_sea_look("boat", "sail", "dino"), "nothing is paid twice")
	save.wear_sea_look("sloop", "sail", "dino")
	check(save.sea.wear.sloop.sail == "dino", "another ship may have it too")
	save.wear_sea_look("sloop", "flag", "sun")
	check(not save.sea.wear.sloop.has("flag"), "only what is ours")
	save.coins = 3
	check(not save.buy_sea_look("boat", "flag", "sun") and save.coins == 3, "not without coins")
	save.coins = 100000
	for what: String in Catalog.SEA_PARTS:
		while save.buy_sea_part(what):
			pass
		check(save.sea_part_price(what) == 0, "%s ends at the top" % what)
	var back: Dictionary = save._known_sea(JSON.parse_string(JSON.stringify(save.sea)))
	check(back.parts == save.sea.parts and back.looks == save.sea.looks and back.wear.boat.sail == "dino", "everything is there after reading it")
	var odd: Dictionary = save._known_sea({"parts": {"guns": 99, "nose": 3}, "looks": ["sail_cheese", 4, "flag_sun"], "wear": {"boat": {"sail": "cheese", "flag": "sun", "paint": 4}, "duck": {}, "sloop": 3}})
	check(int(odd.parts.guns) == 5 and odd.looks == ["flag_sun"] and odd.wear == {"boat": {"flag": "sun"}}, "nonsense is left out")


func _airship() -> void:
	var trip := _trip("airship")
	trip.me.sail = 1.0
	_run_for(trip, 8.0)
	check(trip.me.aloft(), "the airship flies")
	# straight over an island
	var id := "palm_a"
	for one: String in SeaChart.PLACES:
		if SeaChart.PLACES[one].model == "palm_a":
			id = one
	var place := SeaChart.at(id)
	var over := 0.0
	var high := 0.0
	trip.me.at = place + Vector2(0, -90)
	trip.me.yaw = 0.0
	for i in int(14.0 / STEP):
		trip.step(STEP)
		var near := trip.shore.off(trip.me.at)
		if float(near.far) < 0.0:
			over += STEP
			high = trip.me.lift if high == 0.0 else minf(high, trip.me.lift)
	check(over > 1.5 and high > float(SeaChart.shape("palm_a").height) * 0.8, "over the island, high enough (%.1f s, %.1f m)" % [over, high])
	trip.me.at = Vector2(60, 200)
	trip.me.sail = 0.0
	_run_for(trip, 10.0)
	check(trip.me.lift == 0.0, "at anchor it lies on the water")


func _icebreaker() -> void:
	var berg := ""
	for id: String in SeaChart.PLACES:
		if id.begins_with("berg"):
			berg = id
	for ship: String in ["galleon", "icebreaker"]:
		var place := SeaChart.at(berg)
		var trip := _trip(ship, [place.x, place.y - 60.0, 0.0])
		var broken := [0]
		trip.cracked.connect(func(_id: String, _at: Vector2) -> void: broken[0] += 1)
		trip.me.sail = 1.0
		_run_for(trip, 12.0)
		check(broken[0] == (1 if ship == "icebreaker" else 0), "%s and the iceberg" % ship)
		if ship == "icebreaker":
			check(trip.me.at.y > place.y, "right through it")
			trip.me.at = place + Vector2(300, 0)
			trip.time += SeaVoyage.ICE_BACK
			trip.step(STEP)
			check(float(trip.shore.off(place).far) < 0.0, "the ice grows again")


func _rams() -> void:
	var snow: Array[float] = []
	for ship: String in ["sloop", "viking"]:
		var trip := _trip(ship)
		var foe: SeaShip = trip.rivals.filter(func(one: SeaShip) -> bool: return one.kind == "bear")[0]
		foe.at = trip.me.at + trip.me.ahead() * 24.0
		foe.yaw = PI / 2.0
		trip.me.sail = 1.0
		trip.me.speed = trip.me.top
		for i in int(3.0 / STEP):
			trip.step(STEP)
			if foe.snow > 0.0:
				break
		snow.append(foe.snow)
	check(snow[1] > snow[0] * 2.0 and snow[0] > 0.0, "the dragon boat pushes much harder %s" % [snow])


func _hides() -> void:
	for kind: String in ["ghost", "shark"]:
		var trip := _trip("galleon")
		var foe: SeaShip = trip.rivals.filter(func(one: SeaShip) -> bool: return one.kind == kind)[0]
		foe.at = trip.me.at + trip.me.left() * 34.0
		foe.yaw = trip.me.yaw
		var seen := {"hid": 0, "shown": 0, "inside": 0}
		trip.hid.connect(func(_one: SeaShip) -> void: seen.hid += 1)
		trip.shown.connect(func(one: SeaShip) -> void:
			seen.shown += 1
			if float(trip.shore.off(one.at).far) < 0.0 or one.at.distance_to(trip.me.at) > SeaVoyage.FIGHT_END:
				seen.inside += 1)
		trip.rivals = [foe] as Array[SeaShip]
		trip.me.loaded = 1.0
		trip.fire()
		for i in int(60.0 / STEP):
			trip.step(STEP)
			trip.me.snow = 0.0
			foe.snow = minf(foe.snow, 2.0)
			trip.me.sail = 0.0
			if foe.state == "sail" and trip.me.loaded >= 1.0:
				trip.fire()
		check(seen.hid >= 3 and absi(seen.hid - seen.shown) <= 1, "%s hides and comes back (%s)" % [kind, seen])
		check(seen.inside == 0, "%s comes back on open water near by" % kind)
		check(foe.state == "fight", "%s is still in the battle" % kind)


## Every ship can wear everything.
func _dresses() -> void:
	for ship: String in Catalog.SHIPS:
		var written := SeaKit.written("ships", ship)
		for kind: String in Catalog.SEA_LOOKS:
			for id: String in Catalog.SEA_LOOKS[kind]:
				if not SeaLook.fits(ship, kind):
					continue
				if ship != "boat" and id != (Catalog.SEA_LOOKS[kind] as Dictionary).keys()[0]:
					continue
				var model := SeaKit.model("ship_" + ship)
				root.add_child(model)
				var made := SeaLook.dress(model, written, {kind: id})
				match kind:
					"sail":
						check(made.cloth.size() == 1, "%s: cloth %s" % [ship, id])
						check(not model.find_children("Sail*", "MeshInstance3D", true, false).is_empty() or model.find_child("Balloon", true, false) != null, "%s has cloth" % ship)
					"flag":
						check(made.flag.size() == 1, "%s: flag %s" % [ship, id])
					"figure":
						check(model.find_child("NewFigure", true, false) != null, "%s: figure %s" % [ship, id])
					"paint":
						check(model.find_child("Planks", true, false) != null, "%s: paint %s" % [ship, id])
				model.free()


func _window() -> void:
	var save: Node = root.get_node("Save")
	save.coins = 5000
	save.sea.ships = Catalog.SHIPS.keys()
	var yard: Control = load("res://scripts/ui/sea_yard.gd").new()
	yard.ship = "boat"
	root.add_child(yard)
	await process_frame
	for i in Catalog.SHIPS.size():
		for page: String in yard._pages():
			yard.open_page(page)
			if page != "parts":
				for id: String in (Catalog.SEA_LOOKS[page] as Dictionary).keys().slice(0, 2):
					yard._on_look(page, id)
					if yard._buy.visible:
						yard._on_buy()
				yard._on_look(page, "")
			await process_frame
		yard._other_ship(1)
		await process_frame
	check(yard.ship == "boat", "once round all ships")
	check((save.sea.looks as Array).size() >= 8, "bought in the window")
	yard.go_back()
	await process_frame
