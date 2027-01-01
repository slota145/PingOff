class_name SeaStorm
extends RefCounted
## Storms, the rules without any picture: now and then one comes up on the horizon. Who sails into it rides over mountains of water for a minute: up it goes
## slowly, down it goes fast, over the tops the ship flies. Nothing can be lost; a rainbow with gold waits at the end. Who keeps away is left alone.

## On the horizon.
signal seen
## The ship is in the middle of it.
signal came
## It is over; coins = 0 when the player was never in it.
signal gone(coins: int)
## The ship has come down on the water after a flight; strong: 0..1
signal slammed(strong: float)
## Fast down a wave.
signal surfed

const FIRST := 60.0
const WAIT := Vector2(190.0, 280.0)
const LONG := 60.0
## It waits for the player on the horizon so long.
const STAYS := 70.0
const RADIUS := 155.0
const FAR := 240.0
const DRIFT := 6.0
const FADE := 7.0
const COINS := 60
const COIN := 2
const GIFT := 15
const SLAM := 2
const FALL := 13.0
## So strong while the Kraken plays (sea_kraken.gd).
const KRAKEN := 0.5

## away, near, in, over, kraken
var state := "away"
var at := Vector2.ZERO
var power := 0.0
var waits := FIRST
## The clock of the waves, as it is drawn.
var clock := 0.0
var flights := 0
var _high := 0.0
var _rise := 0.0
var _last := 0.0
var _air := 0.0
var _rides := false
var _rows := 0.0
var _gifts := 0.0
var _fast := 0.0


func _init() -> void:
	SeaWaves.storm = Vector4(0, 0, RADIUS, 0)


func step(trip: SeaVoyage, delta: float) -> void:
	var me := trip.me
	waits -= delta
	match state:
		"away":
			if waits <= 0.0:
				if trip.foe or trip.shore.off(me.at, 30.0).far < 25.0:
					waits = 5.0  # not in a battle and not beside an island
				else:
					begin(me, trip.random.randf_range(-0.6, 0.6))
		"near":
			power = minf(1.0, power + delta / FADE)
			at = at.move_toward(me.at, DRIFT * delta)
			if at.distance_to(me.at) < RADIUS * 0.62 and not trip.foe:
				state = "in"
				waits = LONG
				_rows = 1.0
				_gifts = 9.0
				came.emit()
			elif waits <= 0.0:
				state = "over"
				waits = 0.0
		"in":
			power = minf(1.0, power + delta / FADE)
			at = at.lerp(me.at, 1.0 - exp(-1.2 * delta))
			_lay(trip, delta)
			if waits <= 0.0:
				state = "over"
				gone.emit(COINS)
		"kraken":  # dark clouds and some waves while it plays
			power = move_toward(power, KRAKEN, delta / FADE * 1.5)
			at = at.lerp(me.at, 1.0 - exp(-1.2 * delta))
		"over":
			power = maxf(0.0, power - delta / FADE)
			if power <= 0.0:
				state = "away"
				waits = trip.random.randf_range(WAIT.x, WAIT.y)
	SeaWaves.storm = Vector4(at.x, at.y, RADIUS, smoothstep(0.0, 1.0, power))
	_ride(me, delta)


## A storm comes up in front of the ship, turned aside by so much.
func begin(me: SeaShip, aside := 0.0) -> void:
	state = "near"
	waits = STAYS
	power = 0.0
	at = (me.at + me.ahead().rotated(aside) * FAR).clamp(SeaChart.EDGE.position, SeaChart.EDGE.end)
	SeaWaves.way = me.ahead().rotated(0.3)  # its waves come from the front
	seen.emit()


## The Kraken brings its own weather.
func take(there: Vector2) -> void:
	if state == "away":
		power = 0.0
		at = there
	state = "kraken"


func release() -> void:
	if state == "kraken":
		state = "over"


## Away with it, without a word (somebody goes ashore).
func stop(random: RandomNumberGenerator) -> void:
	if state != "away":
		state = "away"
		waits = random.randf_range(WAIT.x, WAIT.y)
	power = 0.0
	SeaWaves.storm = Vector4(at.x, at.y, RADIUS, 0)


## Coins swim over the waves in front of the ship, and now and then a chest comes up from the deep.
func _lay(trip: SeaVoyage, delta: float) -> void:
	if waits < 6.0:
		return
	_rows -= delta
	_gifts -= delta
	var me := trip.me
	if _rows <= 0.0:
		_rows = 4.5
		var bend := trip.random.randf_range(-0.35, 0.35)
		for i in 5:
			trip.drop("gold", me.at + me.ahead().rotated(bend * (0.4 + i * 0.15)) * (38.0 + i * 8.0), COIN)
	if _gifts <= 0.0:
		_gifts = 17.0
		trip.drop("gift", me.at + me.ahead().rotated(trip.random.randf_range(-0.25, 0.25)) * 58.0, GIFT)


## Gravity: down a wave the ship gets faster, over a top it flies.
func _ride(me: SeaShip, delta: float) -> void:
	var rough := SeaWaves.rough(me.at)
	if me.aloft():  # far over the waves
		rough = 0.0
	me.rough = rough
	_fast -= delta
	if rough < 0.03 or delta <= 0.0:
		me.surf = move_toward(me.surf, 0.0, delta * 4.0)
		me.high = NAN
		me.air = 0.0
		_rides = false
		return
	var ahead := me.ahead() * 6.0
	var slope := (SeaWaves.height(me.at + ahead, clock) - SeaWaves.height(me.at - ahead, clock)) / 12.0
	if me.sail > 0.1:
		me.surf += -slope * (24.0 if slope < 0.0 else 0.0 if me.numbers.has("steam") else 7.0) * delta  # up hardly slower, down much faster
	me.surf = clampf(me.surf - me.surf * 0.38 * delta, -1.5, 11.0)
	if me.surf > 5.5 and _fast <= 0.0:
		_fast = 5.0
		surfed.emit()
	var water := SeaWaves.lie(me.at, me.yaw, me.numbers.long, me.numbers.wide, clock).x
	if not _rides:
		_rides = true
		_high = water
		_last = water
		_rise = 0.0
	var climbs := clampf((water - _last) / delta, -12.0, 12.0)
	_last = water
	_rise -= FALL * delta
	_high += _rise * delta
	if _high <= water:
		var hit := climbs - _rise
		if _air > 0.28 and hit > 3.0:
			flights += 1
			slammed.emit(clampf((hit - 3.0) / 7.0, 0.0, 1.0))
		_air = 0.0
		_high = water
		_rise = maxf(_rise, climbs)
	else:
		_air += delta
	me.high = _high
	me.air = _air
