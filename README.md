# Alienify Open Lab · 0.2.0

Compare GLB scenes before and after a Godot reimport. See [Import comparison](#import-comparison) for the CLI and JSON diff.

Check whether a short Blender animation survives export to Godot. This offline
example includes a freshly generated geometric robot with 14 meshes, 2,632
triangles and one Look clip. No account, external assets or Python packages required.

## Try it

Clone this repository or extract the complete folder. In Godot 4 import project.godot and press F6 with
lab.tscn open, or F5 to run the project. The robot should turn its head and
return once per second. To run without a display, from this folder use

    python3 check.py avatar.glb
    python3 -m unittest -v
    godot --headless --path .

Expected output includes 2632 triangles, 18 passing tests and PASS Look with
about 22 degrees at 0.5 s and zero drift at 1 s. The engine compares rotations
at three sample times against a known fixture. A missing Head, absent player
or mismatched motion fails the test. This is a node animation, without a skeleton.

## Create a variant

Use a fresh Blender background process only. The script resets the scene and
overwrites the specified output. Omit the arguments after build.py to rebuild
avatar.glb in the current folder. Use a separate output to keep the original.

    blender -b --factory-startup --python-exit-code 1 -P build.py -- --head 1.2 --color ff6311 --out variant.glb
    python3 check.py variant.glb
    godot --headless --path . -- res://variant.glb

Remove --headless to preview. Head scale accepts 0.7 to 1.3. Color takes six
hex digits and applies to shell parts. Adjustments apply to the generated
character. The engine test expects the fixture's node and timing conventions.

## Check another file

    python3 check.py path/to/model.glb

Exit 0 prints a JSON summary. Nonzero means invalid or outside this profile.
Checks include chunk lengths, embedded buffer ranges, finite vertex positions,
triangle indices, animation node references, key order and selected sample counts.
Triangles count mesh definitions once. Static meshes are allowed. The checker
reads the whole file into memory. Use trusted, reasonably sized local files.
No external URIs, required extensions, sparse accessors or non-triangle modes.
This is a focused preflight, not a full glTF validator or a security sandbox.
The Godot scene imports directly and does not run the Python checker.

## Reproduction

Tested with Python 3.12.16, Blender 4.3.2 and Godot 4.8 headless on Linux.
Both the default and orange 1.2 variant passed. Interactive rendering has
not been visually reviewed. For reports include tool versions, the command,
expected and actual results and a minimal synthetic example you can share.

Code and both generated examples are licensed under MIT.

## Import comparison

Use the same Godot build on both sides. Set PATH to include Godot 4.8.
The studio now has a head size slider, shell color picker, pause and reset.
The report button saves a live node snapshot under user://avatar-report.json.
This live pose can differ from a static reference. Run the preflight command
separately before importing a new asset. The interactive controls target the included rig.

    python3 compare.py avatar.glb --record reference.json
    python3 compare.py avatar.glb --against reference.json
    python3 compare.py variant.glb --against reference.json
    python3 reimport.py avatar.glb variant.glb

The first command refuses to overwrite an existing reference. Commands 3 and
4 intentionally exit 1. Exit 0 means no difference, 1 means changes, 2 means
an error. Review the JSON before deciding if a change is intentional.
The fast path uses GLTFDocument. The editor path imports both files sequentially
under one name in a fresh temporary Godot project with default settings.
It does not copy custom .import files or project overrides. Both compare names,
transforms, surface labels and albedo, bone hierarchy, clip lengths, key counts,
track paths and node existence. They do not compare shader output, texture
pixels, individual key values, bone poses or rendered images. A change is
evidence of a difference, not proof of an engine bug. The example has no skeleton.

The CI template in import-workflow.yml.example is inactive. Copy it into .github/workflows/import.yml to enable manual runs. It is manual and expects an isolated trusted runner with Godot and
Python preinstalled. Review all code and fixtures before execution.
