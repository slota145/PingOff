class_name HugsShot
extends RefCounted
## Something thrown, fallen or lying about: a snowball, a boomerang, a fish on its way, a puddle of cocoa, a wave of music.

## ball, own, spike, back, roll, rocket, fish, bolt, cocoa, wave
var kind := "ball"
var power := ""
var at := Vector2.ZERO
var from := Vector2.ZERO
var goal := Vector2.ZERO
var way := Vector2.ZERO
var pace := 9.0
var time := 0.0
var last := 2.0
var r := 0.3
var hurt := 1.0
var pierce := 0
var bounce := 0
var frost := false
var met: Dictionary[HugsFoe, bool] = {}
var high := 0.6
var grand := false
var mighty := false
var who := ""
var gone := false
var beat := 0.0
