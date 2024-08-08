from vpython import *

def process():
    print(scene.mouse.pick)

scene.bind('click keydown', process)
box()
while True:
    rate(10)