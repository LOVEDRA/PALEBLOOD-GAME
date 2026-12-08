extends CharacterBody3D

@export var boss_id: String = "father_gascoigne"
@export var boss_name: String = "Father Gascoigne, Hunter of Yharnam"
@export var max_hp: float = 600.0
@export var max_posture: float = 120.0
@export var poise_threshold: float = 35.0

var hp: float = 600.0
var posture: float = 0.0
var state: String = "CHASE"
var state_timer: float = 0.0
var in_parry_window: bool = false
var attack_toggle: int = 0
var anim_player: AnimationPlayer = null
var parry_flash_light: OmniLight3D = null
var hit_flash_light: OmniLight3D = null
var hit_flash_timer: float = 0.0

func _ready() -> void:
	add_to_group("enemies")
	hp = max_hp
	_setup_combat_lights()
	_try_load_custom_glb()

func _setup_combat_lights() -> void:
	parry_flash_light = OmniLight3D.new()
	parry_flash_light.light_color = Color(1.0, 0.82, 0.22)
	parry_flash_light.light_energy = 0.0
	parry_flash_light.omni_range = 5.0
	parry_flash_light.position = Vector3(0, 1.4, 0)
	add_child(parry_flash_light)

	hit_flash_light = OmniLight3D.new()
	hit_flash_light.light_color = Color(0.95, 0.08, 0.08)
	hit_flash_light.light_energy = 0.0
	hit_flash_light.omni_range = 4.5
	hit_flash_light.position = Vector3(0, 1.0, 0)
	add_child(hit_flash_light)

func _try_load_custom_glb() -> void:
	var model_path = "res://assets/models/%s.glb" % boss_id
	if ResourceLoader.exists(model_path):
		var scene = load(model_path)
		if scene:
			var inst = scene.instantiate()
			inst.position = Vector3(0, -0.9, 0)
			add_child(inst)
			if has_node("PlaceholderMesh"):
				$PlaceholderMesh.visible = false
			anim_player = _find_animation_player(inst)
			_play_anim("Idle")

func _find_animation_player(node: Node) -> AnimationPlayer:
	if node is AnimationPlayer:
		return node
	for child in node.get_children():
		var found = _find_animation_player(child)
		if found:
			return found
	return null

func _play_anim(anim_name: String, force: bool = false) -> void:
	if not anim_player:
		return
	if anim_player.has_animation(anim_name):
		if force or anim_player.current_animation != anim_name:
			anim_player.play(anim_name, 0.12)

func _physics_process(delta: float) -> void:
	if hit_flash_timer > 0.0:
		hit_flash_timer -= delta
		hit_flash_light.light_energy = 4.5 if hit_flash_timer > 0.0 else 0.0

	if state == "DEAD":
		parry_flash_light.light_energy = 0.0
		return

	var player = get_tree().get_first_node_in_group("player")
	if not player or player.hp <= 0.0:
		_play_anim("Idle")
		return

	parry_flash_light.light_energy = 3.8 if in_parry_window else 0.0

	if state == "STAGGERED":
		state_timer -= delta
		if state_timer <= 0.0:
			state = "CHASE"
			posture = 0.0
		return

	var dist = global_position.distance_to(player.global_position)
	var is_phase_2 = (hp <= max_hp * 0.35)
	var move_spd = 5.2 if is_phase_2 else 3.9

	if state == "CHASE":
		if dist > 2.5:
			var dir = (player.global_position - global_position).normalized()
			dir.y = 0
			velocity = dir * move_spd
			look_at(global_position + dir, Vector3.UP)
			move_and_slide()
			_play_anim("Walk")
		else:
			state = "WINDUP"
			state_timer = 0.45 if is_phase_2 else 0.60
			in_parry_window = true
			_play_anim("Windup", true)
	elif state == "WINDUP":
		state_timer -= delta
		if state_timer <= 0.0:
			state = "ACTIVE"
			in_parry_window = false
			state_timer = 0.28
			attack_toggle = (attack_toggle + 1) % 2
			_play_anim("AttackSlam" if attack_toggle == 0 else "AttackSweep", true)
			if dist <= 3.1 and not player.is_invulnerable:
				player.hp = max(0.0, player.hp - (24.0 if is_phase_2 else 18.0))
	elif state == "ACTIVE":
		state_timer -= delta
		if state_timer <= 0.0:
			state = "RECOVERY"
			state_timer = 0.45 if is_phase_2 else 0.65
			_play_anim("Idle")
	elif state == "RECOVERY":
		state_timer -= delta
		if state_timer <= 0.0:
			state = "CHASE"

func take_hit(damage: float, stance_dmg: float, posture_dmg: float) -> void:
	if state == "DEAD":
		return
	hit_flash_timer = 0.14
	if state == "STAGGERED":
		damage *= 2.5
		state = "RECOVERY"
		state_timer = 0.4
		posture = 0.0
	hp = max(0.0, hp - damage)
	posture = min(max_posture, posture + posture_dmg)
	if stance_dmg >= poise_threshold and state == "WINDUP":
		state = "RECOVERY"
		state_timer = 0.45
		in_parry_window = false
		_play_anim("Idle", true)
	if posture >= max_posture and state != "STAGGERED":
		state = "STAGGERED"
		state_timer = 2.6
		in_parry_window = false
		_play_anim("Stagger", true)
	if hp <= 0.0:
		state = "DEAD"
		in_parry_window = false
		_play_anim("Death", true)

func try_parry() -> void:
	if in_parry_window and state != "DEAD":
		state = "STAGGERED"
		state_timer = 2.6
		in_parry_window = false
		_play_anim("Stagger", true)
