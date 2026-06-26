
from config import *

class Camera:
    def __init__(self):
        self.x, self.y, self.target = 0, 0, None

    def update(self):
        if self.target:
            self.x += (self.target.body.position.x - WIDTH / 2 - self.x) * 0.1
            self.y += (self.target.body.position.y - HEIGHT * 0.6 - self.y) * 0.1

    def get_offset(self):
        return self.x, self.y
