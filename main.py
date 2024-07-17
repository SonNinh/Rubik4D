import numpy as np

from vpython import vector, triangle, vertex, color, rate, slider, button, arrow
from time import time
from utils import Projection, Rubik, rotate4D, to_degree, to_radian

PLANES = ['xy', 'yz', 'zw', 'wx', 'zx', 'yw']
class MyApp:
    def __init__(self) -> None:
        eye_loc = np.array((0, 0, 0, 3)).reshape((-1, 4))
        proj = Projection(eye_loc)
        space = 2
        size = 2
        self.rubik = Rubik(proj, size, space)
        for plane in PLANES:
            button(bind=self.rotate, text=plane, background=color.red, id=plane, value=90)
            button(bind=self.rotate, text=plane, background=color.red, id=plane, value=-90)
        
        button(bind=self.reset_view, text="reset", background=color.green)
        
        rubik_pos = vector(0, 0, 0)
        
        arrow(pos=rubik_pos, axis=vector(0.5, 0, 0), round=True, shaftwidth=0.05, color=color.red)
        arrow(pos=rubik_pos, axis=vector(0, 0.5, 0), round=True, shaftwidth=0.05, color=color.blue)
        arrow(pos=rubik_pos, axis=vector(0, 0, 0.5), round=True, shaftwidth=0.05, color=color.green)
        

    def rotate(self, evt):        
        speed = -180 if evt.value < 0 else 180
        angle_rotated = 0
        start_t = time()
        while abs(angle_rotated) < abs(evt.value):
            step = (time() - start_t) * speed
            start_t = time()
            step = step if abs(evt.value - angle_rotated) > abs(step) else evt.value - angle_rotated
            self.rubik.projection.eye_rot = rotate4D(evt.id, to_radian(step), np.eye(4)) @ self.rubik.projection.eye_rot
            self.rubik.update()
            angle_rotated += step
        
    def reset_view(self, ):
        self.rubik.projection.eye_rot = np.eye(4)
        self.rubik.update()
    
    def run(self):
        while True:
            rate(10)


if __name__ == "__main__":#

    app = MyApp()    
    app.run()
