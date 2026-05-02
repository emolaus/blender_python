import bpy
import numpy as np
# ChatGPT made this code: https://chatgpt.com/c/69f33775-0554-83eb-ae97-fa78976e4d9b
# The cubes are made using instancing.
def make_city(n:int = 10, collection_name:str = "City") -> bpy.types.Collection:

    x = np.arange(n)
    y = np.arange(n)

    xx, yy = np.meshgrid(x, y)
    zz = np.zeros_like(xx)
    positions = np.column_stack((
        xx.ravel(),
        yy.ravel(),
        zz.ravel()
    ))

    # Remove old collection if needed
    name = collection_name
    if name in bpy.data.collections:
        old = bpy.data.collections[name]
        bpy.data.collections.remove(old)

    city = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(city)

    # Create source cube
    bpy.ops.mesh.primitive_cube_add(size=0.8)
    source = bpy.context.object
    source.name = "Building"

    city.objects.link(source)
    bpy.context.scene.collection.objects.unlink(source)

    for i in range(n):
        for j in range(n):
            obj = source.copy()
            obj.data = source.data
            obj.location = (i, j, 0)
            city.objects.link(obj)

    return city

def animate_city_wave(city: bpy.types.Collection, frame_start: int = 1, frame_end: int = 250, amplitude: float = 2.0, frequency: float = 0.1):
    for obj in city.objects:
        for frame in range(frame_start, frame_end + 1):
            time = frame / bpy.context.scene.render.fps
            distance_norm = 0.1 # hard-coded for now
            z_offset = amplitude * np.sin(frequency * time + (obj.location.x + obj.location.y) * distance_norm*2*np.pi)
            obj.location.z = z_offset
            obj.keyframe_insert(data_path="location", index=2, frame=frame)