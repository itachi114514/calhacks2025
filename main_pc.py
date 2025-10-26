import cv2

from video_streamer import VideoStreamer
from detector import Detector
import asyncio
from math import sqrt
from numpy import arctan2
from Sender import WebSocketServer

import matplotlib

# 同样，显式设置后端以确保兼容性
matplotlib.use('TkAgg')

import numpy as np
import matplotlib.pyplot as plt
import time
import random
from collections import deque


class LineChartVisualizer:
    """
    一个用于实时可视化6个值（来自两个3元素元组）变化的类。
    """

    def __init__(self, labels=None, max_points=100, y_range=None):
        """
        初始化可视化窗口和设置。

        参数:
        labels (list of str, optional): 长度为6的字符串列表，用于图例。
                                        如果为None，则使用默认标签。
        max_points (int): 图表上显示的最大数据点数量，用于创建滚动窗口效果。
        y_range (tuple, optional): 一个 (min, max) 元组，用于固定Y轴的范围。
                                   如果为None，则Y轴会自动缩放。
        """
        # 1. 初始化图表和2D坐标系
        self.fig, self.ax = plt.subplots(figsize=(12, 7))
        plt.ion()  # 开启交互模式

        # 2. 数据存储
        self.max_points = max_points
        # 使用 collections.deque 可以高效地在列表两端添加和删除元素
        self.data_history = [deque(maxlen=max_points) for _ in range(6)]
        self.timesteps = deque(maxlen=max_points)
        self.current_step = 0

        # 3. 设置图表美学
        # 如果没有提供标签，则创建默认标签
        if labels is None or len(labels) != 6:
            self.labels = [f'Tuple1_Val{i + 1}' for i in range(3)] + \
                          [f'Tuple2_Val{i + 1}' for i in range(3)]
        else:
            self.labels = labels

        # 4. 创建6个空的折线对象
        # ax.plot返回一个列表，我们取第一个元素
        self.lines = [self.ax.plot([], [], label=self.labels[i])[0] for i in range(6)]

        # 5. 设置静态图表属性
        self.ax.legend()
        self.ax.grid(True)
        self.ax.set_title("Realtime Accel Gyro 6-Value Line Graph")
        self.ax.set_xlabel("Time Step")
        self.ax.set_ylabel("Value")

        # 如果指定了Y轴范围，则设置它
        self.y_range = y_range
        if self.y_range:
            self.ax.set_ylim(self.y_range[0], self.y_range[1])

        # 6. 显示窗口
        self.fig.show()
        # plt.pause(0.1)

    def update(self, tuple1, tuple2):
        """
        接收两个新的3元素元组并更新折线图。

        参数:
        tuple1 (tuple or list): 包含3个数值的第一个元组。
        tuple2 (tuple or list): 包含3个数值的第二个元组。
        """
        # 1. 数据验证
        if len(tuple1) != 3 or len(tuple2) != 3:
            print("错误: 输入数据必须是两个长度为3的元组或列表。")
            return

        # 2. 合并数据并更新历史记录
        new_values = list(tuple1) + list(tuple2)
        self.timesteps.append(self.current_step)
        for i in range(6):
            self.data_history[i].append(new_values[i])

        self.current_step += 1

        # 3. 更新6条折线的数据
        for i in range(6):
            self.lines[i].set_data(self.timesteps, self.data_history[i])

        # 4. 重新计算并调整坐标轴范围
        # self.ax.relim() 会根据所有线条的数据重新计算限制
        self.ax.relim()
        # self.ax.autoscale_view() 会应用新的限制
        self.ax.autoscale_view()

        # 如果Y轴范围是固定的，则重新应用它 (autoscale可能会覆盖它)
        if self.y_range:
            self.ax.set_ylim(self.y_range[0], self.y_range[1])
        # 确保X轴范围与数据同步
        self.ax.set_xlim(min(self.timesteps), max(self.timesteps) if self.timesteps else 1)

        # 5. 强制刷新画布
        self.fig.canvas.draw()
        self.fig.canvas.flush_events()


