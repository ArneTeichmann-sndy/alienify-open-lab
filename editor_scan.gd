extends SceneTree
const Scan = preload("res://inspect_asset.gd")
func _initialize():
    var packed = load("res://fixture.glb")
    if not packed is PackedScene:
        quit(2)
        return
    var scene = packed.instantiate()
    var f = FileAccess.open("res://report.json",FileAccess.WRITE)
    f.store_string(JSON.stringify(Scan.snapshot(scene),"  "))
    f.close()
    scene.free()
    quit(0)
