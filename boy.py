from pico2d import load_image, get_time
from sdl2 import SDL_KEYDOWN, SDLK_SPACE, SDLK_RIGHT, SDL_KEYUP, SDLK_LEFT, SDLK_a

from state_machine import StateMachine


# 이벤틀를 체크하는 함수들을 구현

def space_key_down(state_event):
    return state_event[0] == 'INPUT' and state_event[1].type == SDL_KEYDOWN and state_event[1].key == SDLK_SPACE

def time_out(state_event):
    return state_event[0] == 'TIMEOUT'

def right_key_down(state_event):
    return state_event[0] == 'INPUT' and state_event[1].type == SDL_KEYDOWN and state_event[1].key == SDLK_RIGHT

def right_key_up(state_event):
    return state_event[0] == 'INPUT' and state_event[1].type == SDL_KEYUP and state_event[1].key == SDLK_RIGHT

def left_key_down(state_event):
    return state_event[0] == 'INPUT' and state_event[1].type == SDL_KEYDOWN and state_event[1].key == SDLK_LEFT

def left_key_up(state_event):
    return state_event[0] == 'INPUT' and state_event[1].type == SDL_KEYUP and state_event[1].key == SDLK_LEFT

def a_key_down(state_event):
    return state_event[0] == 'INPUT' and state_event[1].type == SDL_KEYDOWN and state_event[1].key == SDLK_a

class Auto_Run:

    def __init__(self, boy):
        self.boy = boy

    def enter(self, motivation_event):
        self.boy.dir = self.boy.face_dir
        self.boy.auto_run_time = get_time()

    def exit(self, motivation_event):
        pass

    def do(self):
        self.boy.frame = (self.boy.frame + 1) % 8
        self.boy.x += self.boy.dir * 10
        if self.boy.x < 0 or self.boy.x > 800:
            self.boy.face_dir *= -1
            self.boy.dir = self.boy.face_dir
        if get_time() - self.boy.auto_run_time > 5.0:
            self.boy.state_machine.handle_state_event(("TIMEOUT", None))

    def draw(self):
        if self.boy.face_dir == 1:  # right
            self.boy.image.clip_composite_draw(self.boy.frame * 100, 100, 100, 100, 0, "", self.boy.x,
                                               self.boy.y + 25, 200, 200)
        else:  # face_dir == -1: # left
            self.boy.image.clip_composite_draw(self.boy.frame * 100, 0, 100, 100, 0, "", self.boy.x,
                                               self.boy.y + 25, 200, 200)


class Run:

    def __init__(self, boy):
        self.boy = boy

    def enter(self, motivation_event):
        if right_key_down(motivation_event) or left_key_up(motivation_event): self.boy.face_dir = 1
        elif left_key_down(motivation_event) or right_key_up(motivation_event): self.boy.face_dir = -1
        self.boy.dir = self.boy.face_dir

    def exit(self, motivation_event):
        pass

    def do(self):
        self.boy.frame = (self.boy.frame + 1) % 8
        self.boy.x += self.boy.dir * 5

    def draw(self):
        if self.boy.face_dir == 1:  # right
            self.boy.image.clip_draw(self.boy.frame * 100, 100, 100, 100, self.boy.x, self.boy.y)
        else:  # face_dir == -1: # left
            self.boy.image.clip_draw(self.boy.frame * 100, 0, 100, 100, self.boy.x, self.boy.y)

class Sleep:

    def __init__(self, boy):
        self.boy = boy

    def enter(self, motivation_event):
        self.boy.dir = 0

    def exit(self, motivation_event):
        pass

    def do(self):
        self.boy.frame = (self.boy.frame + 1) % 8

    def draw(self):
        if self.boy.face_dir == 1:  # right
            self.boy.image.clip_composite_draw(self.boy.frame * 100, 300, 100, 100, 3.141592 / 2, "", self.boy.x - 25,
                                               self.boy.y - 25, 100, 100)
        else:  # face_dir == -1: # left
            self.boy.image.clip_composite_draw(self.boy.frame * 100, 200, 100, 100, -3.141592 / 2, "", self.boy.x + 25,
                                               self.boy.y - 25, 100, 100)

class Idle:

    def __init__(self, boy):
        self.boy = boy

    def enter(self, motivation_event):
        self.boy.dir = 0
        self.boy.wait_start_time = get_time()

    def exit(self, motivation_event):
        pass

    def do(self):
        self.boy.frame = (self.boy.frame + 1) % 8
        if get_time()-self.boy.wait_start_time > 1000.0:
            # IDLE 2초 경과하면, StateMachine에게 TIMEOUT 이벤트 전달
            self.boy.state_machine.handle_state_event(("TIMEOUT", None))

    def draw(self):
        if self.boy.face_dir == 1: # right
            self.boy.image.clip_draw(self.boy.frame * 100, 300, 100, 100, self.boy.x, self.boy.y)
        else: # face_dir == -1: # left
            self.boy.image.clip_draw(self.boy.frame * 100, 200, 100, 100, self.boy.x, self.boy.y)

class Boy:
    def __init__(self):
        self.x, self.y = 400, 90
        self.frame = 0
        self.face_dir = 1
        self.dir = 0
        self.image = load_image('animation_sheet.png')

        self.IDLE = Idle(self)
        self.SLEEP = Sleep(self)    #새로운 Sleep 상태 추가
        self.RUN = Run(self)
        self.AUTO_RUN = Auto_Run(self)
        self.state_machine = StateMachine(
            self.IDLE,
            {
                self.SLEEP : {space_key_down: self.IDLE},
                self.IDLE : {time_out: self.SLEEP, right_key_down: self.RUN, left_key_down: self.RUN, right_key_up : self.RUN, left_key_up: self.RUN,
                             a_key_down: self.AUTO_RUN},
                self.RUN : {right_key_down : self.IDLE, left_key_down : self.IDLE, right_key_up : self.IDLE, left_key_up: self.IDLE},
                self.AUTO_RUN : {time_out : self.IDLE, right_key_down: self.RUN, left_key_down: self.RUN, right_key_up : self.RUN, left_key_up: self.RUN}
            }
        )



    def update(self):
        self.state_machine.update()

    def handle_event(self, event):
        # 들어온 외부 키입력등을 상태머신에 전달하기 위해
        # tuple 형태로 변환 후, 전달
        self.state_machine.handle_state_event(("INPUT", event))

    def draw(self):
        self.state_machine.draw()
