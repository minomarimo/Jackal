#!/usr/bin/env python3

import rclpy
from rclpy.executors import ExternalShutdownException
from std_msgs.msg import String

def main():
    global mypub
    rclpy.init()
    publishernode = rclpy.create_node('myfirstpublisher')
    mypub = publishernode.create_publisher(String, 'myfirsttopic', 1)
    publishernode.create_timer(0.1, mytimercallback)
    try:
        rclpy.spin(publishernode)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass

    publishernode.destroy_node()
    rclpy.try_shutdown()

def mytimercallback():
    global mypub
    mymsg = String()
    mymsg.data = 'Hello ROS2 Communication'
    mypub.publish(mymsg)


if __name__ == '__main__':
    main()
