import bpy
import bmesh
import random

# -------------------
# Delete old city
# -------------------
def delete_old_collection(name:str):
    if name in bpy.data.objects:
        bpy.data.objects.remove(bpy.data.objects[name], do_unlink=True)

def create_mesh_city(
        grid_x: int = 20, 
        grid_y: int = 20, 
        spacing: float = 2.0, 
        size: float = 1.4, 
        min_h: float = 0.5, 
        max_h: float = 8.0
    ) -> tuple[bpy.types.Mesh, bpy.types.Object]:
    delete_old_collection("City")

    # -------------------
    # Create mesh + object
    # -------------------
    mesh = bpy.data.meshes.new("CityMesh")
    obj = bpy.data.objects.new("City", mesh)
    bpy.context.collection.objects.link(obj)

    bm = bmesh.new()

    # -------------------
    # Add buildings
    # -------------------
    for i in range(grid_x):
        for j in range(grid_y):

            x = i * spacing
            y = j * spacing
            h = random.uniform(min_h, max_h)

            bmesh.ops.create_cube(bm, size=size)

            # Newly created verts = last 8 usually unsafe to assume,
            # so capture all verts and move selected region:
            verts = bm.verts[-8:]

            for v in verts:
                v.co.x += x
                v.co.y += y
                v.co.z *= h

            # Lift so base touches ground
            for v in verts:
                v.co.z += h / 2

    # -------------------
    # Finalize
    # -------------------
    bm.to_mesh(mesh)
    bm.free()

    return mesh, obj