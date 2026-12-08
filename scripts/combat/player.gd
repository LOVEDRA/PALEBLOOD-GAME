extends CharacterBody3D

@export var move_speed: float = 6.8
@export var quickstep_speed: float = 16.5
@export var max_hp: float = 100.0
@export var max_stamina: float = 100.0

var hp: float = 100.0
var stamina: float = 100.0
var is_tricked: bool = false
var is_invulnerable: bool = false
var quickstep_timer: float = 0.0
var attack_cooldown: float = 0.0
var input_buffer: String = ""
var buffer_timer: float = 0.0
var anim_player: AnimationPlayer = null

@onready var weapon_pivot: Node3D = $WeaponPivot
@onready var weapon_mesh: MeshInstance3D = $WeaponPivot/WeaponMesh

var short_weapon_node: Node3D = null
var long_weapon_node: Node3D = null

func _ready() -> void:
	_try_load_hunter_glb()
	_try_load_weapons()
	_update_weapon_visual()

func _try_load_hunter_glb() -> void:
	var model_path = "res://assets/models/hunter.glb"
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

func _try_load_weapons() -> void:
	var short_path = "res://assets/models/fire_boltzer_short.glb"
	var long_path = "res://assets/models/fire_boltzer_long.glb"
	if ResourceLoader.exists(short_path):
		var s = load(short_path)
		if s:
			short_weapon_node = s.instantiate()
			weapon_pivot.add_child(short_weapon_node)
	if ResourceLoader.exists(long_path):
		var l = load(long_path)
		if l:
			long_weapon_node = l.instantiate()
			weapon_pivot.add_child(long_weapon_node)
	if (short_weapon_node or long_weapon_node) and weapon_mesh:
		weapon_mesh.visible = false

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
			anim_player.play(anim_name, 0.1)

func _physics_process(delta: float) -> void:
	if hp <= 0.0:
		_play_anim("Death")
		return

	stamina = min(max_stamina, stamina + 30.0 * delta)
	if buffer_timer > 0.0:
		buffer_timer -= delta
		if buffer_timer <= 0.0:
			input_buffer = ""

	if Input.is_action_just_pressed("quickstep"):
		_buffer_action("quickstep")
	elif Input.is_action_just_pressed("attack_light"):
		_buffer_action("attack_light")
	elif Input.is_action_just_pressed("gun_parry"):
		_buffer_action("gun_parry")
	elif Input.is_action_just_pressed("trick_transform"):
		is_tricked = !is_tricked
		_update_weapon_visual()

	if quickstep_timer > 0.0:
		quickstep_timer -= delta
		if quickstep_timer <= 0.0:
			is_invulnerable = false
		move_and_slide()
		return

	if attack_cooldown > 0.0:
		attack_cooldown -= delta
	else:
		_consume_buffer()

	var input_dir := Input.get_vector("move_left", "move_right", "move_up", "move_down")
	var direction := Vector3(input_dir.x, 0.0, input_dir.y).normalized()

	if direction != Vector3.ZERO:
		velocity.x = direction.x * move_speed
		velocity.z = direction.z * move_speed
		look_at(global_position + direction, Vector3.UP)
		if attack_cooldown <= 0.0:
			_play_anim("Walk")
	else:
		velocity.x = move_toward(velocity.x, 0.0, move_speed * 10.0 * delta)
		velocity.z = move_toward(velocity.z, 0.0, move_speed * 10.0 * delta)
		if attack_cooldown <= 0.0:
			_play_anim("Idle")

	move_and_slide()

func _buffer_action(action_name: String) -> void:
	input_buffer = action_name
	buffer_timer = 0.12

func _consume_buffer() -> void:
	if input_buffer == "":
		return
	match input_buffer:
		"quickstep":
			if stamina >= 15.0:
				stamina -= 15.0
				is_invulnerable = true
				quickstep_timer = 0.22
				var fwd = -global_transform.basis.z
				velocity = fwd * quickstep_speed
				_play_anim("Quickstep", true)
				input_buffer = ""
		"attack_light":
			var cost = 24.0 if is_tricked else 14.0
			if stamina >= cost:
				stamina -= cost
				attack_cooldown = 0.42 if is_tricked else 0.26
				_play_anim("AttackSlam" if is_tricked else "AttackSweep", true)
				_perform_melee_swing()
				input_buffer = ""
		"gun_parry":
			attack_cooldown = 0.35
			_play_anim("AttackSweep", true)
			_perform_gun_parry()
			input_buffer = ""

func _perform_melee_swing() -> void:
	var stance_dmg = 52.0 if is_tricked else 18.0
	var posture_dmg = 40.0 if is_tricked else 34.0
	var dmg = 45.0 if is_tricked else 25.0
	for enemy in get_tree().get_nodes_in_group("enemies"):
		if global_position.distance_to(enemy.global_position) <= (3.5 if is_tricked else 2.5):
			if enemy.has_method("take_hit"):
				enemy.take_hit(dmg, stance_dmg, posture_dmg)

func _perform_gun_parry() -> void:
	for enemy in get_tree().get_nodes_in_group("enemies"):
		if global_position.distance_to(enemy.global_position) <= 7.0:
			if enemy.has_method("try_parry"):
				enemy.try_parry()

func _update_weapon_visual() -> void:
	if short_weapon_node:
		short_weapon_node.visible = !is_tricked
	if long_weapon_node:
		long_weapon_node.visible = is_tricked
	if weapon_mesh and weapon_mesh.visible:
		weapon_mesh.scale = Vector3(1.0, 2.2, 1.0) if is_tricked else Vector3(0.6, 0.8, 0.6)
