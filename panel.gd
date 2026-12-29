extends CanvasLayer
var selected: MeshInstance3D
var player: AnimationPlayer
var head: Node3D
var base_scale: Vector3
var status: Label
var shell_nodes := []
var model: Node
const Scan = preload("res://inspect_asset.gd")

func label_for(box, value, size, tint):
    var l = Label.new()
    l.text = value
    l.add_theme_font_size_override("font_size",size)
    l.add_theme_color_override("font_color",tint)
    box.add_child(l)
    return l

func setup(asset, motion, target):
    model = asset
    player = motion
    head = target
    base_scale = head.scale
    var panel = PanelContainer.new()
    panel.position = Vector2(24,24)
    panel.custom_minimum_size = Vector2(240,0)
    var style = StyleBoxFlat.new()
    style.bg_color=Color("111e2bf2")
    style.set_corner_radius_all(14)
    style.set_content_margin_all(18)
    panel.add_theme_stylebox_override("panel",style)
    add_child(panel)
    var box = VBoxContainer.new()
    panel.add_child(box)
    box.add_theme_constant_override("separation",10)
    label_for(box,"ALIENIFY   /   OPEN LAB",13,Color("53e4c6"))
    label_for(box,"Avatar Studio",24,Color.WHITE)
    label_for(box,"Kopfgröße",14,Color("c4d2dd"))
    var slider = HSlider.new()
    slider.min_value = 0.7
    slider.max_value = 1.3
    slider.step = 0.01
    slider.value = 1.0
    slider.value_changed.connect(resize_head)
    box.add_child(slider)
    for mesh in asset.find_children("*","MeshInstance3D",true,false):
        var mat = mesh.get_active_material(0)
        if mat and mat.resource_name=="Shell":
            shell_nodes.append(mesh)
    var picker = ColorPickerButton.new()
    picker.text = "Farbe"
    picker.color = Color("13bfa8")
    picker.edit_alpha = false
    picker.color_changed.connect(recolor)
    box.add_child(picker)
    var play = Button.new()
    play.text = "Animation pausieren"
    play.pressed.connect(func():
        player.speed_scale = 1.0 if player.speed_scale==0.0 else 0.0
        play.text = "Fortsetzen" if player.speed_scale==0.0 else "Animation pausieren")
    box.add_child(play)
    var reset = Button.new()
    reset.text = "Zurücksetzen"
    reset.pressed.connect(func():
        slider.value=1.0
        picker.color=Color("13bfa8")
        for m in shell_nodes:
            m.set_surface_override_material(0,null))
    box.add_child(reset)
    var report = Button.new()
    report.text = "Importbericht speichern"
    report.pressed.connect(save_report)
    box.add_child(report)
    status = label_for(box,"Look   ·   22°   ·   1 s   ✓",13,Color("53e4c6"))

func resize_head(value:float):
    var original_y = head.position.y - .23*head.scale.y
    head.scale = base_scale*value
    head.position.y = original_y + .23*head.scale.y

func recolor(color:Color):
    for mesh in shell_nodes:
        var mat = mesh.mesh.surface_get_material(0).duplicate()
        mat.albedo_color=color
        mesh.set_surface_override_material(0,mat)

func save_report():
    var f=FileAccess.open("user://avatar-report.json",FileAccess.WRITE)
    if f:
        f.store_string(JSON.stringify(Scan.snapshot(model),"  "))
        f.close()
        status.text="user://avatar-report.json"
    else:
        status.text="Speichern fehlgeschlagen"
