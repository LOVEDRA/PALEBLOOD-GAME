extends CharacterBody3D

@export var move_speed: float = 6.5
@export var quickstep_speed: float = 16.0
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

@onready var weapon_mesh: MeshInstance3D = $WeaponPivot/WeaponMesh

func _ready() -> void:
	_update_weapon_visual()

func _physics_process(delta: float) -> void:
	stamina = min(max_stamina, stamina + 28.0 * delta)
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
	else:
		velocity.x = move_toward(velocity.x, 0.0, move_speed * 10.0 * delta)
		velocity.z = move_toward(velocity.z, 0.0, move_speed * 10.0 * delta)

	move_and_slide()

func _buffer_action(action_name: String) -> void:
	input_buffer = action_name
	buffer_timer = 0.12 # 120ms Input Buffer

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
				input_buffer = ""
		"attack_light":
			var cost = 24.0 if is_tricked else 14.0
			if stamina >= cost:
				stamina -= cost
				attack_cooldown = 0.45 if is_tricked else 0.28
				_perform_melee_swing()
				input_buffer = ""
		"gun_parry":
			attack_cooldown = 0.35
			_perform_gun_parry()
			input_buffer = ""

func _perform_melee_swing() -> void:
	var stance_dmg = 52.0 if is_tricked else 18.0
	var posture_dmg = 40.0 if is_tricked else 34.0
	var dmg = 42.0 if is_tricked else 24.0
	for enemy in get_tree().get_nodes_in_group("enemies"):
		if global_position.distance_to(enemy.global_position) <= (3.2 if is_tricked else 2.2):
			if enemy.has_method("take_hit"):
				enemy.take_hit(dmg, stance_dmg, posture_dmg)

func _perform_gun_parry() -> void:
	for enemy in get_tree().get_nodes_in_group("enemies"):
		if global_position.distance_to(enemy.global_position) <= 6.5:
			if enemy.has_method("try_parry"):
				enemy.try_parry()

func _update_weapon_visual() -> void:
	if weapon_mesh:
		weapon_mesh.scale = Vector3(1.0, 2.2, 1.0) if is_tricked else Vector3(0.6, 0.8, 0.6)
