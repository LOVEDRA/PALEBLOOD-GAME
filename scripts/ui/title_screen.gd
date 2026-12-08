extends Node3D

@onready var camera: Camera3D = $TitleCamera
@onready var start_btn: Button = $UI/MenuBox/StartHuntBtn
@onready var arena_btn: Button = $UI/MenuBox/BossRushBtn
@onready var quit_btn: Button = $UI/MenuBox/QuitBtn
@onready var clinic_holder: Node3D = $ClinicBackdrop

var time_passed: float = 0.0

func _ready() -> void:
	_load_clinic_backdrop()
	start_btn.grab_focus()
	start_btn.pressed.connect(_on_start_hunt)
	arena_btn.pressed.connect(_on_boss_rush)
	quit_btn.pressed.connect(_on_quit)

func _load_clinic_backdrop() -> void:
	var path = "res://assets/models/iosefka_clinic.glb"
	if ResourceLoader.exists(path):
		var scene = load(path)
		if scene:
			clinic_holder.add_child(scene.instantiate())

func _process(delta: float) -> void:
	time_passed += delta
	# Slow atmospheric camera drift across the 1st Floor Sickroom
	camera.position.x = sin(time_passed * 0.25) * 2.2
	camera.position.y = 2.6 + cos(time_passed * 0.35) * 0.15
	camera.look_at(Vector3(0.0, 1.3, -4.5), Vector3.UP)

func _on_start_hunt() -> void:
	get_tree().change_scene_to_file("res://scenes/clinic_room.tscn")

func _on_boss_rush() -> void:
	get_tree().change_scene_to_file("res://scenes/main.tscn")

func _on_quit() -> void:
	get_tree().quit()
