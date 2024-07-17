from vpython import vector, triangle, vertex, color, rate, slider, cone


cc = cone(color=color.yellow, axis=vector(2.5,0,0), pos=vector(-2,0,0) )

def stretch(evt):
    if evt.id == 'x':
            cc.length = evt.value

xslider = slider(bind=stretch, max=5, min=0.5, step=0.1, value=cc.length, id='x')

while True:
      rate(10)