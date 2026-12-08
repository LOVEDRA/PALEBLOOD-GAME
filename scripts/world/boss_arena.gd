extends Node3D

@onready var arena_holder: Node3D = $ArenaModelHolder
@onready var player: CharacterBody3D = $Player
@onready var boss: CharacterBody3D = $BossGascoigne
@onready var hp_bar: ProgressBar = $HUD/PlayerBars/HPBar
@onready var stam_bar: ProgressBar = $HUD/PlayerBars/StaminaBar
@onready var form_label: Label = $HUD/PlayerBars/WeaponFormLabel
@onready var boss_hp_bar: ProgressBar = $HUD/BossBars/BossHPBar
@onready var boss_pos_bar: ProgressBar = $HUD/BossBars/BossPostureBar
@onready var banner_label: Label = $HUD/ResultBanner
@onready var retry_label: Label = $HUD/RetryPrompt
@onready var lanterns: Array = [$Lantern1, $Lantern2, $Lantern3, $Lantern4]

var t: float = 0.0
var fight_over: bool = false

func _ready() -> void:
	var path = "res://assets/models/tomb_of_oedon.glb"
	if ResourceLoader.exists(path):
		var scene = load(path)
		if scene:
			arena_holder.add_child(scene.instantiate())
			if has_node("Floor/MeshInstance3D"):
				$Floor/MeshInstance3D.visible = false

func _process(delta: float) -> void:
	t += delta
	for i in range(lanterns.size()):
		if lanterns[i]:
			lanterns[i].light_energy = 3.2 + sin(t * 6.5 + i * 2.1) * 0.4

	if player:
		hp_bar.value = player.hp
		stam_bar.value = player.stamina
		form_label.text = "FIRE BOLTZER: BLAZING GREAT AXE" if player.is_tricked else "FIRE BOLTZER: BOLT KNUCKLE DUSTERS"

	if is_instance_valid(boss):
		boss_hp_bar.max_value = boss.max_hp
		boss_hp_bar.value = boss.hp
		boss_pos_bar.max_value = boss.max_posture
		boss_pos_bar.value = boss.posture
		if boss.hp <= 0.0 and not fight_over:
			_show_result("PREY SLAUGHTERED", Color(0.82, 0.72, 0.45, 1))
	if player and player.hp <= 0.0 and not fight_over:
		_show_result("YOU DIED", Color(0.78, 0.12, 0.12, 1))

	if fight_over and Input.is_action_just_pressed("interact"):
		get_tree().reload_current_scene()

func _show_result(text: String, color: Color) -> void:
	fight_over = true
	banner_label.text = text
	banner_label.add_theme_color_override("font_color", color)
	banner_label.visible = true
	retry_label.visible = true
