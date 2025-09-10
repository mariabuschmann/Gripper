# DIGIT Projekt

# Bitte die folgenden Befehle im Terminal durchfuehren

$ cd

$ source /opt/ros/noetic/setup.bash

$ mkdir -p ur_ros_driver/src && cd ur_ros_driver/src

$ git clone git@git.tu-berlin.de:dwan/ur_ros_driver.git .

$ cd ..

$ sudo apt update -qq

$ rosdep update

$ rosdep install --from-paths src --ignore-src -y

# build the workspace
$ catkin_make

# activate the workspace (ie: source it)
$ source devel/setup.bash

# Library fuer YOLOv5
YOLOv5 Modell wurde auf einem Rechner mit Nvidia Grafikkarte trainiert, kann aber dank Pytorch auf jedem beliebigen Rechner verwendet werden.
Installation von Pytorch CPU Verion:
    pip3 install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu

# Greifer Einrichtung
Folge bitte die Schritte in dieser Anleitung
    https://github.com/ipa320/weiss_gripper_ieg76
Achtung: Es muss die Transition 0.7.2 Version installiert werden. (Python Library)
    pip install --force-reinstall transitions==0.7.2

# Nur Greifer ansteuern
1. roslaunch weiss_gripper_ieg76 srv_client.launch
2. rosrun weiss_gripper_ieg76 gripper_client.py
    die Parameter koennen in diesem Node angepasst werden, wie z.B. Open

# Schritte um den Prozess zu starten
1. IPv4 IP Adress von deinem PC zu 192.168.100.5 aendern
2. Ethernet Kabel anschliessen
3. Kalibrierdatei von dem Roboter erzeugen (einmalig), siehe https://github.com/UniversalRobots/Universal_Robots_ROS_Driver#extract-calibration-information
4. roslaunch ur_robot_driver ur5e_bringup.launch robot_ip:=192.168.100.100 kinematics_config:="${HOME}/my_robot_calibration.yaml"
    das ist der Beispiel-Command um die Kommunikation zu UR Robot herzustellen, pass diesen an dem Pfad von der Kalibrierdatei an
5. roslaunch ur_robot_driver robot.launch
    Mit diesem Command werden alle benoetigte ROS-Nodes gestartet, inklusive Robotersteuerung, DIGIT-Sensor, Kamera-Detektion und Greifer-Driver

# wichtige Dateien
alle wichtige ROS-Nodes und help Funktionen sind unter dem folgenden Pfad zu finden
ur_ros_driver/src/Universal_Robots_ROS_Driver/ur_robot_driver/scripts

CAD Dateien sind unter dem folgenden Pfad zu finden
/ur_ros_driver/src/CAD-Files