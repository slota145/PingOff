class_name HugsFoe
extends RefCounted
## One snowman that wants a hug (a giant too).

var kind := "plain"
var at := Vector2.ZERO
var way := Vector2.ZERO
var life := 1.0
var most := 1.0
var pace := 1.0
var r := 0.4
var worth := 1
var move := ""
var phase := 0.0
var turn := 0.0
var white := 0.0
## seconds: cannot walk (dances, sits in a bubble), walks slowly, is frozen
var held := 0.0
var slow := 0.0
var bubble := 0.0
var awake := true
var push := Vector2.ZERO
## power -> time from which it may meet it again
var spared: Dictionary[String, float] = {}
var gone := false
## the arms: 0..1
var hug := 0.0
var high := 0.0
# a giant
var giant := ""
var act := "walk"
var act_time := 0.0
var acts := 0
var number := 0
