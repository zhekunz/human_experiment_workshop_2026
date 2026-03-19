# display the stimuli of Pramme et al. (2014)

import os
import pygame
from pygame.locals import *

text_strings = {-1: '<<', +1: '>>'}
text_color = {'target': 3*[191], 'mask': 3*[64]}
rect_size_cm = [4.39, 2.29]
rect_color = 3*[217]
font_file = 'calibri.ttf'
font_size = 50
bg = [0, 0, 0]
screen_height_cm = 18.9

def cm_to_pix(length):
    return round((length/screen_height_cm)*res[1])

try:
    # necessary for opening files in the same directory as script
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    
    # intialize pygame
    pygame.init()
    window = pygame.display.set_mode((0, 0), FULLSCREEN)  # always in full-screen mode
    res = window.get_size()
    pygame.mouse.set_visible(False)

    # prepare images of the targets and the masks
    font = pygame.font.Font(font_file, size = font_size)
    rect_size = [cm_to_pix(rect_size_cm[0]), cm_to_pix(rect_size_cm[1])]
    stimulus = {}
    for kind in ['target', 'mask']:
        for key, text in text_strings.items():
            surf = pygame.Surface(rect_size)
            surf.fill(rect_color)
            text_surf = font.render(text, True, text_color[kind], rect_color)
            text_size = text_surf.get_size()
            surf.blit(text_surf, [rect_size[0]//2 - text_size[0]//2, rect_size[1]//2 - text_size[1]//2])
            stimulus[kind, key] = surf

    # main loop
    kind = 'mask'
    direction = -1
    running = True
    while running:
        window.fill(bg)                   # clear screen

        my_image = stimulus[kind, direction]
        size = my_image.get_size()
        window.blit(my_image, [res[0]//2 - size[0]//2, res[1]//2 - size[1]//2])
        
        pygame.display.flip()             # swap front and back buffers to make the image visible
        for event in pygame.event.get():  # check for events
            if event.type == QUIT:
                running = False
            elif event.type == KEYDOWN:
                if event.key == K_ESCAPE:
                    running = False
                elif event.key == K_LEFT:
                    direction = -1
                elif event.key == K_RIGHT:
                    direction = +1
                elif event.key == K_UP:
                    kind = 'mask'
                elif event.key == K_DOWN:
                    kind = 'target'

finally:
    # clean up
    pygame.quit()
