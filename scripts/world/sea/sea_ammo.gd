class_name SeaAmmo
extends RefCounted
## What the guns can shoot. Everything is free and never runs out; a stronger shot takes longer to load.

const ORDER: Array[String] = ["ball", "triple", "giant", "rocket", "bubble", "kraken"]
## load = times as long to load, balls = from every gun (0 = one for the whole side), snow = on the ship it hits (each ball), wide = metres beside a ship that still
## count, slow = times as long in the air, high = height of its way, spread = metres between balls of one gun.
const KINDS: Dictionary[String, Dictionary] = {
	"ball": {"load": 1.0, "balls": 1, "snow": 1.0, "wide": 1.6, "slow": 1.0, "high": 1.0, "spread": 0.0, "size": 1.35},
	"triple": {"load": 1.25, "balls": 3, "snow": 0.45, "wide": 1.6, "slow": 1.0, "high": 1.15, "spread": 4.5, "size": 0.9},
	"giant": {"load": 1.75, "balls": 0, "snow": 1.5, "wide": 4.0, "slow": 1.45, "high": 1.5, "spread": 0.0, "size": 4.2},
	"rocket": {"load": 1.45, "balls": 1, "snow": 1.2, "wide": 3.0, "slow": 1.25, "high": 1.9, "spread": 0.0, "size": 1.0},
	"bubble": {"load": 2.0, "balls": 0, "snow": 0.5, "wide": 5.0, "slow": 1.6, "high": 0.8, "spread": 0.0, "size": 3.0},
	"kraken": {"load": 2.6, "balls": 0, "snow": 2.1, "wide": 6.0, "slow": 1.0, "high": 0.0, "spread": 0.0, "size": 1.0},
}
## What the others like to throw.
const RIVALS: Dictionary[String, String] = {"gull": "ball", "crab": "ball", "walrus": "ball", "bear": "giant", "fox": "triple", "octopus": "ball",
	"cake": "triple", "tub": "ball", "pumpkin": "giant", "turtle": "giant", "ghost": "ball", "shark": "triple"}
## The Kraken slaps for whoever has made friends with it: seconds until its arm comes down.
const CALL := 1.5
## A ship hangs in its bubble so long, and so much snow shakes off the masts when it drops back.
const FLOATS := 5.0
const DROPS := 1.5


static func after(kind: String, tamed := false) -> String:
	return ORDER[(ORDER.find(kind) + 1) % (ORDER.size() if tamed else ORDER.size() - 1)]


## Snow of one ball: a single big one carries what the whole side would.
static func snow(kind: String, guns: int) -> float:
	var one := float(KINDS[kind].snow)
	return one * (0.5 + 0.9 * guns) if kind in ["giant", "kraken"] else one
