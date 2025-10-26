# Real-Time 3D Object Tracking and Servo Motor Control System

## Project Description

This project is a real-time 3D object detection, tracking, and servo motor control system. It utilizes a 3D camera to capture color, depth, and point cloud data. A YOLOv8 segmentation model processes the video feed to detect and track objects of interest. The system then calculates the 3D position of these objects, converts their Cartesian coordinates to polar coordinates (distance and angle), and maps this information to control a series of servo motors.

The system is designed with a client-server architecture. The PC (server) handles the heavy processing tasks, including running the YOLO model and processing the 3D data. The Raspberry Pi (client) receives the processed data and controls the servo motors accordingly. This distributed approach allows for efficient real-time performance.

## Features

*   **Real-time 3D Object Detection:** Utilizes a 3D camera to capture and process color, depth, and point cloud data in real-time.
*   **Object Segmentation and Tracking:** Employs a YOLOv8-based segmentation model to accurately detect and track multiple objects within the camera's field of view.
*   **3D Localization:** Calculates the 3D coordinates of detected objects by leveraging the point cloud data.
*   **Coordinate Transformation:** Converts the 3D Cartesian coordinates of objects into polar coordinates (distance and angle) for intuitive mapping to the servo motor array.
*   **Servo Motor Control:** The system maps the polar coordinates of detected objects to specific servo motors, enabling physical interaction or representation of the objects' positions.
*   **Client-Server Architecture:** A robust WebSocket-based client-server model allows for the computationally intensive tasks to be performed on a PC, while a lightweight client on a Raspberry Pi handles the real-time servo motor control.
*   **Data Visualization:** Includes tools for visualizing the 3D point cloud, servo motor angles, and IMU data in real-time.

## System Architecture

The system is composed of two main components: a PC-side application (the server) and a Raspberry Pi-side application (the client).

```
+------------------+      +----------------------+      +-----------------+
|    3D Camera     |----->|     PC (Server)      |----->| Raspberry Pi    |
| (Color, Depth,   |      | - YOLOv8 Detection   |      |   (Client)      |
|  Point Cloud)    |      | - 3D Localization    |      | - Receives      |
+------------------+      | - Coordinate         |      |   Servo Angles  |
                          |   Transformation     |      | - Controls      |
                          | - WebSocket Server   |      |   Servo Motors  |
                          +----------------------+      +-----------------+
```

1.  **Data Acquisition:** The `video_streamer.py` module on the PC captures the color, depth, and point cloud data from the 3D camera.
2.  **Object Detection and Tracking:** The `detector.py` module uses a YOLOv11x model to perform object segmentation and tracking on the incoming video stream.
3.  **3D Position Calculation:** The `main_pc.py` script calculates the 3D coordinates of the detected objects using the point cloud data.
4.  **Data Transmission:** The `Sender.py` module on the PC establishes a WebSocket server and sends the processed object data (class ID, distance, and angle) to the Raspberry Pi.
5.  **Data Reception:** The `Receiver.py` module on the Raspberry Pi connects to the WebSocket server and receives the servo angle data.
6.  **Servo Control:** The `servo.py` module on the Raspberry Pi uses the received data to control the angles of the connected servo motors.

## Getting Started

### Prerequisites

**Hardware:**

*   A PC with a dedicated GPU for running the YOLOv11x model.
*   A Raspberry Pi 5.
*   A 3D camera compatible with the Oak-D SDK.
*   Servo motors and a servo driver board PCA9685.

**Software:**

*   Python 3.8 or higher.
*   The required Python libraries for both the PC and the Raspberry Pi.

### Installation

1.  **Clone the repository:**
    ```bash
    git clone <repository-url>
    cd <repository-directory>
    ```

2.  **PC (Server) Setup:**
    *   Install the required Python libraries:
        ```bash
        pip install -r requirements_pc.txt
        ```
    *   Download the YOLOv8 segmentation model (`yolo11x-seg.pt`) and place it in the project's root directory.

3.  **Raspberry Pi (Client) Setup:**
    *   Install the required Python libraries:
        ```bash
        pip install -r requirements_pi.txt
        ```
    *   Ensure that the I2C interface is enabled on your Raspberry Pi for servo motor control.

## Usage

1.  **Start the Server on the PC:**
    *   Run the `main_pc.py` script:
        ```bash
        python main_pc.py
        ```
    *   The server will start and wait for a client connection.

2.  **Start the Client on the Raspberry Pi:**
    *   Make sure the Raspberry Pi is connected to the same network as the PC.
    *   Update the `uri` in `main_pi.py` to the IP address of your PC.
    *   Run the `main_pi.py` script:
        ```bash
        python main_pi.py
        ```
    *   The client will connect to the server, and the servo motors will start responding to the detected objects.

## Dependencies

### PC (Server)

*   `opencv-python`
*   `ultralytics`
*   `websockets`
*   `numpy`
*   `matplotlib`
*   `pyorbbecsdk`

### Raspberry Pi (Client)

*   `websockets`
*   `adafruit-pca9685`
*   `adafruit-circuitpython-servokit`
*   `asyncio`