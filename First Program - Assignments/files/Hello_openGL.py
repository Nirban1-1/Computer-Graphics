from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *


def draw_points(x, y):
    glPointSize(9)
    glBegin(GL_POINTS)
    glVertex2f(x,y)
    glEnd()


def iterate():
    glViewport(0, 0, 500, 500)
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    glOrtho(0.0, 500, 0.0, 500, 0.0, 1.0) #note cordinant
    glMatrixMode (GL_MODELVIEW)
    glLoadIdentity()

def showScreen(): #note for drawing
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()
    iterate()
    glColor3f(1.0, 1.0, 0.0) #konokichur color set (RGB)
    #call the draw methods here
    draw_points(50,50)
    draw_points(150,50)
    glutSwapBuffers()



glutInit() #note initializing 
glutInitDisplayMode(GLUT_RGBA) #colorful display     
glutInitWindowSize(500, 500) #window size
glutInitWindowPosition(0, 0) #window position
wind = glutCreateWindow(b"OpenGL Coding Practice") #window name
glutDisplayFunc(showScreen)

glutMainLoop()