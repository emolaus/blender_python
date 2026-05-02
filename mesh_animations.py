import numpy as np
import bpy
import bmesh

def mobius_transform(z0, a, b, c, d, normalize=True):
    '''Apply a Möbius transformation to a set of points directly in the points array.'''
    
    # determinant
    det = a*d - b*c
    if np.isclose(det, 0):
        a += 1e-4
    
    if normalize:
        # normalize so determinant = 1
        lam = 1 / np.sqrt(det)
        a *= lam
        b *= lam
        c *= lam
        d *= lam

    z1 = (a * z0 + b) / (c * z0 + d)

    return z1.real, z1.imag

def animate_mobius(obj, frame_start: int = 1, frame_end: int = 250, rate: float = 2.0):
    mesh = obj.data
    scale = 50.0

    # Snapshot original positions before any transformation
    orig_positions = [(v.co.x, v.co.y, v.co.z) for v in mesh.vertices]

    # Shape keys are required to keyframe vertex positions in Blender
    if mesh.shape_keys is None:
        obj.shape_key_add(name='Basis')

    for frame in range(frame_start, frame_end + 1):
        time = frame / bpy.context.scene.render.fps
        # Möbius transformation with time-varying parameters
        t = time * rate
        a = 1 + np.sin(t*0.11) + np.sin(t*0.23)*1j
        b = np.sin(t*0.05) + np.sin(t*0.17)*1j
        c = np.sin(t*0.29) + np.sin(t*0.09)*1j
        d = 1 + np.sin(t*0.151) + np.sin(t*0.37)*1j

        sk = obj.shape_key_add(name=f'mobius_{frame:04d}')
        for i, skv in enumerate(sk.data):
            ox, oy, oz = orig_positions[i]
            z = ox / scale + 1j * oy / scale
            x, y = mobius_transform(z, a, b, c, d, normalize=True)
            skv.co.x = x * scale
            skv.co.y = y * scale
            skv.co.z = oz

        # Key this shape to be active only at its frame
        sk.value = 0.0
        sk.keyframe_insert(data_path="value", frame=frame - 1)
        sk.value = 1.0
        sk.keyframe_insert(data_path="value", frame=frame)
        sk.value = 0.0
        sk.keyframe_insert(data_path="value", frame=frame + 1)

class RandomMobius:
    """Randomly perturb points in a Möbius-like way.
    A rate of 2.0 is pretty calm, 10.0 is pretty wild.
    """

    # def apply(self, t: float) -> None:
    #     phase = t / self.duration if self.duration > 0.0 else 1.0
    #     self.points[:, 0] = self.points[:, 0] + self.starting_point + self.distance * phase

    def __init__(self, points: np.ndarray, duration: float, rate: float = 2.0):
        self.points = points
        self.duration = duration
        self.rate = rate

    def apply(self, t: float) -> None:
        pass
        step = int(t / 0.04)
        seconds = step * self.duration / 1000.0  # convert to seconds for smoother animation 
        radians = seconds * 2 * np.pi  # convert to radians for smooth periodic motion

        # ### Möbius transformation with time-varying parameters
        t = radians*self.rate
        a = 1 + np.sin(t*0.11) + np.sin(t*0.23)*1j
        b = np.sin(t*0.05) + np.sin(t*0.17)*1j
        c = np.sin(t*0.29) + np.sin(t*0.09)*1j
        d = 1 + np.sin(t*0.151) + np.sin(t*0.37)*1j
        self._mobius_transform(self.points, a, b, c, d, normalize=True)

    