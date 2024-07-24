
import numpy as np

from vpython import vector, triangle, vertex, color, rate, slider, button, arrow
from time import time

COLORS = [
    color.red, color.green, color.blue, color.yellow, color.cyan, color.magenta, color.orange, color.purple, color.white, color.black, 
    color.red, color.green, color.blue, color.yellow, color.cyan, color.magenta, color.orange, color.purple, color.white, color.black,
    color.red, color.green, color.blue, color.yellow
]
PLANES = [
    '+x+y', '+x-y', '-x+y', '-x-y',
    '+y+z', '+y-z', '-y+z', '-y-z',
    '+z+w', '+z-w', '-z+w', '-z-w',
    '+w+x', '+w-x', '-w+x', '-w-x',
    '+z+x', '+z-x', '-z+x', '-z-x',
    '+y+w', '+y-w', '-y+w', '-y-w'
]

    

def rotate4D(plane:str, 
             theta:float, 
             points:np.ndarray # (N, 4)
             ):
    if plane == "zw":
        rot = np.array((
            [np.cos(theta), -np.sin(theta), 0, 0],
            [np.sin(theta), np.cos(theta), 0, 0],
            [0, 0, 1, 0],
            [0, 0, 0, 1],
        ))
    elif plane == "wx":
        rot = np.array((
            [1, 0, 0, 0],
            [0, np.cos(theta), -np.sin(theta), 0],
            [0, np.sin(theta), np.cos(theta), 0],
            [0, 0, 0, 1]
        ))
    elif plane == "xy":
        rot = np.array((
            [1, 0, 0, 0],
            [0, 1, 0, 0],
            [0, 0, np.cos(theta), -np.sin(theta)],
            [0, 0, np.sin(theta), np.cos(theta)],
        ))
    elif plane == "yz":
        rot = np.array((
            [np.cos(theta), 0, 0, -np.sin(theta)],
            [0, 1, 0, 0],
            [0, 0, 1, 0],
            [np.sin(theta), 0, 0, np.cos(theta)],
        ))
    elif plane == "yw":
        rot = np.array((
            [np.cos(theta), 0, np.sin(theta), 0],
            [0, 1, 0, 0],
            [-np.sin(theta), 0, np.cos(theta), 0],
            [0, 0, 0, 1],
        ))
    elif plane == "zx":
        rot = np.array((
            [1, 0, 0, 0],
            [0, np.cos(theta), 0, -np.sin(theta)],
            [0, 0, 1, 0],
            [0, np.sin(theta), 0, np.cos(theta)],
        ))
    else:
        assert False, "Ratation plane must be one of (zw, wx, xy, yz, yw, zx)"
        
    return (rot @ points.T).T 

def to_radian(num: float):
    return num / 180 * np.pi

def to_degree(num: float):
    return num / np.pi * 180


class Projection():
    def __init__(self, eye_loc:np.ndarray, f:float) -> None:
        self.eye_loc = eye_loc
        self.eye_rot = np.eye(4)
        self.f = f
            
    def project(self, point4d:np.ndarray, method="perspective"):
        vertice = (self.eye_rot @ point4d.T).T + self.eye_loc
        if method == "perspective":
            img_3d = vertice[:, :3] / (vertice[:, 3:]) * self.f
        elif method == "parallel":
            img_3d = vertice[:, :3]
        else:
            assert False, "Project method must be one of (perspective, parallel)"

        return img_3d
    
    
