extends RefCounted

static func snapshot(root: Node) -> Dictionary:
    var info := {}
    for obj in root.find_children("*","",true,false):
        var key := str(root.get_path_to(obj))
        info[key + "/@class"] = obj.get_class()
        if obj is Node3D:
            info[key + "/@transform"] = str(obj.transform)
        if obj is MeshInstance3D and obj.mesh:
            for i in obj.mesh.get_surface_count():
                var mat = obj.get_active_material(i)
                var label = mat.resource_name if mat else "(none)"
                if mat is BaseMaterial3D:
                    label += " #" + mat.albedo_color.to_html()
                info[key+"/@surface/"+str(i)] = label
        if obj is Skeleton3D:
            for i in obj.get_bone_count():
                info[key+"/@bone/"+str(i)] = [str(obj.get_bone_name(i)),obj.get_bone_parent(i)]
        if obj is AnimationPlayer:
            for clip in obj.get_animation_list():
                var anim = obj.get_animation(clip)
                var prefix = key+"/@clip/"+str(clip)
                info[prefix+"/duration_ms"] = roundi(anim.length*1000)
                for i in anim.get_track_count():
                    var path = anim.track_get_path(i)
                    var base = obj.get_node_or_null(obj.root_node)
                    var valid = base != null and base.has_node(NodePath(path.get_concatenated_names()))
                    info[prefix+"/track/"+str(i)] = [str(path),anim.track_get_type(i),anim.track_get_key_count(i),valid]
    return info

static func diff(before: Dictionary, after: Dictionary) -> Array:
    var changes = []
    var keys = before.duplicate()
    keys.merge(after)
    for k in keys:
        if before.get(k) != after.get(k):
            changes.append({"field":k,"before":before.get(k),"after":after.get(k)})
    return changes
