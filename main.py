
import numpy as np
from scipy.spatial.transform import Rotation
import matplotlib.pyplot as plt
from matplotlib import animation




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
            [0, 0, np.cos(theta), np.sin(theta)],
            [0, 0, -np.sin(theta), np.cos(theta)],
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
            [0, np.cos(theta), 0, np.sin(theta)],
            [0, 0, 1, 0],
            [0, -np.sin(theta), 0, np.cos(theta)],
        ))
    else:
        assert False, "Ratation plane must be one of (zw, wx, xy, yz, yw, zx)"
        
    return (rot @ points.T).T 

def to_radian(num: float):
    return num / 180 * np.pi

def to_degree(num: float):
    return num / np.pi * 180




class UnitCube4D(): 
    def __init__(self, loc:np.ndarray, ):
        self.vertix = np.array((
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
        )) * 0.4 + loc
        self.line = np.array([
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
    
    def rotate(self, plane: str, theta: float):
        self.vertix = rotate4D(plane, theta, self.vertix)

    def translate(self, ):
        return


class Projection():
    def __init__(self, eye_loc:np.ndarray, eye_rot:np.ndarray) -> None:
        self.eye_loc = eye_loc
        self.eye_rot = eye_rot
            
    def project(self, cube: UnitCube4D, method="perspective"):
        vertix = (self.eye_rot @ cube.vertix.T).T + self.eye_loc
        if method == "perspective":
            img_3d = vertix[:, :3] / (vertix[:, 3:])
        elif method == "parallel":
            img_3d = vertix[:, :3]
        else:
            assert False, "Project method must be one of (perspective, parallel)"

        return img_3d
    

class Rubik():
    def __init__(self, projection:Projection, size:int) -> None:
        self.size = size
        self.projection = projection
        self.cube_pos = self.init_position()
        self.list_cube = [
            UnitCube4D(pos)
            for pos in self.cube_pos
        ]

    def init_position(self, ):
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
        ), axis=-1)
        position = np.expand_dims(position, axis=1)
        return position
    
    def rotate(self, ):

        return
    
    def draw(self, ):

        return


def draw(i, my_rubik:Rubik, ax):
    ax.clear()
    for cube in my_rubik.list_cube:
        cube.rotate("xy", to_radian(3))
        cube.rotate("yz", to_radian(3))
    # simple_cube.rotate("wx", to_radian(3))
    
        points_3d = my_rubik.projection.project(
            cube,
            # method="parallel"
        )

        ax.scatter(points_3d[:, 0], points_3d[:, 1], points_3d[:, 2], marker='o')

        for line in cube.line[:4]:
            ax.plot(points_3d[line][:, 0], points_3d[line][:, 1], points_3d[line][:, 2], color='r')
            ax.plot(points_3d[line+4][:, 0], points_3d[line+4][:, 1], points_3d[line+4][:, 2], color='r')
            ax.plot(points_3d[line+8][:, 0], points_3d[line+8][:, 1], points_3d[line+8][:, 2], color='r')
            ax.plot(points_3d[line+12][:, 0], points_3d[line+12][:, 1], points_3d[line+12][:, 2], color='r')
            
        for line in cube.line[4:8]:
            ax.plot(points_3d[line][:, 0], points_3d[line][:, 1], points_3d[line][:, 2], color='r')
            ax.plot(points_3d[line+8][:, 0], points_3d[line+8][:, 1], points_3d[line+8][:, 2], color='r')
            
        
        for line in cube.line[8:]:
            ax.plot(points_3d[line][:, 0], points_3d[line][:, 1], points_3d[line][:, 2], color='b')
        
    


    ax.set_xlabel('X Label')
    ax.set_ylabel('Y Label')
    ax.set_zlabel('Z Label')


    # xmin, ymin, zmin= np.min(points_3d, axis=0)
    # xmax, ymax, zmax= np.max(points_3d, axis=0)
    lim = 2
    xmin, ymin, zmin= [-lim, -lim, -lim]
    xmax, ymax, zmax= [lim, lim, lim]
    
    
    ax.set_xlabel('X')
    ax.set_xlim(xmin, xmax)
    ax.set_ylabel('Y')
    ax.set_ylim(ymin, ymax)
    ax.set_zlabel('Z')
    ax.set_zlim(zmin, zmax)

    # set equal ratio xyz axis
    world_limits = ax.get_w_lims()
    ax.set_box_aspect((world_limits[1]-world_limits[0],world_limits[3]-world_limits[2],world_limits[5]-world_limits[4]))

    

# --- main --------------------------------------------------------------------
if __name__ == "__main__":#

    eye_rot = rotate4D('xy', to_radian(30), np.eye(4))
    eye_loc = np.array((0, 0, 0, 3)).reshape((-1, 4))
    proj = Projection(eye_loc, eye_rot)
    my_rubik = Rubik(proj, 2)
    print(my_rubik.list_cube[0].vertix)
  
    # simple_cube = UnitCube4D()
    # simple_cube.rotate("yz", to_radian(0))

    

    fig = plt.figure()
    ax = fig.add_subplot(projection='3d')

    ani = animation.FuncAnimation(
            fig, draw, 
            fargs=(my_rubik, ax), 
            interval=100,
            frames=5
        )
    plt.show()