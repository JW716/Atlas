#!/usr/bin/python3
import argparse
import ast
import time
import datetime
import os
import sys


def main():
    """system monitor main function
    """
    monitor = None
    default_log_folder = "system_monitor_{}".format(datetime.datetime.now().strftime('%Y-%m-%d_%H-%M-%S'))
    default_log_dir = os.path.join(os.getcwd(), default_log_folder)
    parser = argparse.ArgumentParser(description='ATLAS')
    parser.add_argument('-s', '--serial', type=str, help='device serial number')
    args = parser.parse_args()
    log_dir = None

if __name__ == "__main__":
    main()
