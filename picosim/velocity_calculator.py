import math

def degrees(angle):
    return angle / math.pi * 180.0

def radians(angle):
    return angle / 180.0 * math.pi

def normalize_angle(angle):
    while angle > math.pi:
        angle = angle - 2*math.pi
    while angle <= -math.pi:
        angle = angle + 2*math.pi
    return angle




class VelocityCalculator(object):


    def __init__(self):
        pass


    def calculate_velocity(self, currentPose, previousPose, dt):
        dx = currentPose[0] - previousPose[0]
        dy = currentPose[1] - previousPose[1]
        dth = currentPose[2] - previousPose[2]
        x, y, th = previousPose
        cth = math.cos( -(th + dth / 2) )
        sth = math.sin( -(th + dth / 2) )
        ddx = dx * cth - dy * sth
        ddy = dx * sth + dy * cth
        vx = ddx / dt
        vy = ddy / dt
        wz = dth / dt
        return (vx, vy, wz)


def main():


    vc = VelocityCalculator()

    p1 = (0.1, 0.2, 0.1)
    p0 = (0, 0, 0)
    dt = 0.1
    print('V:', vc.calculate_velocity(p1, p0, dt))

if __name__ == '__main__':
    main()
