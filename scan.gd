extends SceneTree
const Scan = preload("res://inspect_asset.gd")

func _initialize():
    var args = OS.get_cmdline_user_args()
    if args.size()!=2:
        quit(2)
        return
    var state = GLTFState.new()
    var doc = GLTFDocument.new()
    if doc.append_from_file(args[0],state)!=OK:
        quit(2)
        return
    var scene = doc.generate_scene(state)
    if not scene:
        quit(2)
        return
    var f = FileAccess.open(args[1],FileAccess.WRITE)
    if not f:
        scene.free()
        quit(2)
        return
    f.store_string(JSON.stringify(Scan.snapshot(scene),"  "))
    f.close()
    scene.free()
    quit(0)
