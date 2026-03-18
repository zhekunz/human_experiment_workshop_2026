import os, random, time
import pygame
from pygame.locals import *
from serial import Serial

class P:
    conditions = ['slow', 'fast']
    target = 'X'
    target_probabilities = {'slow': 1/26, 'fast': 1/4}
    letter_duration = 0.150
    blank_duration = 0.050
    total_duration = 120
    repetitions_forbidden = 2
    font_size = 100
    letter_color = (255, 255, 255)
    background_color = (0, 0, 0)

    data_directory = 'data'
    
    port_name = 'COM10'
    baud_rate = 115200
    endline = '$'

def create_sequence(target_probability):
    nontarget_letters = [chr(code) for code in range(ord('A'), ord('Z') + 1) if chr(code) != P.target]
    length = round(P.total_duration/(P.letter_duration + P.blank_duration))
    sequence = []
    while len(sequence) < length:
        while True:     # pick a letter and make sure there are no repetitions
            if random.uniform(0, 1) < target_probability:
                candidate = P.target
            else:
                candidate = random.choice(nontarget_letters)
            n_previous_letters = min(P.repetitions_forbidden, len(sequence))  # number of previous letters to check
            if candidate not in sequence[-n_previous_letters:]:  # if candidate not in previous letters, then ok
                break                                            # and otherwise try a new candidate
        sequence.append(candidate)
    return sequence

def get_sample(port):
    t0 = time.perf_counter()
    port.write(b'-')
    recv = ''
    done = False
    while not done:
        r = port.read(1)
        if len(r) > 0:
            ch = r.decode()
            if ch != P.endline:
                recv += ch
            else:
                done = True
    t1 = time.perf_counter()
    t = (t0 + t1)/2
    v = int(recv)
    return t, v

try:
    participant = input("participant's initials: ").lower()
    speed_condition = input(f"speed condition ({', '.join(P.conditions)}): ").lower()
    os.makedirs(P.data_directory, exist_ok = True)
    data_file_name = os.path.join(P.data_directory, f"count_{participant}_{speed_condition}.dat")

    sequence = create_sequence(P.target_probabilities[speed_condition])
    
    port = Serial(P.port_name, P.baud_rate, timeout = 0)

    pygame.init()
    window = pygame.display.set_mode((0, 0), HWSURFACE | DOUBLEBUF | FULLSCREEN)
    monitor_width, monitor_height = window.get_size()
    pygame.mouse.set_visible(False)

    font = pygame.font.Font(size = P.font_size)
    letter_images = {}
    for code in range(ord('A'), ord('Z') + 1):
        letter = chr(code)
        letter_images[letter] = font.render(letter, True, P.letter_color, P.background_color)

    my_image = font.render('hit any key to start counting', True, P.letter_color, P.background_color)
    my_image_width, my_image_height = my_image.get_size()
    done = False
    while not done:
        window.fill(P.background_color)
        window.blit(my_image, (monitor_width//2 - my_image_width//2,
                               monitor_height//2 - my_image_height//2))
        pygame.display.flip()
        events = pygame.event.get()
        for e in events:
            if e.type == KEYDOWN:
                done = True

    data = []
    T0 = time.perf_counter()
    for i, letter in enumerate(sequence):
        my_image = letter_images[letter]
        my_image_width, my_image_height = my_image.get_size()
        letter_t0 = time.perf_counter()
        while True:
            window.fill(P.background_color)
            letter_t = time.perf_counter() - letter_t0
            if letter_t < P.letter_duration:
                window.blit(my_image, (monitor_width//2 - my_image_width//2,
                                       monitor_height//2 - my_image_height//2))
            elif letter_t < P.letter_duration + P.blank_duration:
                pass
            else:
                break
            pygame.display.flip()

            t, v = get_sample(port)     # get sample from arduino
            data.append((t - T0, v))    # store it
            
            events = pygame.event.get()
            for e in events:
                if e.type == KEYDOWN and e.key == K_ESCAPE:
                    raise KeyboardInterrupt

    with open(data_file_name, 'wt') as out:
        for sample in data:
            print(participant, speed_condition, *sample, file = out, sep = '\t')

finally:
    try: port.close()
    except: pass
    pygame.quit()

response = input(f"number of {P.target}s that you counted: ")
print(f"correct response: {sequence.count(P.target)}")
