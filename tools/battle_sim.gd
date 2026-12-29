extends RefCounted
## The work of battle_balance.gd (its own file: autoloads exist only after the start).

const STEP := 1.0 / 30.0
## All arenas in turn, or one: -- 60 species 11 2.
var arenas: Array[BattleArena] = []
var _turn := 0
var arena: BattleArena:
	get:
		_turn += 1
		return arenas[_turn % arenas.size()]
var all: Array[String] = []


func run(rounds: int, what: String, only := 0) -> void:
	for number in BattleArena.numbers():
		if only in [0, number]:
			arenas.append(BattleArena.new(number))
	all.assign(Catalog.THROWS.keys())
	if what in ["all", "species"]:
		_against(rounds)
	if what in ["all", "child"]:
		for little: bool in [true, false]:
			for level: float in [0.0, 2.0, 5.0, 8.0]:
				_child(rounds * 4, level, little)
		_career(rounds)


## Every species in a team with two others chosen by chance, against three chosen by chance.
func _against(rounds: int) -> void:
	var sums: Dictionary[String, PackedFloat32Array] = {}
	var styles: Dictionary[String, PackedFloat32Array] = {}
	var time := 0.0
	var gaps := {}
	var zero := 0
	var count := 0
	for species in all:
		sums[species] = PackedFloat32Array([0, 0, 0, 0, 0, 0])
	for turn in rounds * all.size() / 6:
		# everybody plays equally often: a shuffled deck
		if _deck.size() < 6:
			_deck = all.duplicate()
			_deck.shuffle()
		var six := _deck.slice(0, 6)
		_deck = _deck.slice(6)
		var battle := BattleRound.new(arena, six.slice(0, 3), six.slice(3), 0.55, 0.55, false)
		_play(battle)
		for who in battle.fighters:
			var sum := sums[who.species]
			for i in 6:
				sum[i] += [float(who.team == battle.winner), 1.0, who.hits, float(who.falls), float(who.taken), float(who.stars)][i]
		time += battle.time
		var gap := absi(battle.team_fish(0) - battle.team_fish(1))
		gaps[gap] = gaps.get(gap, 0) + 1
		zero += int(mini(battle.team_fish(0), battle.team_fish(1)) == 0)
		count += 1
		battle.close()
	print("species      style      wins  snow  falls fish stars")
	for species in all:
		var s := sums[species]
		print("%-12s %-10s %3d%%  %4.1f  %4.2f  %4.1f  %4.2f" % [species, Catalog.THROWS[species], roundi(s[0] / s[1] * 100.0), s[2] / s[1], s[3] / s[1], s[4] / s[1], s[5] / s[1]])
		var style := Catalog.THROWS[species]
		if not styles.has(style):
			styles[style] = PackedFloat32Array([0, 0, 0, 0, 0, 0])
		for i in 6:
			styles[style][i] += s[i]
	print("--- styles")
	for style: String in styles:
		var s := styles[style]
		print("%-10s %3d%%  %4.1f  %4.2f  %4.1f  %4.2f" % [style, roundi(s[0] / s[1] * 100.0), s[2] / s[1], s[3] / s[1], s[4] / s[1], s[5] / s[1]])
	var keys := gaps.keys()
	keys.sort()
	print("%d rounds, mean %.0f s, a team without fish at the end %.1f%%, difference: %s" % [count, time / count, 100.0 * zero / count,
		", ".join(keys.map(func(key: int) -> String: return "%d: %d%%" % [key, roundi(100.0 * gaps[key] / count)]))])

var _deck: Array[String] = []


func _play(battle: BattleRound) -> void:
	while not battle.over and battle.time < 240.0:
		battle.step(STEP)


## A child: runs straight to the nearest fish, taps the button now and then, and the star when it shines.
## little: stands still half of the time looking around and taps seldom.
class Child:
	var little := false
	var dream := 0.0
	var tap := 1.0
	var way := PackedVector2Array()
	var think := 0.0
	var step := 0

	func play(battle: BattleRound, delta: float) -> void:
		var who := battle.fighters[0]
		think -= delta
		if think <= 0.0:
			think = 0.4
			var best := battle.arena.hole + Vector2(-3, 0)
			var least := INF
			for one in battle.fishes:
				if one.lying() and one.at.distance_to(who.at) < least:
					least = one.at.distance_to(who.at)
					best = one.at
			way = battle.arena.way(who.at, best)
			step = 1
		while step < way.size() and who.at.distance_squared_to(way[step]) < 0.16:
			step += 1
		who.want = (way[step] - who.at).normalized() if step < way.size() else Vector2.ZERO
		if little:
			dream -= delta
			if dream < -1.4:
				dream = randf_range(0.8, 2.0)
			if dream > 0.0:
				who.want = Vector2.ZERO
		tap -= delta
		if tap <= 0.0:
			tap = randf_range(1.6, 3.6) if little else randf_range(0.7, 1.6)
			if who.gadget.charge >= 1.0 and randf() < 0.5:
				battle.use_gadget(who)
			var aim := battle.easy_aim(who, who.star >= 1.0)
			if who.star >= 1.0:
				battle.use_star(who, aim, aim.length())
			else:
				battle.throw(who, aim, aim.length())


func one_child(species: String, level: float, little := false) -> BattleRound:
	var others: Array[String] = all.duplicate()
	others.erase(species)
	others.shuffle()
	var battle := BattleRound.new(arena, [species, others[0], others[1]], others.slice(2, 5), Catalog.battle_skill(level), Catalog.BATTLE_FRIENDS)
	var child := Child.new()
	child.little = little
	while not battle.over and battle.time < 240.0:
		child.play(battle, STEP)
		battle.step(STEP)
	return battle


func _child(rounds: int, level: float, little: bool) -> void:
	var won := 0
	var fish := 0
	var falls := 0
	var time := 0.0
	for turn in rounds:
		var battle := one_child(all[turn % all.size()], level, little)
		won += int(battle.winner == 0)
		fish += battle.fighters[0].taken
		falls += battle.fighters[0].falls
		time += battle.time
		battle.close()
	print(("a little child" if little else "a child") + ", level %2.0f: wins %d%%, %.1f fish, %.1f times a snowman, %.0f s" % [level, 100 * won / rounds, float(fish) / rounds, float(falls) / rounds, time / rounds])


## Rounds one after another with the level going up and down.
func _career(rounds: int) -> void:
	var wins := PackedInt32Array()
	wins.resize(20)
	var levels := PackedFloat32Array()
	levels.resize(20)
	var children := maxi(8, rounds / 3)
	for turn in children:
		var level: float = Save._known_battle(null).level
		for i in 20:
			var battle := one_child(all.pick_random(), level)
			wins[i] += int(battle.winner == 0)
			levels[i] += level
			level = Save.next_level(level, battle.winner == 0)
			battle.close()
	var line := ""
	for i in range(0, 20, 5):
		var sum := 0
		for k in 5:
			sum += wins[i + k]
		line += "  %d-%d: %d%% (level %.1f)" % [i + 1, i + 5, 100 * sum / children / 5, levels[i + 4] / children]
	print("a career of 20 rounds:" + line)
