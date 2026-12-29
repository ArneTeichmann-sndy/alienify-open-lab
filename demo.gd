extends Node3D

func _ready():
    var doc = GLTFDocument.new()
    var state = GLTFState.new()
    var path = "res://avatar.glb"
    var args = OS.get_cmdline_user_args()
    if args.size():
        path = args[0]
    if doc.append_from_file(path, state) != OK:
        return fail("Cannot read GLB")
    var model = doc.generate_scene(state)
    if not model:
        return fail("No scene")
    add_child(model)
    var head = model.find_child("Head", true, false)
    var players = model.find_children("*", "AnimationPlayer", true, false)
    if not head or players.is_empty():
        return fail("Expected Head and AnimationPlayer")
    var player = players[0]
    for clip in player.get_animation_list():
        if clip == "RESET":
            continue
        var anim = player.get_animation(clip)
        if abs(anim.length - 1.0) > 0.02:
            continue
        player.play(clip)
        player.seek(0, true)
        var start = head.quaternion
        player.seek(0.5, true)
        var angle = rad_to_deg(start.angle_to(head.quaternion))
        player.seek(1, true)
        var drift = rad_to_deg(start.angle_to(head.quaternion))
        if abs(angle - 22) > 0.5 or drift > 0.2:
            continue
        print("PASS ", clip, " angle=", angle, " drift=", drift)
        var panel = preload("res://panel.gd").new()
        add_child(panel)
        panel.setup(model,player,head)
        if DisplayServer.get_name() == "headless":
            var initial = head.scale
            panel.resize_head(1.1)
            panel.recolor(Color.RED)
            if not head.scale.is_equal_approx(initial*1.1) or panel.shell_nodes.is_empty() or head.get_active_material(0).albedo_color!=Color.RED:
                return fail("Avatar controls failed")
            print("PASS controls")
            get_tree().quit(0)
            return
        anim.loop_mode = Animation.LOOP_LINEAR
        player.seek(0, true)
        var cam = Camera3D.new()
        add_child(cam)
        cam.position = Vector3(1.35,1.48,4)
        cam.look_at(Vector3(0,0.9,0))
        cam.fov = 32
        var sun = DirectionalLight3D.new()
        add_child(sun)
        sun.rotation_degrees = Vector3(-35,30,0)
        sun.light_energy = 2.0
        return
    fail("Expected 1 s clip with 22 degree turn and return")

func fail(message):
    push_error(message)
    get_tree().quit(1)
