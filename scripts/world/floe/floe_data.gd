class_name FloeData
extends Resource
## The shape of the island, calculated once by tools/floe/bake.gd (assets/floe/land.res): a grid of points one metre apart.

@export var heights := PackedFloat32Array()
## Which place is nearest (FloeLand.PLACES), for the colours and the names.
@export var zones := PackedByteArray()
## What the ground is made of: FloeLand.Ground.
@export var grounds := PackedByteArray()
