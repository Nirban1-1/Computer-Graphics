from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import time
import random
from datetime import datetime

W_Width, W_Height = 500, 500
balls = []
speed=0.05
blink_count=1
flag=False
freeze=False

def convert_coordinate(x,y):
    global W_Width, W_Height
    a =  x - ((W_Width)/2)
    b = ((W_Height)/2) - y 
    return a,b



def mouseListener(button, state, x, y):	
    global speed, blink_count,flag,freeze
    if freeze:
        return

    if button==GLUT_RIGHT_BUTTON:
        if(state == GLUT_DOWN):    
   
            ballx, bally = convert_coordinate(x,y)

            dx = random.choice([-1, 1]) 
            dy = random.choice([-1, 1]) 
            
            p=random.random()
            q=random.random()
            r=random.random()
            color = (p , q, r)

            ball = {'x': ballx, 'y': bally, 'dx': dx, 'dy': dy, 'color': color}
            balls.append(ball)
            glutPostRedisplay()
            
    if button==GLUT_LEFT_BUTTON:
        if(state == GLUT_DOWN):
          
          blink_count+=1
          if blink_count%2==0:
            flag=True

          if blink_count%2!=0:
            flag=False

            
        
        glutPostRedisplay()


    
def window_screen():

    glLineWidth(3)
    glColor4f(0.0, 1.0, 1.0, 1.0)
    glBegin(GL_LINES)
    

    glVertex2f(-187.5,187.5)
    glVertex2f(-187.5,-187.5)

    glVertex2f(-187.5,-187.5)
    glVertex2f(187,-187.5)

    glVertex2f(187.5,-187.5)
    glVertex2f(187.5,187.5)

    glVertex2f(187.5,187.5)
    glVertex2f(-187.5,187.5)

    glEnd()

def keyboardListener(key, x, y):
    global freeze
    if key == b" ":
        freeze=not freeze


def specialKeyListener(key, x, y):
    global speed, freeze
    if freeze:
        return

    if key==GLUT_KEY_UP:
        speed *= 2

    if key== GLUT_KEY_DOWN:		
        speed /= 2

    glutPostRedisplay()

def animate():
    global speed,freeze
    if freeze:
        return
    for ball in balls:
        ball['x'] += ball['dx'] * speed
        ball['y'] += ball['dy'] * speed

        #Bounce 
        if ball['x'] >= 187.5 or ball['x'] <= -187.5:
            ball['dx'] *= -1 #direction change
        if ball['y'] >= 187.5 or ball['y'] <= -187.5:
            ball['dy'] *= -1 #direction change

    glutPostRedisplay()


def iterate():
    glViewport(0, 0, 500, 500)
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    glOrtho(-250, 250, -250, 250, 0.0, 1.0) #note cordinant
    glMatrixMode (GL_MODELVIEW)
    glLoadIdentity()


def showScreen():
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()
    iterate()

    window_screen()

    
    
    for ball in balls:
        global flag
        if flag==True:
            sec=datetime.now().second
            #print(sec)
            if sec%2==0.0:
                glColor3f(0,0,0)
            else:
                glColor3f(*ball['color'])
        else:
            #print("y")
            glColor3f(*ball['color'])
        
        glPointSize(5)
        glBegin(GL_POINTS)
        glVertex2f(ball['x'], ball['y'])
        glEnd()

    glutSwapBuffers()



glutInit()
glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGBA)
glutInitWindowSize(W_Width, W_Height)
glutInitWindowPosition(0, 0)
wind = glutCreateWindow(b"OpenGL Coding Practice") #window name

glutDisplayFunc(showScreen)
glutIdleFunc(animate)
glutSpecialFunc(specialKeyListener)
glutMouseFunc(mouseListener)
glutKeyboardFunc(keyboardListener)


glutMainLoop()








