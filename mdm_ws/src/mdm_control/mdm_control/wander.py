#!/usr/bin/env python3
import math, random
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from sensor_msgs.msg import LaserScan
from rclpy.qos import QoSProfile, QoSReliabilityPolicy, QoSHistoryPolicy

class Wander(Node):
    def __init__(self):
        super().__init__('wander')
        self.robot_name = self.declare_parameter('robot_name', 'drone_1').get_parameter_value().string_value
        self.linear_speed = self.declare_parameter('linear_speed', 0.6).get_parameter_value().double_value
        self.angular_speed = self.declare_parameter('angular_speed', 1.2).get_parameter_value().double_value
        self.avoid_thresh = self.declare_parameter('avoid_thresh', 0.6).get_parameter_value().double_value
        qos = QoSProfile(depth=10)
        qos.reliability = QoSReliabilityPolicy.BEST_EFFORT
        qos.history = QoSHistoryPolicy.KEEP_LAST
        self.cmd_pub = self.create_publisher(Twist, f'/model/{self.robot_name}/cmd_vel', 10)
        self.min_ranges = [float('inf')]*8
        for i in range(8):
            self.create_subscription(LaserScan, f'/{self.robot_name}/tof_{i}/scan',
                                     lambda msg, i=i: self.on_scan(i, msg), qos)
        self.timer = self.create_timer(0.1, self.on_timer)

    def on_scan(self, idx, msg: LaserScan):
        if msg.ranges:
            r = msg.ranges[0]
            self.min_ranges[idx] = r if math.isfinite(r) else float('inf')

    def on_timer(self):
        min_r = min(self.min_ranges)
        tw = Twist()
        if min_r < self.avoid_thresh:
            tw.linear.x = 0.1
            tw.angular.z = random.choice([-self.angular_speed, self.angular_speed])
        else:
            tw.linear.x = self.linear_speed
            tw.angular.z = random.uniform(-0.3, 0.3) * 0.3
        self.cmd_pub.publish(tw)

def main():
    rclpy.init()
    n = Wander()
    rclpy.spin(n)
    n.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
