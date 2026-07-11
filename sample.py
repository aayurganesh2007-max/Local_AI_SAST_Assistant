# target_code.py

def calculate_area(radius):
    pi = 3.1415
    return pi * (radius ** 2)

class GeometryTool:
    def __init__(self, units="cm"):
        self.units = units

    def print_message(self, text):
        if len(text) > 0:
            print(f"Message: {text}")
