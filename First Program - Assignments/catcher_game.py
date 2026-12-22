from OpenGL.GL import *
from OpenGL.GLUT import *
import random
import time
import sys

window_w = 800
window_h = 600

catcher_w = 60
catcher_h = 10

score = 0
game_over = False
paused = False
last_time = time.time()

catcher_x = window_w // 2  #horizontal

diamond_size = 20
diamond_speed = 100  # pixels/sec 600/6
catcher_speed = 300  

diamond_x = random.randint(0, window_w - diamond_size) #horizontal
diamond_y = window_h 
diamond_color = [random.random(), random.random(), random.random()]

#Button
restart = [20, window_h - 60, 40, 40]
pause = [window_w // 2 - 20, window_h - 60, 40, 40]
quit = [window_w - 60, window_h - 60, 40, 40]

def draw_pixel(x, y):
    glBegin(GL_POINTS)
    glVertex2f(int(x), int(y))
    glEnd()

def find_zone(x1, y1, x2, y2):
    dx = x2 - x1
    dy = y2 - y1

    if abs(dx) >= abs(dy): #towards x
        if dx >= 0 and dy >= 0:
            return 0
        elif dx < 0 and dy >= 0:
            return 3
        elif dx < 0 and dy < 0:
            return 4
        elif dx >= 0 and dy < 0:
            return 7
    else:
        if dx >= 0 and dy >= 0:
            return 1
        elif dx < 0 and dy >= 0:
            return 2
        elif dx < 0 and dy < 0:
            return 5
        elif dx >= 0 and dy < 0:
            return 6

def to_zone_0(x, y, zone):
    if zone == 0: return x, y
    elif zone == 1: return y, x
    elif zone == 2: return y, -x
    elif zone == 3: return -x, y
    elif zone == 4: return -x, -y
    elif zone == 5: return -y, -x
    elif zone == 6: return -y, x
    elif zone == 7: return x, -y

def to_original(x, y, zone):
    if zone == 0: return x, y
    elif zone == 1: return y, x
    elif zone == 2: return -y, x
    elif zone == 3: return -x, y
    elif zone == 4: return -x, -y
    elif zone == 5: return -y, -x
    elif zone == 6: return y, -x
    elif zone == 7: return x, -y



def midpoint_line(x1, y1, x2, y2):
    zone = find_zone(x1, y1, x2, y2) #returns 01234..
    x_1, y_1 = to_zone_0(x1, y1, zone)
    x_2, y_2 = to_zone_0(x2, y2, zone)

    dx = x_2 - x_1
    dy = y_2 - y_1
    d = 2 * dy - dx
    E = 2 * dy
    NE = 2 * (dy - dx)

    x, y = x_1, y_1

    while x <= x_2:
        #print(x_1,x_2)
        orig_x, orig_y = to_original(x, y, zone)
        draw_pixel(orig_x, orig_y)
        if d > 0:
            x += 1
            y += 1
            d += NE
        else:
            x += 1
            d += E


def draw_catcher():
    if not game_over:
        glColor3f(1, 1, 1)  
    else:
        glColor3f(1, 0, 0)
    left = catcher_x - catcher_w // 2
    right = catcher_x + catcher_w // 2
    bottom = 20
    top = bottom + catcher_h

    midpoint_line(left, bottom, right, bottom) #x1,y1,   x2,y2
    midpoint_line(right, bottom, right+5, top)
    midpoint_line(right+5, top, left-5, top)
    midpoint_line(left-5, top, left, bottom)

def draw_diamond():
    glColor3f(*diamond_color) #random
    mid_x = diamond_x + diamond_size // 2
    mid_y = diamond_y + diamond_size // 2
   
    
    right = (diamond_x + diamond_size, mid_y)
    left = (diamond_x, mid_y)
    top = (mid_x, diamond_y + diamond_size)
    bottom = (mid_x, diamond_y)

    midpoint_line(*top, *right)
    midpoint_line(*right, *bottom)
    midpoint_line(*bottom, *left)
    midpoint_line(*left, *top)

def draw_buttons():
    
    glColor3f(0.0, 1.0, 1.0)
    x, y, w, h = restart # left arrow
    midpoint_line(x + w, y, x, y + h // 2) #right bottom
    midpoint_line(x + w, y + h, x, y + h // 2) #left
    midpoint_line(x + w, y, x + w, y + h) #right top

    glColor3f(1.0, 0.6, 0.0)
    x, y, w, h = pause 
    if paused: #right arrow
        midpoint_line(x, y, x + w, y + h // 2)
        midpoint_line(x + w, y + h // 2, x, y + h)
        midpoint_line(x, y + h, x, y)
    else: #horizontal line
        midpoint_line(x + 5, y, x + 5, y + h) #right horizontal
        midpoint_line(x + w - 5, y, x + w - 5, y + h)

    glColor3f(1.0, 0.0, 0.0)
    x, y, w, h = quit 
    midpoint_line(x, y, x + w, y + h)
    midpoint_line(x + w, y, x, y + h)

    

def box(px, py, box):
    x, y, w, h = box
    return x <= px <= x + w and y <= py <= y + h

def mouse_click(button, state, x, y):
    global catcher_x, diamond_x, diamond_y, score, paused, game_over, diamond_color

    if button == GLUT_LEFT_BUTTON and state == GLUT_DOWN:
        y = window_h - y
        if box(x, y, restart):
            print("Starting Over")
            catcher_x = window_w // 2
            diamond_x = random.randint(0, window_w - diamond_size)
            diamond_y = window_h
            diamond_color = [random.random(), random.random(), random.random()]
            score = 0
            game_over = False
            paused = False
        elif box(x, y, pause):
            paused = not paused
        elif box(x, y, quit):
            print(f"Final Score: {score}")
            glutLeaveMainLoop()

def update():
    global diamond_y, diamond_x, last_time, score, diamond_color, game_over
    current_time = time.time()
    diff_t = current_time - last_time
    last_time = current_time
    if paused or game_over:
        glutPostRedisplay()
        return
    diamond_y -= diamond_speed * diff_t
    catcher_box = [catcher_x - catcher_w // 2, 20, catcher_w, catcher_h]
    diamond_box = [diamond_x, diamond_y, diamond_size, diamond_size]
    if (catcher_box[0] < diamond_box[0] + diamond_box[2] and
        catcher_box[0] + catcher_box[2] > diamond_box[0] and
        catcher_box[1] < diamond_box[1] + diamond_box[3] and
        catcher_box[1] + catcher_box[3] > diamond_box[1]):
        score += 1
        print("Score:", score)
        diamond_x = random.randint(0, window_w - diamond_size)
        diamond_y = window_h
        diamond_color = [random.random(), random.random(), random.random()]
    elif diamond_y < 0:
        print("Game Over! Final Score:", score)
        game_over = True
    glutPostRedisplay()

def special_keys(key, x, y):
    global catcher_x
    if paused or game_over:
        return
    if key == GLUT_KEY_LEFT:
        catcher_x = max(catcher_x - 20, catcher_w // 2)
    elif key == GLUT_KEY_RIGHT:
        catcher_x = min(catcher_x + 20, window_w - catcher_w // 2)

def display():
    glClear(GL_COLOR_BUFFER_BIT)
    draw_catcher()
    if not game_over:
        draw_diamond()
    draw_buttons()
    
  
    glutSwapBuffers()

def timer(v):
    update()
    glutTimerFunc(16, timer, 0)

def init():
    glClearColor(0, 0, 0, 0) #background color set
    glOrtho(0, window_w, 0, window_h,0.0,1.0)

glutInit()
glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB)
glutInitWindowSize(window_w, window_h)
glutCreateWindow(b"Catch the Diamonds!")
init()
glutDisplayFunc(display)
glutMouseFunc(mouse_click)
glutSpecialFunc(special_keys)
glutTimerFunc(0, timer, 0)
glutMainLoop()
