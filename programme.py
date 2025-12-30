import pygame
from pygame.locals import *
from OpenGL.GL import *
from OpenGL.GLU import *
import numpy as np
import sys

class SimpleSketchup3D:
    def __init__(self):
        # Initialisation de Pygame
        pygame.init()
        self.display_size = (1200, 800)
        self.screen = pygame.display.set_mode(self.display_size, DOUBLEBUF | OPENGL)
        pygame.display.set_caption("Simple Sketchup 3D - Éditeur Basique")
        
        # Configuration OpenGL
        glEnable(GL_DEPTH_TEST)
        glEnable(GL_LIGHTING)
        glEnable(GL_LIGHT0)
        glEnable(GL_COLOR_MATERIAL)
        glColorMaterial(GL_FRONT_AND_BACK, GL_AMBIENT_AND_DIFFUSE)
        
        # Position de la lumière
        glLightfv(GL_LIGHT0, GL_POSITION, [5, 5, 5, 1])
        glLightfv(GL_LIGHT0, GL_DIFFUSE, [1, 1, 1, 1])
        
        # Variables de caméra
        self.camera_distance = 10
        self.camera_rotation_x = 30
        self.camera_rotation_y = -45
        self.camera_target = [0, 0, 0]
        
        # Variables de dessin
        self.drawing = False
        self.current_shape = "cube"  # cube, sphere, cylinder, pyramid
        self.shapes = []  # Liste des objets 3D
        self.grid_size = 20
        self.grid_spacing = 1.0
        
        # Couleurs disponibles
        self.colors = [
            (1.0, 0.0, 0.0),  # Rouge
            (0.0, 1.0, 0.0),  # Vert
            (0.0, 0.0, 1.0),  # Bleu
            (1.0, 1.0, 0.0),  # Jaune
            (1.0, 0.0, 1.0),  # Magenta
            (0.0, 1.0, 1.0),  # Cyan
            (0.5, 0.5, 0.5),  # Gris
        ]
        self.current_color = self.colors[0]
        
        # Interface utilisateur
        self.font = pygame.font.SysFont('Arial', 20)
        self.selected_shape_index = -1
        self.show_grid = True
        
        # Initialisation de la vue
        self.resize_viewport()
        
    def resize_viewport(self):
        glViewport(0, 0, self.display_size[0], self.display_size[1])
        glMatrixMode(GL_PROJECTION)
        glLoadIdentity()
        gluPerspective(45, (self.display_size[0] / self.display_size[1]), 0.1, 100.0)
        glMatrixMode(GL_MODELVIEW)
        
    def handle_events(self):
        mouse_dx, mouse_dy = pygame.mouse.get_rel()
        mouse_buttons = pygame.mouse.get_pressed()
        keys = pygame.key.get_pressed()
        
        for event in pygame.event.get():
            if event.type == QUIT:
                pygame.quit()
                sys.exit()
                
            elif event.type == KEYDOWN:
                # Sélection de forme
                if event.key == K_1:
                    self.current_shape = "cube"
                elif event.key == K_2:
                    self.current_shape = "sphere"
                elif event.key == K_3:
                    self.current_shape = "cylinder"
                elif event.key == K_4:
                    self.current_shape = "pyramid"
                elif event.key == K_g:
                    self.show_grid = not self.show_grid
                elif event.key == K_c:
                    self.shapes = []  # Effacer tout
                elif event.key == K_DELETE and self.selected_shape_index >= 0:
                    self.shapes.pop(self.selected_shape_index)
                    self.selected_shape_index = -1
                elif event.key == K_TAB and len(self.shapes) > 0:
                    self.selected_shape_index = (self.selected_shape_index + 1) % len(self.shapes)
                
                # Changement de couleur
                elif K_0 <= event.key <= K_6:
                    color_index = event.key - K_0
                    if 0 <= color_index < len(self.colors):
                        self.current_color = self.colors[color_index]
                
            elif event.type == MOUSEBUTTONDOWN:
                if event.button == 1:  # Clic gauche - ajouter forme
                    self.add_shape_at_mouse()
                elif event.button == 3:  # Clic droit - sélectionner forme
                    self.select_shape_at_mouse()
                    
            elif event.type == MOUSEMOTION:
                if mouse_buttons[2]:  # Bouton du milieu enfoncé - rotation caméra
                    self.camera_rotation_y += mouse_dx * 0.5
                    self.camera_rotation_x -= mouse_dy * 0.5
                    self.camera_rotation_x = max(-90, min(90, self.camera_rotation_x))
                    
        # Zoom avec molette
        if keys[K_PAGEUP]:
            self.camera_distance = max(2, self.camera_distance - 0.1)
        if keys[K_PAGEDOWN]:
            self.camera_distance = min(50, self.camera_distance + 0.1)
            
        # Déplacement caméra
        if keys[K_LEFT]:
            self.camera_target[0] -= 0.1
        if keys[K_RIGHT]:
            self.camera_target[0] += 0.1
        if keys[K_UP]:
            self.camera_target[2] -= 0.1
        if keys[K_DOWN]:
            self.camera_target[2] += 0.1
        if keys[K_HOME]:
            self.camera_target[1] += 0.1
        if keys[K_END]:
            self.camera_target[1] -= 0.1
            
    def add_shape_at_mouse(self):
        # Positionnement basique - à améliorer avec un raycasting pour plus de précision
        pos = [np.random.uniform(-5, 5), 0, np.random.uniform(-5, 5)]
        
        new_shape = {
            'type': self.current_shape,
            'position': pos,
            'color': self.current_color,
            'scale': [1.0, 1.0, 1.0],
            'rotation': [0, 0, 0]
        }
        self.shapes.append(new_shape)
        
    def select_shape_at_mouse(self):
        # Sélection simplifiée - dans une version avancée, on ferait du raycasting
        if self.shapes:
            self.selected_shape_index = (self.selected_shape_index + 1) % len(self.shapes)
        
    def draw_grid(self):
        if not self.show_grid:
            return
            
        glDisable(GL_LIGHTING)
        glBegin(GL_LINES)
        glColor3f(0.5, 0.5, 0.5)
        
        # Lignes X
        for i in range(-self.grid_size, self.grid_size + 1):
            glVertex3f(i * self.grid_spacing, 0, -self.grid_size * self.grid_spacing)
            glVertex3f(i * self.grid_spacing, 0, self.grid_size * self.grid_spacing)
        
        # Lignes Z
        for i in range(-self.grid_size, self.grid_size + 1):
            glVertex3f(-self.grid_size * self.grid_spacing, 0, i * self.grid_spacing)
            glVertex3f(self.grid_size * self.grid_spacing, 0, i * self.grid_spacing)
        
        # Axes
        glColor3f(1, 0, 0)  # Rouge X
        glVertex3f(0, 0, 0)
        glVertex3f(5, 0, 0)
        
        glColor3f(0, 1, 0)  # Vert Y
        glVertex3f(0, 0, 0)
        glVertex3f(0, 5, 0)
        
        glColor3f(0, 0, 1)  # Bleu Z
        glVertex3f(0, 0, 0)
        glVertex3f(0, 0, 5)
        
        glEnd()
        glEnable(GL_LIGHTING)
        
    def draw_cube(self, position, scale, color):
        glPushMatrix()
        glTranslatef(*position)
        glScalef(*scale)
        glColor3f(*color)
        
        glBegin(GL_QUADS)
        # Face avant
        glNormal3f(0, 0, 1)
        glVertex3f(-0.5, -0.5, 0.5)
        glVertex3f(0.5, -0.5, 0.5)
        glVertex3f(0.5, 0.5, 0.5)
        glVertex3f(-0.5, 0.5, 0.5)
        
        # Face arrière
        glNormal3f(0, 0, -1)
        glVertex3f(-0.5, -0.5, -0.5)
        glVertex3f(-0.5, 0.5, -0.5)
        glVertex3f(0.5, 0.5, -0.5)
        glVertex3f(0.5, -0.5, -0.5)
        
        # Face gauche
        glNormal3f(-1, 0, 0)
        glVertex3f(-0.5, -0.5, -0.5)
        glVertex3f(-0.5, -0.5, 0.5)
        glVertex3f(-0.5, 0.5, 0.5)
        glVertex3f(-0.5, 0.5, -0.5)
        
        # Face droite
        glNormal3f(1, 0, 0)
        glVertex3f(0.5, -0.5, -0.5)
        glVertex3f(0.5, 0.5, -0.5)
        glVertex3f(0.5, 0.5, 0.5)
        glVertex3f(0.5, -0.5, 0.5)
        
        # Face haut
        glNormal3f(0, 1, 0)
        glVertex3f(-0.5, 0.5, -0.5)
        glVertex3f(-0.5, 0.5, 0.5)
        glVertex3f(0.5, 0.5, 0.5)
        glVertex3f(0.5, 0.5, -0.5)
        
        # Face bas
        glNormal3f(0, -1, 0)
        glVertex3f(-0.5, -0.5, -0.5)
        glVertex3f(0.5, -0.5, -0.5)
        glVertex3f(0.5, -0.5, 0.5)
        glVertex3f(-0.5, -0.5, 0.5)
        glEnd()
        
        glPopMatrix()
        
    def draw_sphere(self, position, scale, color):
        glPushMatrix()
        glTranslatef(*position)
        glScalef(*scale)
        glColor3f(*color)
        
        quadric = gluNewQuadric()
        gluSphere(quadric, 0.5, 16, 16)
        gluDeleteQuadric(quadric)
        
        glPopMatrix()
        
    def draw_cylinder(self, position, scale, color):
        glPushMatrix()
        glTranslatef(*position)
        glScalef(*scale)
        glColor3f(*color)
        
        quadric = gluNewQuadric()
        gluCylinder(quadric, 0.5, 0.5, 1, 16, 2)
        gluDeleteQuadric(quadric)
        
        glPopMatrix()
        
    def draw_pyramid(self, position, scale, color):
        glPushMatrix()
        glTranslatef(*position)
        glScalef(*scale)
        glColor3f(*color)
        
        glBegin(GL_TRIANGLES)
        # Face avant
        glNormal3f(0, 0.447, 0.894)
        glVertex3f(0, 0.5, 0)
        glVertex3f(-0.5, -0.5, 0.5)
        glVertex3f(0.5, -0.5, 0.5)
        
        # Face droite
        glNormal3f(0.894, 0.447, 0)
        glVertex3f(0, 0.5, 0)
        glVertex3f(0.5, -0.5, 0.5)
        glVertex3f(0.5, -0.5, -0.5)
        
        # Face arrière
        glNormal3f(0, 0.447, -0.894)
        glVertex3f(0, 0.5, 0)
        glVertex3f(0.5, -0.5, -0.5)
        glVertex3f(-0.5, -0.5, -0.5)
        
        # Face gauche
        glNormal3f(-0.894, 0.447, 0)
        glVertex3f(0, 0.5, 0)
        glVertex3f(-0.5, -0.5, -0.5)
        glVertex3f(-0.5, -0.5, 0.5)
        glEnd()
        
        # Base
        glBegin(GL_QUADS)
        glNormal3f(0, -1, 0)
        glVertex3f(-0.5, -0.5, 0.5)
        glVertex3f(0.5, -0.5, 0.5)
        glVertex3f(0.5, -0.5, -0.5)
        glVertex3f(-0.5, -0.5, -0.5)
        glEnd()
        
        glPopMatrix()
        
    def draw_shapes(self):
        for i, shape in enumerate(self.shapes):
            if i == self.selected_shape_index:
                # Dessiner un contour de sélection
                glDisable(GL_LIGHTING)
                glPushMatrix()
                glTranslatef(*shape['position'])
                glScalef(*[s * 1.1 for s in shape['scale']])
                glColor3f(1, 1, 0)  # Jaune pour la sélection
                glPolygonMode(GL_FRONT_AND_BACK, GL_LINE)
                
                if shape['type'] == 'cube':
                    self.draw_cube([0, 0, 0], [1, 1, 1], (1, 1, 0))
                elif shape['type'] == 'sphere':
                    quadric = gluNewQuadric()
                    gluSphere(quadric, 0.55, 16, 16)
                    gluDeleteQuadric(quadric)
                    
                glPolygonMode(GL_FRONT_AND_BACK, GL_FILL)
                glPopMatrix()
                glEnable(GL_LIGHTING)
            
            # Dessiner la forme
            if shape['type'] == 'cube':
                self.draw_cube(shape['position'], shape['scale'], shape['color'])
            elif shape['type'] == 'sphere':
                self.draw_sphere(shape['position'], shape['scale'], shape['color'])
            elif shape['type'] == 'cylinder':
                self.draw_cylinder(shape['position'], shape['scale'], shape['color'])
            elif shape['type'] == 'pyramid':
                self.draw_pyramid(shape['position'], shape['scale'], shape['color'])
                
    def draw_ui(self):
        # Mode 2D pour l'interface
        glDisable(GL_LIGHTING)
        glMatrixMode(GL_PROJECTION)
        glPushMatrix()
        glLoadIdentity()
        gluOrtho2D(0, self.display_size[0], self.display_size[1], 0)
        glMatrixMode(GL_MODELVIEW)
        glPushMatrix()
        glLoadIdentity()
        
        # Fond semi-transparent pour les infos
        glColor4f(0.1, 0.1, 0.1, 0.7)
        glBegin(GL_QUADS)
        glVertex2f(10, 10)
        glVertex2f(300, 10)
        glVertex2f(300, 200)
        glVertex2f(10, 200)
        glEnd()
        
        # Texte des instructions
        texts = [
            "=== SIMPLE SKETCHUP 3D ===",
            f"Forme actuelle: {self.current_shape}",
            f"Formes créées: {len(self.shapes)}",
            f"Forme sélectionnée: {self.selected_shape_index if self.selected_shape_index >= 0 else 'Aucune'}",
            "",
            "=== CONTROLES ===",
            "1-4: Changer forme (Cube, Sphère, Cylindre, Pyramide)",
            "0-6: Changer couleur",
            "Clic gauche: Ajouter forme",
            "Clic droit: Sélectionner forme",
            "TAB: Changer sélection",
            "SUPPR: Effacer forme sélectionnée",
            "C: Effacer tout",
            "G: Afficher/Masquer grille",
            "Flèches: Déplacer caméra",
            "PGUP/PGDN: Zoom",
            "Souris (bouton milieu): Rotation caméra",
        ]
        
        y_offset = 30
        for text in texts:
            text_surface = self.font.render(text, True, (255, 255, 255))
            self.screen.blit(text_surface, (20, y_offset))
            y_offset += 25
            
        # Indicateur de couleur
        color_surface = pygame.Surface((30, 30))
        color_surface.fill([c * 255 for c in self.current_color])
        self.screen.blit(color_surface, (20, y_offset + 10))
        
        glMatrixMode(GL_PROJECTION)
        glPopMatrix()
        glMatrixMode(GL_MODELVIEW)
        glPopMatrix()
        glEnable(GL_LIGHTING)
        
    def update_camera(self):
        glLoadIdentity()
        
        # Position caméra sphérique
        camera_x = (self.camera_target[0] + 
                   self.camera_distance * 
                   np.cos(np.radians(self.camera_rotation_y)) * 
                   np.cos(np.radians(self.camera_rotation_x)))
        camera_y = (self.camera_target[1] + 
                   self.camera_distance * 
                   np.sin(np.radians(self.camera_rotation_x)))
        camera_z = (self.camera_target[2] + 
                   self.camera_distance * 
                   np.sin(np.radians(self.camera_rotation_y)) * 
                   np.cos(np.radians(self.camera_rotation_x)))
        
        gluLookAt(camera_x, camera_y, camera_z,
                  self.camera_target[0], self.camera_target[1], self.camera_target[2],
                  0, 1, 0)
        
    def run(self):
        clock = pygame.time.Clock()
        
        print("=== SIMPLE SKETCHUP 3D ===")
        print("Démarrage de l'éditeur 3D...")
        print("Utilisez l'interface à l'écran pour les contrôles")
        
        while True:
            self.handle_events()
            
            # Effacer l'écran
            glClearColor(0.1, 0.1, 0.15, 1.0)
            glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
            
            # Mettre à jour la caméra
            self.update_camera()
            
            # Dessiner la scène
            self.draw_grid()
            self.draw_shapes()
            
            # Dessiner l'interface
            self.draw_ui()
            
            # Mettre à jour l'affichage
            pygame.display.flip()
            clock.tick(60)

if __name__ == "__main__":
    app = SimpleSketchup3D()
    app.run()