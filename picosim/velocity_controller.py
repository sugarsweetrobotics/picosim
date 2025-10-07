


from picosim.robot_base import VelocityGain


class VelocityController(object):


    def __init__(self, velocity_gain: VelocityGain):
        self._gain = velocity_gain
        self._prev_vel = [0, 0, 0]
        self._prev_e = [0, 0, 0]
        self._e_stack = [[], [], []]
        self._stack_length = 100
        pass

    def setControlKp(self, kp):
        print(f'VelocityContrtoller.setControlKp({kp})')
        self._kp = kp

    def getControlKp(self):
        return self._kp

    def setControlKd(self, kd):
        print(f'VelocityContrtoller.setControlKd({kd})')
        self._kd = kd

    def getControlKd(self):
        return self._kd

    def getControlKi(self):
        return self._ki

    def setControlKi(self, ki):
        print(f'VelocityContrtoller.setControlKi({ki})')
        self._ki = ki

    def _calc(self, e, prev_e, e_sum, Kp, Kd, Ki):
        return  Kp * e + Kd * (e-prev_e) + Ki * e_sum

    def calculateOutput(self, robot):
        Kps = self._kp
        Kds = self._kd
        Kis = self._ki
        # RobotBase properties renamed to snake_case; use property or internal attribute
        targetVelocity = getattr(robot, 'target_velocity', getattr(robot, 'targetVelocity', robot._targetVelocity))
        measuredVelocity = getattr(robot, 'measured_velocity', getattr(robot, 'measuredVelocity', robot._measuredVelocity))

        ex = targetVelocity[0] - measuredVelocity[0]
        ey = targetVelocity[1] - measuredVelocity[1]
        ez = targetVelocity[2] - measuredVelocity[2]
        ex_sum = sum(self._e_stack[0])
        ey_sum = sum(self._e_stack[1])
        ez_sum = sum(self._e_stack[2])

        vx = self._calc(ex, self._prev_e[0], ex_sum, Kps[0], Kds[0], Kis[0])
        vy = self._calc(ey, self._prev_e[1], ey_sum, Kps[1], Kds[1], Kis[1])
        wz = self._calc(ez, self._prev_e[2], ez_sum, Kps[2], Kds[2], Kis[2])
        self._prev_e = [ex, ey, ez]
        self._e_stack[0].append(ex)
        stack_max = self._stack_length
        if len(self._e_stack[0]) > stack_max:
            self._e_stack[0].pop(0)

        return [vx, vy, wz]
        # return [ self._calc(Vtarget, Vcurrent, Kp) for Vtarget, Vcurrent, Kp in zip(targetVelocity, measuredVelocity, Kps)]
