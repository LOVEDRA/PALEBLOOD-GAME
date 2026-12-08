extends Node3D

@onready var clinic_holder: Node3D = $ClinicModelHolder
@onready var player: CharacterBody3D = $Player
@onready var prompt_label: Label = $HUD/InteractPrompt
@onready var candles: Array = [$Candle1, $Candle2, $Candle3, $Candle4]

var door_pos: Vector3 = Vector3(0.0, 1.0, 8.2)
var flicker_time: float = 0.0

func _ready() -> void:
	var path = "res://assets/models/iosefka_clinic.glb"
	if ResourceLoader.exists(path):
		var scene = load(path)
		if scene:
			clinic_holder.add_child(scene.instantiate())

func _process(delta: float) -> void:
	flicker_time += delta
	for i in range(candles.size()):
		if candles[i]:
			candles[i].light_energy = 2.2 + sin(flicker_time * 7.0 + i * 1.9) * 0.35

	var dist = player.global_position.distance_to(door_pos)
	if dist <= 2.6:
		prompt_label.visible = true
		if Input.is_action_just_pressed("interact"):
			get_tree().change_scene_to_file("res://scenes/main.tscn")
	else:
		prompt_label.visible = false