class UnitCube4D(): 
    def __init__(self, loc:np.ndarray, proj:Projection):
        self.proj = proj
        self.vertice = self.init_vertices() * 0.5 + loc

        self.lines = np.array([
            [0, 1],
            [1, 2],
            [2, 3],
            [3, 0],
            
            [0, 4],
            [1, 5],
            [2, 6],
            [3, 7],
            
            [0, 8],
            [1, 9],
            [2, 10],
            [3, 11],
            [4, 12],
            [5, 13],
            [6, 14],
            [7, 15],
        ])
        self.vertices_3d = [
            [vertex(pos=vector(-1, -1, -1), color=COLORS[i], opacity=0.8),
             vertex(pos=vector(-1, -1, -1), color=COLORS[i], opacity=0.8),
             vertex(pos=vector(-1, -1, -1), color=COLORS[i], opacity=0.8),
             vertex(pos=vector(-1, -1, -1), color=COLORS[i], opacity=0.8)]
            for i in range(24)
        ]
        self.update()
        self.faces = [
            [triangle(v0=self.vertices_3d[i][0], v1=self.vertices_3d[i][1], v2=self.vertices_3d[i][2], color=COLORS[i]),
            triangle(v0=self.vertices_3d[i][0], v1=self.vertices_3d[i][2], v2=self.vertices_3d[i][3], color=COLORS[i])]
            for i in range(24)
        ]
 
    def init_vertices(self, ):
        vertice_1 = np.array((
            [1, 1, 1, 1],
            [1, -1, 1, 1],
            [-1, -1, 1, 1],
            [-1, 1, 1, 1],

            [1, 1, -1, 1],
            [1, -1, -1, 1],
            [-1, -1, -1, 1],
            [-1, 1, -1, 1],
            
            [1, 1, 1, -1],
            [1, -1, 1, -1],
            [-1, -1, 1, -1],
            [-1, 1, 1, -1],

            [1, 1, -1, -1],
            [1, -1, -1, -1],
            [-1, -1, -1, -1],
            [-1, 1, -1, -1],
        ))
        vertice_2 = np.array((
            [1, 1, 1, 1],
            [1, 1, -1, 1],
            [-1, 1, -1, 1],
            [-1, 1, 1, 1],

            [1, 1, 1, -1],
            [1, 1, -1, -1],
            [-1, 1, -1, -1],
            [-1, 1, 1, -1],
            
            [1, -1, 1, 1],
            [1, -1, -1, 1],
            [-1, -1, -1, 1],
            [-1, -1, 1, 1],

            [1, -1, 1, -1],
            [1, -1, -1, -1],
            [-1, -1, -1, -1],
            [-1, -1, 1, -1]
        ))

        vertice = np.concat([
            np.roll(vertice_1, 0, axis=1),
            np.roll(vertice_1, 1, axis=1),
            np.roll(vertice_1, 2, axis=1),
            np.roll(vertice_1, 3, axis=1),
            np.roll(vertice_2, 0, axis=1),
            np.roll(vertice_2, 1, axis=1),
            
        ])
        
        return vertice

    def rotate(self, plane: str, theta: float):
        self.vertice = rotate4D(plane, theta, self.vertice)
        self.update()

    def update(self, ):
        points_3d_proj = self.proj.project(self.vertice)
        points_3d_proj = points_3d_proj.reshape((-1, 4, 3))
        for vertex3d, point3d in zip(self.vertices_3d, points_3d_proj):
            for i in range(4):
                vertex3d[i].pos = vector(*point3d[i])
        
class Rubik():
    def __init__(self, projection:Projection, size:int, space:int) -> None:
        self.size = size
        self.projection = projection
        self.cube_pos = self.init_cubes_position(space)
        self.list_cube = [
            UnitCube4D(pos, self.projection)
            for pos in self.cube_pos
        ]
        print(f"There are {len(self.list_cube)} cubes in rubik {self.size}x{self.size}x{self.size}x{self.size}")
        
        self.origin = np.array((
            [0, 0, 0, 0],
            [1, 0, 0, 0],
            [0, 1, 0, 0],
            [0, 0, 1, 0],
            [0, 0, 0, 1],
            
        ))
        self.arrows = [
            arrow(pos=vector(0,0,0), axis=vector(1,0,0), round=True, shaftwidth=0.05, color=color.red),
            arrow(pos=vector(0,0,0), axis=vector(0,1,0), round=True, shaftwidth=0.05, color=color.blue),
            arrow(pos=vector(0,0,0), axis=vector(0,0,1), round=True, shaftwidth=0.05, color=color.green),
            arrow(pos=vector(0,0,0), axis=vector(0,0,0), round=True, shaftwidth=0.05, color=color.yellow),
            
        ]
        self.update()        

    def init_cubes_position(self, space):
        end = self.size / 2 - 0.5
        start = -end
        x = np.linspace(start, end, self.size)
        
        y = np.linspace(start, end, self.size)
        z = np.linspace(start, end, self.size)
        w = np.linspace(start, end, self.size)
        xv, yv, zv, wv = np.meshgrid(x, y, z, w)
        position = np.stack((
            xv.reshape(-1),
            yv.reshape(-1),
            zv.reshape(-1),
            wv.reshape(-1) 
        ), axis=-1) * space
        position = np.expand_dims(position, axis=1)
        
        return position
    
    def update(self, ):
        origin_3d = self.projection.project(self.origin)
        for i in range(4):
            self.arrows[i].pos = vector(*origin_3d[0])
            self.arrows[i].axis = vector(*origin_3d[i+1])
            
        for cube in self.list_cube:
            cube.update()

    def move(self, plane:str, value:int):
        axis2idx = {'x':0, 'y':1, 'z':2, 'w':3}
        sign2num = {'+':1, '-':-1}

        mask = np.array([0, 0, 0, 0])
        mask[axis2idx[plane[1]]] = sign2num[plane[0]]
        mask[axis2idx[plane[3]]] = sign2num[plane[2]]
        mask = mask.reshape(-1, 1)
        masked_out = self.cube_pos.reshape(-1, 4) @ mask
        cubes_idx = np.where(masked_out > 1.5)[0]
        
        speed = -180 if value < 0 else 180
        angle_rotated = 0
        start_t = time()
        rot_plane = plane[1]+plane[3]
        while abs(angle_rotated) < abs(value):
            step = (time() - start_t) * speed
            start_t = time()
            step = step if abs(value - angle_rotated) > abs(step) else value - angle_rotated
            
            selected_pos = self.cube_pos[cubes_idx].reshape(-1, 4) # (N, 4)
            self.cube_pos[cubes_idx] = np.expand_dims(
                rotate4D(rot_plane, to_radian(step), selected_pos),
                axis=1
            )# (N, 1, 4)

            for idx in cubes_idx:
                self.list_cube[idx].rotate(rot_plane, to_radian(step))

            angle_rotated += step
        