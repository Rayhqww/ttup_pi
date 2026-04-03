#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Range
from geometry_msgs.msg import Twist
import serial
import time

class ESPBridge(Node):
    def __init__(self):
        super().__init__('esp_bridge')
        
        # Serial к ESP32 (check port!)
        try:
            self.ser = serial.Serial('/dev/ttyAMA0', 115200, timeout=0.1)
            self.get_logger().info("Connected to /dev/ttyAMA0")
        except Exception as e:
            self.get_logger().error(f"Failed /dev/ttyAMA0: {e}")
            try:
                self.ser = serial.Serial('/dev/ttyUSB0', 115200, timeout=0.1)
                self.get_logger().info("Connected to /dev/ttyUSB0")
            except Exception as e2:
                self.get_logger().fatal(f"No serial: {e2}")
                raise
        
        time.sleep(2)  # ESP32 boot
        
        # publish ultrasonic distance (like in Gazebo!)
        self.ultra_pub = self.create_publisher(Range, '/ultrasonic', 10)
        
        # subscriber (like in rqt/Gazebo!)
        self.cmd_sub = self.create_subscription(Twist, '/cmd_vel', self.cmd_cb, 10)
        
        # timer for sensor to read
        self.create_timer(0.1, self.read_loop)
        
        self.get_logger().info("ESP Bridge ready!")
    
    def read_loop(self):
        """read D:45 from ESP32"""
        try:
            while self.ser.in_waiting:
                line = self.ser.readline().decode().strip()
                if line.startswith("D:"):
                    dist_cm = int(line.split(":")[1])
                    dist_m = dist_cm / 100.0
                    
                    # publish like in gazebo (meters)
                    msg = Range()
                    msg.header.stamp = self.get_clock().now().to_msg()
                    msg.header.frame_id = "ultrasonic_sensor"
                    msg.radiation_type = Range.ULTRASOUND
                    msg.field_of_view = 0.5
                    msg.min_range = 0.02
                    msg.max_range = 4.0
                    msg.range = dist_m
                    
                    self.ultra_pub.publish(msg)
                    
        except Exception as e:
            self.get_logger().error(f"Serial read error: {e}")
    
    def cmd_cb(self, msg: Twist):
        """Twist -> F/L/R/S for ESP32"""
        linear = msg.linear.x
        angular = msg.angular.z
        
        # convert commands
        if abs(linear) < 0.05 and abs(angular) < 0.1:
            cmd = "S"
        elif angular > 0.1:  # left
            cmd = "L"
        elif angular < -0.1:  # right
            cmd = "R"
        elif linear > 0:  # forward
            cmd = "F"
        else:
            cmd = "B"  # backward
        
        self.ser.write(f"{cmd}\n".encode())
        self.get_logger().debug(f"Sent: {cmd}")

def main():
    rclpy.init()
    node = ESPBridge()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()