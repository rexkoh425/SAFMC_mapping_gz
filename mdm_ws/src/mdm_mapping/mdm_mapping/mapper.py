#!/usr/bin/env python3
import math, numpy as np, rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, QoSReliabilityPolicy, QoSHistoryPolicy
from nav_msgs.msg import OccupancyGrid, MapMetaData
from std_msgs.msg import Header
from geometry_msgs.msg import Pose
from sensor_msgs.msg import LaserScan
from .utils import bresenham

def logit(p): return math.log(p/(1.0-p))

class Mapper(Node):
    def __init__(self):
        super().__init__('mdm_mapping')
        self.res = self.declare_parameter('resolution', 0.05).get_parameter_value().double_value
        self.w = int(self.declare_parameter('width', 400).get_parameter_value().integer_value or 400)
        self.h = int(self.declare_parameter('height', 400).get_parameter_value().integer_value or 400)
        self.ox = self.declare_parameter('origin_x', -10.0).get_parameter_value().double_value
        self.oy = self.declare_parameter('origin_y', -10.0).get_parameter_value().double_value
        self.robots = [str(x) for x in self.declare_parameter('robots', ['drone_1']).value]
        self.max_range = self.declare_parameter('max_range', 5.8).get_parameter_value().double_value
        self.l_occ = logit(self.declare_parameter('p_occ', 0.7).get_parameter_value().double_value)
        self.l_free = logit(self.declare_parameter('p_free', 0.3).get_parameter_value().double_value)
        self.l_min = self.declare_parameter('l_min', -4.0).get_parameter_value().double_value
        self.l_max = self.declare_parameter('l_max', 4.0).get_parameter_value().double_value

        qos = QoSProfile(depth=10)
        qos.reliability = QoSReliabilityPolicy.BEST_EFFORT
        qos.history = QoSHistoryPolicy.KEEP_LAST

        self.pose = {n: (0.0,0.0,0.0) for n in self.robots}
        for n in self.robots:
            self.create_subscription(Pose, f'/model/{n}/pose', lambda msg, n=n: self.on_pose(n, msg), 10)
            for i in range(8):
                self.create_subscription(LaserScan, f'/{n}/tof_{i}/scan', lambda msg, n=n, i=i: self.on_scan(n, i, msg), qos)

        self.grid = np.zeros((self.h, self.w), dtype=np.float32)
        self.pub = self.create_publisher(OccupancyGrid, '/map', 1)
        self.timer = self.create_timer(0.2, self.publish_map)

    def on_pose(self, name, msg: Pose):
        qx, qy, qz, qw = msg.orientation.x, msg.orientation.y, msg.orientation.z, msg.orientation.w
        siny_cosp = 2.0*(qw*qz + qx*qy)
        cosy_cosp = 1.0 - 2.0*(qy*qy + qz*qz)
        yaw = math.atan2(siny_cosp, cosy_cosp)
        self.pose[name] = (msg.position.x, msg.position.y, yaw)

    def world_to_map(self, x, y):
        mx = int((x - self.ox) / self.res)
        my = int((y - self.oy) / self.res)
        return mx, my

    def in_bounds(self, x, y):
        return 0 <= x < self.w and 0 <= y < self.h

    def on_scan(self, name, idx, msg: LaserScan):
        if not msg.ranges:
            return
        r = msg.ranges[0]
        if not math.isfinite(r):
            r = self.max_range
        sensor_yaw = math.radians(idx * 45.0)
        rx, ry, ryaw = self.pose.get(name, (0.0,0.0,0.0))
        yaw = ryaw + sensor_yaw
        sx, sy = rx, ry
        ex = sx + r * math.cos(yaw)
        ey = sy + r * math.sin(yaw)
        mx0, my0 = self.world_to_map(sx, sy)
        mx1, my1 = self.world_to_map(ex, ey)

        first = True
        for (x,y) in bresenham(mx0, my0, mx1, my1):
            if not self.in_bounds(x,y): continue
            if first:
                first = False
                continue
            self.grid[y, x] = np.clip(self.grid[y, x] + self.l_free, self.l_min, self.l_max)

        if math.isfinite(msg.ranges[0]) and msg.ranges[0] < (self.max_range - 1e-3):
            if self.in_bounds(mx1, my1):
                self.grid[my1, mx1] = np.clip(self.grid[my1, mx1] + self.l_occ, self.l_min, self.l_max)

    def publish_map(self):
        data = np.full((self.h, self.w), -1, dtype=np.int8)
        occ = 1.0 - 1.0 / (1.0 + np.exp(self.grid))
        known = (self.grid != 0)
        data[known] = (occ[known] * 100).astype(np.int8)

        msg = OccupancyGrid()
        msg.header = Header()
        msg.header.frame_id = 'map'
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.info = MapMetaData()
        msg.info.map_load_time = msg.header.stamp
        msg.info.resolution = self.res
        msg.info.width = self.w
        msg.info.height = self.h
        msg.info.origin.position.x = self.ox
        msg.info.origin.position.y = self.oy
        msg.info.origin.orientation.w = 1.0
        msg.data = data.flatten().tolist()
        self.pub.publish(msg)

def main():
    rclpy.init()
    n = Mapper()
    rclpy.spin(n)
    n.destroy_node()
    rclpy.shutdown()

if __name__ == "__main__":
    main()