# # --- 使用示例 ---
# if __name__ == '__main__':
#     # 假设我们正在监控一个IMU传感器（加速度计和陀螺仪）
#     # 创建自定义标签
#     sensor_labels = ['Accel_X', 'Accel_Y', 'Accel_Z', 'Gyro_X', 'Gyro_Y', 'Gyro_Z']
#
#     # 创建可视化类的实例
#     # y_range=(-100, 100) 可以固定Y轴范围，让变化更直观
#     line_visualizer = LineChartVisualizer(labels=sensor_labels, max_points=100, y_range=(-100, 100))
#
#     # 你的主循环
#     try:
#         # 模拟运行200次更新
#         for i in range(200):
#             # 模拟从传感器获取数据
#             # 加速度数据在-50到50之间波动
#             accel_data = (random.uniform(-50, 50), random.uniform(-50, 50), random.uniform(-50, 50))
#             # 陀螺仪数据在-90到90之间波动
#             gyro_data = (random.uniform(-90, 90), random.uniform(-90, 90), random.uniform(-90, 90))
#
#             print(f"正在更新第 {i + 1} 帧...")
#
#             # 调用update方法，推送新数据
#             line_visualizer.update(accel_data, gyro_data)
#
#             # 模拟数据更新的间隔
#             time.sleep(0.1)
#
#     except Exception as e:
#         print(f"程序结束或发生错误: {e}")
#     finally:
#         print("主循环结束。")
#         plt.ioff()
#         plt.show()  # 保持窗口打开直到用户手动关闭

def to_polar(x, z):
    r = sqrt(x**2 + z**2)
    theta = arctan2(x, z)
    return r, theta

def get_point(points, cX, cY):
    try:
        point = points[cY*1280 + cX]
    except IndexError as e:
        print(f"IndexError: {e} for cX={cX}, cY={cY}")
        # return None, None
        exit(1)
    x, y, z = point
    return x, y, z


def get_normally_distributed_point_in_contour(contour,
                                              center_point,
                                              std_dev_scale=0.25,
                                              max_attempts=500):
    """
    在给定的轮廓内，以指定的中心点为均值进行正态分布采样，返回一个随机点。

    Args:
        contour (np.ndarray): 轮廓的点集，通常来自YOLOv8结果的 masks.xy[i]。
        center_point (tuple): 采样的中心点 (cx, cy)，作为正态分布的均值。
        std_dev_scale (float): 标准差的缩放因子。标准差将根据轮廓的宽高计算，
                               此因子用于调整分布的离散程度（值越小，点越集中在中心）。
        max_attempts (int): 为防止无限循环而设置的最大尝试次数。

    Returns:
        tuple: 在轮廓内的随机点 (x, y) 坐标，如果超过最大尝试次数仍未找到，则返回 None。
    """
    # 确保轮廓是OpenCV兼容的整数类型
    contour_int = contour.astype(np.int32)

    # 1. 计算轮廓的边界框以确定分布的标准差
    x, y, w, h = cv2.boundingRect(contour_int)

    # 如果宽度或高度为0，无法采样，直接返回中心点（如果它在轮廓内）
    if w == 0 or h == 0:
        if cv2.pointPolygonTest(contour_int, center_point, False) >= 0:
            return tuple(map(int, center_point))
        else:
            return None

    # 2. 设置正态分布的均值和协方差矩阵
    mean = center_point
    # 使用边界框的宽高和缩放因子来定义标准差
    std_dev_x = w * std_dev_scale
    std_dev_y = h * std_dev_scale
    # 构建协方差矩阵（假设x和y独立）
    covariance_matrix = np.array([[std_dev_x ** 2, 0], [0, std_dev_y ** 2]])

    # 3. 循环采样，直到找到在轮廓内的点
    for _ in range(max_attempts):
        # 从2D正态分布中生成一个点
        random_point = np.random.multivariate_normal(mean, covariance_matrix)

        # 将浮点坐标转换为整数元组
        point_to_check = (int(random_point[0]), int(random_point[1]))

        # 4. 检查点是否在轮廓内部
        if cv2.pointPolygonTest(contour_int, point_to_check, False) >= 0:
            return point_to_check  # 找到有效点，返回结果

    # 如果达到最大尝试次数，则返回None
    return None

