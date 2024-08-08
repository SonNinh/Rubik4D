import numpy as np

from vpython import vector, canvas, color, rate, slider, button, arrow, scene, box
from time import time
from utils import Projection, Rubik, rotate4D, to_degree, to_radian, PLANES

AXES = ['xy', 'yz', 'zw', 'wx', 'zx', 'yw']

class MyApp:
    def __init__(self) -> None:
        scene.bind('click keydown', process)
        canvas(width=1000, height=800, background=color.black)
        space = 0.3
        size = 2
        f = 1
        eye_loc = np.array((0, 0, 0, ((size-1)*space + 1)/2 + f)).reshape((-1, 4))
        proj = Projection(eye_loc, f)
        self.rubik = Rubik(proj, size, space)
        for axes in AXES:
            button(bind=self.rotate, text=axes, background=color.red, id=axes, value=90)
            button(bind=self.rotate, text=axes, background=color.red, id=axes, value=-90)
        
        button(bind=self.reset_view, text="reset", background=color.green)
        
        rubik_pos = vector(-1.5, -1.5, -1.5)
        
        arrow(pos=rubik_pos, axis=vector(2, 0, 0), round=True, shaftwidth=0.05, color=color.red)
        arrow(pos=rubik_pos, axis=vector(0, 2, 0), round=True, shaftwidth=0.05, color=color.blue)
        arrow(pos=rubik_pos, axis=vector(0, 0, 2), round=True, shaftwidth=0.05, color=color.green)
        
        for plane in PLANES:
            button(bind=self.move, text=plane, background=color.red, id=plane, value=90)

        pass

        

    def move(self, evt):
        self.rubik.move(evt.id, evt.value)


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

def process(ev):
    print(ev.event, scene.mouse.pick)
     
if __name__ == "__main__":


    app = MyApp()

    app.run()
  
