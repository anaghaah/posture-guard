import numpy as np

def calculate_angle(point_a, point_b):
    """
    calculates the angle in degrees between two points in 2D space, with respect to the vertical axis.
    """
    delta_x = abs(point_a[0] - point_b[0])
    delta_y = abs(point_a[1] - point_b[1])
    
    if delta_y == 0:
        return 90.0
    
    angle_rad = np.arctan(delta_x / delta_y)
    return float(np.degrees(angle_rad))

def calculate_distance(point_a, point_b):
    """
    calculates the Euclidean distance between two points in 2D space.
    """
    return float(np.sqrt((point_a[0] - point_b[0])**2 + (point_a[1] - point_b[1])**2))