#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
import time

class LineFollower(Node):
    def __init__(self):
        super().__init__('line_follower')
        self.cmd_pub = self.create_publisher(Twist, '/cmd_vel', 10)
        self.timer = self.create_timer(1.0, self.timer_cb)  # раз в секунду
        self.counter = 0
        self.get_logger().info("TEST MODE: Publishing cmd_vel every second")
    
    def timer_cb(self):
        cmd = Twist()
        
        # Простой тест: едем 3 секунды, стоп 1 секунду
        if self.counter % 4 < 3:
            cmd.linear.x = -0.5
            self.get_logger().info("Moving forward")
        else:
            cmd.linear.x = 0.0
            self.get_logger().info("Stopping")
        
        self.cmd_pub.publish(cmd)
        self.counter += 1

def main():
    rclpy.init()
    node = LineFollower()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