async def main():
    isAnotate = True
    isSaving = True
    if isSaving:
        frame_index = 0
        import os
        import numpy as np
        SAVE_DIRECTORY = "point_cloud_data"
        fps = 30
        w = 1280
        h = 720
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        out = cv2.VideoWriter('output.mp4', fourcc, fps, (int(w), int(h)))
        out_depth = cv2.VideoWriter('depth.mp4', fourcc, fps, (int(w), int(h)))
    sensor_labels = ['Accel_X', 'Accel_Y', 'Accel_Z', 'Gyro_X', 'Gyro_Y', 'Gyro_Z']

    # 创建可视化类的实例
    # y_range=(-100, 100) 可以固定Y轴范围，让变化更直观
    # line_visualizer = LineChartVisualizer(labels=sensor_labels, max_points=100, y_range=(-100, 100))

    Server = WebSocketServer('0.0.0.0', 8765)
    asyncio.create_task(Server.start())
    isCallback = True
    streamer = VideoStreamer(isCallback=isCallback)
    detector = Detector(model_path="yolo11x-seg.pt", isTracked=True, isAnnotate=isAnotate)
    if isSaving:
        index = 0
    try:
        while True:
            color_image, depth_image, points, accel, gyro = await streamer.get_frame()
            # line_visualizer.update(accel, gyro)
            if isSaving:
                np.save(f"./imu_npy/accelGyro.npy{index:06d}", np.array([*accel, *gyro]))
                index+=1
            if color_image is not None and depth_image is not None:
                detector.points = points
                img = detector.detect(color_image)
                cls_id = detector.get_class_id()
                if not cls_id:
                    continue
                points_2d = detector.calculate_centroid()
                points_2d_box_center = detector.get_box_center()
                assert len(points_2d_box_center) == len(points_2d)
                # print("cls_id=", cls_id)
                # print("points_2d=", points_2d)
                polars = []
                cls_id_new = []
                for i, (cX, cY) in enumerate(points_2d):
                    print("cx,cy=", cX, cY)
                    if cY * 1280 + cX >= 921600 or cY * 1280 + cX < 0:
                        continue
                    point = get_point(points, cX, cY)
                    if point == (0.0, 0.0, 0.0):
                        # 使用盒子中心点尝试获取更可靠的深度信息
                        cX_box, cY_box = points_2d_box_center[i]
                        point = get_point(points, int(cX_box), int(cY_box))
                        if point == (0.0, 0.0, 0.0):
                            # 从mask中随机选取，正态分布靠近中心，直到找到非零点
                            cX_rand, cY_rand = get_normally_distributed_point_in_contour(detector.result.masks.xy[i], (cX, cY))
                            point = get_point(points, int(cX_rand), int(cY_rand))
                            if point is None:
                                point = (0.0, 0.0, 0.0)

                    print("point=", point)
                    if point is None:
                        continue
                    x, _, z = point
                    r, theta = to_polar(float(x), float(z))
                    if r>250:
                        continue
                    cls_id_new.append(cls_id[i])
                    polars.append((r, theta))
                # if point is None:
                #     continue
                assert len(cls_id_new) == len(polars)
                zipped = [tuple([a, *b]) for a, b in zip(cls_id_new, polars)]
                await Server.put_message(zipped)
                if isAnotate:
                    cv2.imshow("Video Streamer", img)
                if points is None:
                    continue
                if isSaving:
                    # 保存视频
                    out.write(img)
                    out_depth.write(depth_image)
                    # 使用 zero-padding 格式化文件名，确保后续能正确排序
                    filename = f"frame_{frame_index:06d}.npy"
                    filepath = os.path.join(SAVE_DIRECTORY, filename)
                    np.save(filepath, points)
                    print(f"[{frame_index}] 已保存点云: {filepath}")
                    frame_index += 1
                if cv2.waitKey(1) & 0xFF == 27:
                    break
                # Sender.encode_and_send(zipped)

                # print(points.shape)
    finally:
        streamer.release()
asyncio.run(main())