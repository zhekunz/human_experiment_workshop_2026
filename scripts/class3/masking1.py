# shows how to display text

import os
import pygame
from pygame.locals import *

text_strings = ['<<', '>>']
font_file = 'calibri.ttf'
font_size = 50
text_color = [255, 255, 255]
bg = [0, 0, 0]
res = [600, 400]
fullscreen = True

try:
    # necessary for opening files in the same directory as script
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    
    # intialize pygame
    pygame.init()
    if fullscreen:
        window = pygame.display.set_mode((0, 0), FULLSCREEN)
        res = window.get_size()
    else:
        window = pygame.display.set_mode(res)
    pygame.mouse.set_visible(False)

    # prepare images of the text strings
    font = pygame.font.Font(font_file, size = font_size)
    text_image = []
    for s in text_strings:
        text_image.append(font.render(s, True, text_color, bg))

    # main loop
    n = 0
    running = True
    while running:
        window.fill(bg)                   # clear screen

        my_image = text_image[n]
        size = my_image.get_size()
        window.blit(my_image, [res[0]//2 - size[0]//2, res[1]//2 - size[1]//2])
        
        pygame.display.flip()             # swap front and back buffers to make the image visible
        for event in pygame.event.get():  # check for events
            if event.type == QUIT:
                running = False
            elif event.type == KEYDOWN:
                if event.key == K_ESCAPE:
                    running = False
                elif event.key == K_SPACE:
                    n = (n + 1)%len(text_image)

finally:
    # clean up
    pygame.quit()
