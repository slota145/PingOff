extends "res://tests/test_base.gd"
## The close-up left in a hurry, the special trick on demand, and the present for lost coins.


func run() -> void:
	seed(3)
	change_scene_to_file(game.ENCLOSURE)
	await wait_frames(5)
	await _quick(current_scene)
	await _present()


## Leaving the close-up while the penguin is still jumping there, and its special trick on the button with the star.
func _quick(bay: Node) -> void:
	var who: Node3D = bay.residents[0]
	for i in 3:
		bay.start_care(who, "hand")
		await wait_frames(4 + 5 * i)
		bay.go_back()
		await wait_frames(25)
		check(bay.care.who == null and absf(who.position.y - bay.ground(who.position).height_at(who.position)) < 0.9, "left in the middle of the jump")
	bay.start_care(who, "hand")
	await wait_frames(40)
	check(bay.hud._number.visible, "the star waits in the close-up")
	while who.busy:
		await process_frame
	bay.hud._number.pressed.emit()
	await wait_frames(3)
	check(who.busy and who.doing == "signature", "its special trick")
	bay.go_back()
	await wait_frames(5)
	check(not bay.hud._number.visible, "and only there")


## The present for coins lost on the slide: once, and only for those who have played.
func _present() -> void:
	for eggs: int in [0, 4]:
		save.eggs = eggs
		save.sorry = false
		var before: int = save.coins
		for i in 2:
			change_scene_to_file(game.ENCLOSURE)
			await wait_frames(6)
		check(save.coins == before + (save.SORRY if eggs else 0), "a present of %d coins after %d eggs" % [save.coins - before, eggs])
