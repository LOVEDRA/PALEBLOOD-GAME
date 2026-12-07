extends CharacterBody3D

@export var boss_id: String = "father_gascoigne"
@export var max_hp: float = 600.0
@export var max_posture: float = 120.0
@export var poise_threshold: float = 35.0

var hp: float = 600.0
var posture: float = 0.0
var state: String = "CHASE" # CHASE, WINDUP, ACTIVE, RECOVERY, STAGGERED
var state_timer: float = 0.0
var in_parry_window: bool = false

func _ready() -> void:
	add_to_group("enemies")
	hp = max_hp
	_try_load_custom_glb()

func _try_load_custom_glb() -> void:
	var model_path = "res://assets/models/%s.glb" % boss_id
	if ResourceLoader.exists(model_path):
		var scene = load(model_path)
		if scene:
			var inst = scene.instantiate()
			add_child(inst)
			if has_node("PlaceholderMesh"):
				$PlaceholderMesh.visible = false

func _physics_process(delta: float) -> void:
	var player = get_tree().get_first_node_in_group("player")
	if not player:
		return

	if state == "STAGGERED":
		state_timer -= delta
		if state_timer <= 0.0:
			state = "CHASE"
			posture = 0.0
		return

	var dist = global_position.distance_to(player.global_position)
	if state == "CHASE":
		if dist > 2.4:
			var dir = (player.global_position - global_position).normalized()
			dir.y = 0
			velocity = dir * 3.8
			look_at(global_position + dir, Vector3.UP)
			move_and_slide()
		else:
			state = "WINDUP"
			state_timer = 0.55
			in_parry_window = true
	elif state == "WINDUP":
		state_timer -= delta
		if state_timer <= 0.0:
			state = "ACTIVE"
			in_parry_window = false
			state_timer = 0.2
			# Zero contact damage: only active strike frames hurt the player
			if dist <= 2.8 and not player.is_invulnerable:
				player.hp = max(0.0, player.hp - 18.0)
	elif state == "ACTIVE":
		state_timer -= delta
		if state_timer <= 0.0:
			state = "RECOVERY"
			state_timer = 0.65
	elif state == "RECOVERY":
		state_timer -= delta
		if state_timer <= 0.0:
			state = "CHASE"

func take_hit(damage: float, stance_dmg: float, posture_dmg: float) -> void:
	if state == "STAGGERED":
		damage *= 2.5 # Visceral Multiplier
		state = "CHASE"
		posture = 0.0
	hp -= damage
	posture += posture_dmg
	if stance_dmg >= poise_threshold and state == "WINDUP":
		state = "RECOVERY"
		state_timer = 0.4
	if posture >= max_posture:
		state = "STAGGERED"
		state_timer = 2.5
	if hp <= 0.0:
		queue_free()

func try_parry() -> void:
	if in_parry_window:
		state = "STAGGERED"
		state_timer = 2.5
		in_parry_window = false
