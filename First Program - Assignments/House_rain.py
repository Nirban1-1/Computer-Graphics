from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *

import math
import random

W_Width, W_Height = 500,500
pointx=[-10,-8,-6,-4,-2,0,2,4,6,8,10]
x=-150
y=200
counter=5
bgcolor=0



def draw_points(x, y):
    glPointSize(5) #pixel size. by default 1 thake
    glBegin(GL_POINTS)
    glVertex2f(x,y) #jekhane show korbe pixel
    glEnd()

def lines(m,n,o,p):
    glColor3f(1.0, 1.0, 1.0)
    glBegin(GL_LINES)
    glVertex2f(m,n)
    glVertex2f(o,p)
    glEnd()

def rain(x,y,c):
    global pointx,counter
    
    if (x+int(pointx[c]))<350:
        w=random.uniform(1,0)
        glColor3f(w, w, 1)
        glBegin(GL_LINES)
        glVertex2f(x,y)
        glVertex2f(x+int(pointx[c]),y-25)
        glutPostRedisplay()
        glEnd()


def specialKeyListener(key,x,y):
    global pointx,counter
    
    if key==GLUT_KEY_RIGHT:
        if counter<10:
            counter+=1
        
    if key==GLUT_KEY_LEFT:
        if counter>0:
            counter-=1
        
def keyboardListener(key, x, y):
    global bgcolor
    if key==b'w':       
        if bgcolor<0.8:
            bgcolor+=0.05
        else:
            bgcolor=0.8
    if key==b'b':
        if bgcolor>0:
            bgcolor-=0.1
        else:
            bgcolor=0.0

def triangle(a,b,c,d,e,f):
    
    glBegin(GL_TRIANGLES)
    glVertex2f(a,b) 
    glVertex2f(c,d)
    glVertex2f(e,f)
    glEnd()

def gradiant_triangle(a,b,c,d,e,f):
    
    glBegin(GL_TRIANGLES)
    glColor3f(0.0, 1.0, 0.0)
    glVertex2f(a,b) 
    glColor3f(0.0, 1.0, 0.0)
    glVertex2f(c,d)
    glColor3f(1.5, 1.5, 0.0)
    glVertex2f(e,f)
    glEnd()

def quad(a,b,c,d,e,f,g,h): 
    glBegin(GL_TRIANGLES)
    glVertex2f(a,b) 
    glVertex2f(c,d)
    glVertex2f(e,f)

    glVertex2f(a,b)
    glVertex2f(e,f)
    glVertex2f(g,h)
    glEnd()  

def gradiant_quad(a,b,c,d,e,f,g,h):
    glBegin(GL_TRIANGLES)
    glColor3f(0.1, 0.1, 0)
    glVertex2f(a,b)   
    glColor3f(0.1, 0.1, 0)
    glVertex2f(c,d)
    glColor3f(0.5, 0.5, 0)
    glVertex2f(g,h)

    
    glColor3f(0.5, 0.5, 0)
    glVertex2f(g,h)
    glColor3f(0.5, 0.5, 0)
    glVertex2f(e,f)
    glColor3f(0.1, 0.1, 0)
    glVertex2f(c,d)
    glEnd()

def animate():
    global y
    y-=4
    if y<=-200:
        y=200
    glutPostRedisplay()


def iterate():
    glViewport(0, 0, 500, 500)
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    glOrtho(-150, 350, -200, 200, 0.0, 1.0) #note cordinant286
    glMatrixMode (GL_MODELVIEW)
    glLoadIdentity()

def showScreen(): #note for drawing
    

    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    global bgcolor
    glClearColor(bgcolor,bgcolor,bgcolor,1)
    glLoadIdentity()
    iterate() 
    glPointSize(5)
    #draw_points(0,0)
    
    #bg lines
    #lines(-150,40,350,40)
    #lines(-150,65,350,65)

         
    gradiant_quad(-150,-200,350,-200,350,65,-150,65)  #bg lands

    glColor3f(0.0, 1.0, 1.0)
    for i in range (-150,351,20):               
            gradiant_triangle(i,40,i+20,40,i+10,65)

    glColor4f(0.0, 0.0, 1,1)  #shade
    triangle(50,50,150,50,100,75)
    
    glColor4f(1.0, 1.0, 0.5,0)
    quad(53,50,53,10,147,10,147,50) #body 


    glColor3f(0.5, 0.5, 0.5)
    quad(95,10,95,35,105,35,105,10) #door 
    

    glColor3f(0, 0.0, 1)
    quad(70,35,70,20,80,20,80,35) #window
    quad(120,35,120,20,130,20,130,35) #window

    global x,y,pointx,counter
    

    for i in range (-150,350,20):  
        a=i+random.randint(1,50)
        b=y+random.randint(1,50)
        rain(a,b,counter)


    
    glutSwapBuffers()




glutInit() 
glutInitDisplayMode(GLUT_RGBA) #colorful display     
glutInitWindowSize(500, 500) #window size
glutInitWindowPosition(0, 0) #window position
wind = glutCreateWindow(b"OpenGL Coding Practice") #window name

glutDisplayFunc(showScreen)
glutIdleFunc(animate)
glutSpecialFunc(specialKeyListener)
glutKeyboardFunc(keyboardListener)

glutMainLoop()






