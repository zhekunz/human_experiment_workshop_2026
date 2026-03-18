import time, math, os
from serial import Serial
import cv2
import numpy as np

class P:
    video_directory = '.'
    videos = ['move', 'rest']
    video_file_extension = 'mp4'
    data_directory = 'data'
    
    security_ms = 7
    window_name = 'window'
    
    port_name = 'COM10'
    baud_rate = 115200
    endline = '$'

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

def give_aspect(image, goal_aspect):
    h, w = image.shape[:2]
    curr_aspect = w/h
    if curr_aspect < goal_aspect:   # too narrow, must add vertical bars left and right
        expand = round(goal_aspect*h) - w
        expand0 = expand//2
        expand1 = expand - expand0
        image_new = np.pad(image, ((0, 0), (expand0, expand1), (0, 0)))
    else:                           # too wide, must add horizontal bars top and bottom
        expand = round(w/goal_aspect) - h
        expand0 = expand//2
        expand1 = expand - expand0
        image_new = np.pad(image, ((expand0, expand1), (0, 0), (0, 0)))
    return image_new

try:
    participant = input("participant's initials: ").lower()
    video_condition = input(f"video condition ({', '.join(P.videos)}): ").lower()
    os.makedirs(P.data_directory, exist_ok = True)
    data_file_name = os.path.join(P.data_directory, f"video_{participant}_{video_condition}.dat")
    video_file_name = os.path.join(P.video_directory, f"{video_condition}.{P.video_file_extension}")
    
    cv2.namedWindow(P.window_name, cv2.WND_PROP_FULLSCREEN)
    cv2.setWindowProperty(P.window_name, cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN)
    rect = cv2.getWindowImageRect(P.window_name)
    monitor_aspect = rect[2]/rect[3]
    
    port = Serial(P.port_name, P.baud_rate, timeout = 0)

    video = cv2.VideoCapture(video_file_name)
    if not video.isOpened():
        raise FileNotFoundError
    (major_ver, minor_ver, subminor_ver) = (cv2.__version__).split('.')
    fps = video.get(cv2.CAP_PROP_FPS) if int(major_ver) >= 3 else video.get(cv2.cv.CV_CAP_PROP_FPS)
    frame_dur_ms = 1000/fps

    data = []
    T0 = time.perf_counter()
    while True:
        t0 = time.perf_counter()
        
        ret, frame = video.read()   # get next frame
        if not ret: break           # video over
        cv2.imshow(P.window_name, give_aspect(frame, monitor_aspect))   # display frame

        t, v = get_sample(port)     # get sample from arduino
        data.append((t - T0, v))    # store it
        
        dur_ms = 1000*(time.perf_counter() - t0)    # wait for appropriate duration
        wait_dur = int(frame_dur_ms - dur_ms) - P.security_ms
        if wait_dur < 1: wait_dur = 1
        key = cv2.waitKey(wait_dur)
        if key & 0x7F == 27: break

    with open(data_file_name, 'wt') as out:
        for sample in data:
            print(participant, video_condition, *sample, file = out, sep = '\t')

finally:
    try: video.release()
    except: pass
    try: port.close()
    except: pass
    try: cv2.destroyAllWindows()
    except: pass
    
