# # import rclpy
# # from rclpy.node import Node
# # from sensor_msgs.msg import Image
# # from geometry_msgs.msg import PoseStamped
# # from cv_bridge import CvBridge
# # import cv2
# # import numpy as np
# # import time
# # import apriltag  # AprilTag detector

# # class AprilTagDetectorNode(Node):
# #     def __init__(self):
# #         super().__init__('apriltag_detector')
# #         self.bridge = CvBridge()

# #         # ROS2 subscriber & publisher
# #         self.image_sub = self.create_subscription(
# #             Image, '/camera/camera/color/image_raw', self.image_callback, 10
# #         )
# #         self.pose_pub = self.create_publisher(PoseStamped, '/apriltag_pose', 10)

# #         # Timer to limit publishing rate
# #         self.last_publish_time = time.time()
# #         self.publish_interval = 2.0  # seconds

# #         # Camera intrinsics (replace with your calibration!)
# #         self.camera_matrix = np.array([[615.0, 0, 320.0],
# #                                        [0, 615.0, 240.0],
# #                                        [0, 0, 1]])
# #         self.dist_coeffs = np.zeros((5, 1))

# #         # AprilTag detector
# #         self.at_detector = apriltag.Detector()

# #         # Marker size in meters
# #         self.tag_size = 0.08

# #         self.get_logger().info("AprilTag detector node started ✅")

# #     def image_callback(self, msg):
# #         # Convert ROS Image → OpenCV image
# #         cv_image = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')
# #         gray = cv2.cvtColor(cv_image, cv2.COLOR_BGR2GRAY)

# #         # Detect AprilTags
# #         detections = self.at_detector.detect(gray)

# #         for det in detections:
# #             # Extract corners
# #             corners = np.array(det.corners, dtype=np.float32)

# #             # Define 3D object points for tag corners
# #             half_size = self.tag_size / 2.0
# #             obj_points = np.array([
# #                 [-half_size,  half_size, 0],
# #                 [ half_size,  half_size, 0],
# #                 [ half_size, -half_size, 0],
# #                 [-half_size, -half_size, 0]
# #             ], dtype=np.float32)

# #             # SolvePnP for pose
# #             retval, rvec, tvec = cv2.solvePnP(obj_points, corners,
# #                                               self.camera_matrix, self.dist_coeffs)

# #             # Draw detection outline
# #             for i in range(4):
# #                 pt1 = tuple(corners[i].astype(int))
# #                 pt2 = tuple(corners[(i+1)%4].astype(int))
# #                 cv2.line(cv_image, pt1, pt2, (0,255,0), 2)
# #             cv2.circle(cv_image, tuple(det.center.astype(int)), 5, (0,0,255), -1)

# #             # Draw axes
# #             cv2.drawFrameAxes(cv_image, self.camera_matrix, self.dist_coeffs,
# #                               rvec, tvec, self.tag_size/2)

# #             # Publish pose every N seconds
# #             current_time = time.time()
# #             if current_time - self.last_publish_time >= self.publish_interval:
# #                 pose_msg = PoseStamped()
# #                 pose_msg.header.stamp = self.get_clock().now().to_msg()
# #                 pose_msg.header.frame_id = 'camera_frame'

# #                 tvec_m = tvec.flatten()  # meters
# #                 pose_msg.pose.position.x = tvec_m[0]
# #                 pose_msg.pose.position.y = tvec_m[1]
# #                 pose_msg.pose.position.z = tvec_m[2]

# #                 rot_matrix, _ = cv2.Rodrigues(rvec)
# #                 quat = self.rotation_matrix_to_quaternion(rot_matrix)
# #                 pose_msg.pose.orientation.x = quat[0]
# #                 pose_msg.pose.orientation.y = quat[1]
# #                 pose_msg.pose.orientation.z = quat[2]
# #                 pose_msg.pose.orientation.w = quat[3]

# #                 self.pose_pub.publish(pose_msg)
# #                 self.last_publish_time = current_time

# #                 self.get_logger().info(
# #                     f"Published pose for tag {det.tag_id}: "
# #                     f"tvec (m) = {tvec_m}, quat = {quat}"
# #                 )

# #         # Show image with detections
# #         cv2.imshow("AprilTag Detection", cv_image)
# #         cv2.waitKey(1)

# #     def rotation_matrix_to_quaternion(self, R):
# #         q = np.zeros(4)
# #         trace = np.trace(R)
# #         if trace > 0:
# #             s = 0.5 / np.sqrt(trace + 1.0)
# #             q[3] = 0.25 / s
# #             q[0] = (R[2,1] - R[1,2]) * s
# #             q[1] = (R[0,2] - R[2,0]) * s
# #             q[2] = (R[1,0] - R[0,1]) * s
# #         else:
# #             if (R[0,0] > R[1,1]) and (R[0,0] > R[2,2]):
# #                 s = 2.0 * np.sqrt(1.0 + R[0,0] - R[1,1] - R[2,2])
# #                 q[3] = (R[2,1] - R[1,2]) / s
# #                 q[0] = 0.25 * s
# #                 q[1] = (R[0,1] + R[1,0]) / s
# #                 q[2] = (R[0,2] + R[2,0]) / s
# #             elif R[1,1] > R[2,2]:
# #                 s = 2.0 * np.sqrt(1.0 + R[1,1] - R[0,0] - R[2,2])
# #                 q[3] = (R[0,2] - R[2,0]) / s
# #                 q[0] = (R[0,1] + R[1,0]) / s
# #                 q[1] = 0.25 * s
# #                 q[2] = (R[1,2] + R[2,1]) / s
# #             else:
# #                 s = 2.0 * np.sqrt(1.0 + R[2,2] - R[0,0] - R[1,1])
# #                 q[3] = (R[1,0] - R[0,1]) / s
# #                 q[0] = (R[0,2] + R[2,0]) / s
# #                 q[1] = (R[1,2] + R[2,1]) / s
# #                 q[2] = 0.25 * s
# #         return q  # [x, y, z, w]

# # def main(args=None):
# #     rclpy.init(args=args)
# #     node = AprilTagDetectorNode()
# #     try:
# #         rclpy.spin(node)
# #     except KeyboardInterrupt:
# #         node.get_logger().info("Shutting down AprilTag detector...")
# #     finally:
# #         node.destroy_node()
# #         rclpy.shutdown()
# #         cv2.destroyAllWindows()

# # if __name__ == '__main__':
# #     main()

# #!/usr/bin/env python3
# import rclpy
# from rclpy.node import Node
# from sensor_msgs.msg import Image, CameraInfo
# from geometry_msgs.msg import PoseStamped
# from cv_bridge import CvBridge
# import cv2
# import numpy as np
# import time
# from collections import deque
# import apriltag


# class AprilTagDetectorNode(Node):
#     def __init__(self):
#         super().__init__('apriltag_detector')
#         self.bridge = CvBridge()

#         # Subscribers
#         self.image_sub = self.create_subscription(
#             Image, '/camera/camera/color/image_raw', self.image_callback, 10
#         )
#         self.camera_info_sub = self.create_subscription(
#             CameraInfo, '/camera/camera/color/camera_info', self.camera_info_callback, 10
#         )

#         # Publisher
#         self.pose_pub = self.create_publisher(PoseStamped, '/apriltag_pose', 10)

#         # Camera intrinsics (will be updated from CameraInfo)
#         self.camera_matrix = np.array([[615.0, 0, 320.0],
#                                        [0, 615.0, 240.0],
#                                        [0, 0, 1]], dtype=np.float64)
#         self.dist_coeffs = np.zeros((5, 1), dtype=np.float64)
#         self.camera_info_received = False

#         # AprilTag detector (default: tag36h11)
#         options = apriltag.DetectorOptions(families="tag36h11")
#         self.at_detector = apriltag.Detector(options)

#         # Marker size (meters) → MEASURE your printed tag size!
#         self.tag_size = 0.1

#         # Publish control
#         self.last_publish_time = time.time()
#         self.publish_interval = 0.1  # ~10 Hz

#         # History buffer for smoothing translations
#         self.tvec_history = deque(maxlen=5)

#         self.get_logger().info("AprilTag detector node started ✅")

#     def camera_info_callback(self, msg: CameraInfo):
#         """Update camera intrinsics from /camera_info topic"""
#         K = np.array(msg.k).reshape((3, 3))
#         D = np.array(msg.d, dtype=np.float64)
#         if D.size == 0:
#             D = np.zeros((5,), dtype=np.float64)
#         self.camera_matrix = K
#         self.dist_coeffs = D.reshape((D.size, 1))
#         self.camera_info_received = True

#     def image_callback(self, msg):
#         """Process incoming image and detect AprilTags"""
#         cv_image = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')
#         gray = cv2.cvtColor(cv_image, cv2.COLOR_BGR2GRAY)

#         detections = self.at_detector.detect(gray)

#         for det in detections:
#             img_pts = np.array(det.corners, dtype=np.float32)

#             # Refine corners
#             criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 30, 0.001)
#             cv2.cornerSubPix(gray, img_pts.reshape(-1, 1, 2), (5, 5), (-1, -1), criteria)
#             img_pts = img_pts.reshape(4, 2)

#             # 3D object points (in tag frame, meters)
#             half = self.tag_size / 2.0
#             obj_pts = np.array([
#                 [-half,  half, 0.0],  # top-left
#                 [ half,  half, 0.0],  # top-right
#                 [ half, -half, 0.0],  # bottom-right
#                 [-half, -half, 0.0],  # bottom-left
#             ], dtype=np.float64)

#             # Choose PnP flag
#             if hasattr(cv2, 'SOLVEPNP_IPPE_SQUARE'):
#                 pnp_flag = cv2.SOLVEPNP_IPPE_SQUARE
#             elif hasattr(cv2, 'SOLVEPNP_IPPE'):
#                 pnp_flag = cv2.SOLVEPNP_IPPE
#             else:
#                 pnp_flag = cv2.SOLVEPNP_ITERATIVE

#             retval, rvec, tvec = cv2.solvePnP(
#                 obj_pts, img_pts, self.camera_matrix, self.dist_coeffs, flags=pnp_flag
#             )

#             # Refine with LM if available
#             try:
#                 rvec, tvec = cv2.solvePnPRefineLM(
#                     obj_pts, img_pts, self.camera_matrix, self.dist_coeffs, rvec, tvec
#                 )
#             except Exception:
#                 pass

#             # Smoothing
#             t = tvec.flatten()
#             self.tvec_history.append(t)
#             avg_t = np.mean(np.array(self.tvec_history), axis=0)

#             # Distances
#             forward_z = avg_t[2]  # meters
#             euclidean_dist = np.linalg.norm(avg_t)

#             # Build PoseStamped
#             pose_msg = PoseStamped()
#             pose_msg.header.stamp = self.get_clock().now().to_msg()
#             pose_msg.header.frame_id = 'camera_frame'
#             pose_msg.pose.position.x = float(avg_t[0])
#             pose_msg.pose.position.y = float(avg_t[1])
#             pose_msg.pose.position.z = float(avg_t[2])

#             R_mat, _ = cv2.Rodrigues(rvec)
#             quat = self.rotation_matrix_to_quaternion(R_mat)
#             pose_msg.pose.orientation.x = float(quat[0])
#             pose_msg.pose.orientation.y = float(quat[1])
#             pose_msg.pose.orientation.z = float(quat[2])
#             pose_msg.pose.orientation.w = float(quat[3])

#             # Publish (rate-limited)
#             cur = time.time()
#             if cur - self.last_publish_time >= self.publish_interval:
#                 self.pose_pub.publish(pose_msg)
#                 self.last_publish_time = cur
#                 self.get_logger().info(
#                     f"Tag {det.tag_id}: Z={forward_z:.3f} m, Dist={euclidean_dist:.3f} m"
#                 )

#             # Draw marker and distance on image
#             for i in range(4):
#                 pt1 = tuple(img_pts[i].astype(int))
#                 pt2 = tuple(img_pts[(i + 1) % 4].astype(int))
#                 cv2.line(cv_image, pt1, pt2, (0, 255, 0), 2)
#             center = tuple(np.round(det.center).astype(int))
#             cv2.circle(cv_image, center, 4, (0, 0, 255), -1)
#             cv2.putText(cv_image, f"Z={forward_z:.3f}m", (center[0] + 10, center[1]),
#                         cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 0, 0), 2)

#         cv2.imshow("AprilTag Detection", cv_image)
#         cv2.waitKey(1)

#     def rotation_matrix_to_quaternion(self, R):
#         """Convert rotation matrix to quaternion [x,y,z,w]"""
#         q = np.zeros(4)
#         trace = np.trace(R)
#         if trace > 0:
#             s = 0.5 / np.sqrt(trace + 1.0)
#             q[3] = 0.25 / s
#             q[0] = (R[2, 1] - R[1, 2]) * s
#             q[1] = (R[0, 2] - R[2, 0]) * s
#             q[2] = (R[1, 0] - R[0, 1]) * s
#         else:
#             if (R[0, 0] > R[1, 1]) and (R[0, 0] > R[2, 2]):
#                 s = 2.0 * np.sqrt(1.0 + R[0, 0] - R[1, 1] - R[2, 2])
#                 q[3] = (R[2, 1] - R[1, 2]) / s
#                 q[0] = 0.25 * s
#                 q[1] = (R[0, 1] + R[1, 0]) / s
#                 q[2] = (R[0, 2] + R[2, 0]) / s
#             elif R[1, 1] > R[2, 2]:
#                 s = 2.0 * np.sqrt(1.0 + R[1, 1] - R[0, 0] - R[2, 2])
#                 q[3] = (R[0, 2] - R[2, 0]) / s
#                 q[0] = (R[0, 1] + R[1, 0]) / s
#                 q[1] = 0.25 * s
#                 q[2] = (R[1, 2] + R[2, 1]) / s
#             else:
#                 s = 2.0 * np.sqrt(1.0 + R[2, 2] - R[0, 0] - R[1, 1])
#                 q[3] = (R[1, 0] - R[0, 1]) / s
#                 q[0] = (R[0, 2] + R[2, 0]) / s
#                 q[1] = (R[1, 2] + R[2, 1]) / s
#                 q[2] = 0.25 * s
#         return q  # [x, y, z, w]


# def main(args=None):
#     rclpy.init(args=args)
#     node = AprilTagDetectorNode()
#     try:
#         rclpy.spin(node)
#     except KeyboardInterrupt:
#         node.get_logger().info("Shutting down AprilTag detector...")
#     finally:
#         node.destroy_node()
#         rclpy.shutdown()
#         cv2.destroyAllWindows()


# if __name__ == '__main__':
#     main()

#!/usr/bin/env python3
"""
Robust AprilTag detector node for ROS2.

Features / fixes:
- graceful errors when apriltag or scipy are missing (prints helpful hints)
- reads images from /image_raw (v4l2_camera)
- optional /camera_info support (if published) to get accurate intrinsics
- corner subpixel refinement
- uses IPPE_SQUARE / IPPE / ITERATIVE PnP flags
- fallback ordering attempts if tag pose ends up behind camera
- publishes PoseStamped (position in meters) and logs quaternion + roll/pitch/yaw (deg)
"""
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image, CameraInfo
from geometry_msgs.msg import PoseStamped
from cv_bridge import CvBridge
import cv2
import numpy as np
from collections import deque
import time
import math

# Try importing apriltag and give a clear error if missing
try:
    import apriltag
except Exception as e:
    raise RuntimeError(
        "Python package 'apriltag' not found. Install it with:\n"
        "  pip3 install apriltag\nor\n  pip install --user apriltag\n"
        "Then re-run this node."
    ) from e

# Optional: try using scipy for cleaner conversions (not strictly required)
_HAS_SCIPY = False
try:
    from scipy.spatial.transform import Rotation as SciPyRotation
    _HAS_SCIPY = True
except Exception:
    _HAS_SCIPY = False


def rotmat_to_quaternion(R):
    """Convert 3x3 rotation matrix to quaternion [x, y, z, w]."""
    q = np.zeros(4, dtype=np.float64)
    trace = np.trace(R)
    if trace > 0.0:
        s = 0.5 / math.sqrt(trace + 1.0)
        q[3] = 0.25 / s
        q[0] = (R[2, 1] - R[1, 2]) * s
        q[1] = (R[0, 2] - R[2, 0]) * s
        q[2] = (R[1, 0] - R[0, 1]) * s
    else:
        if (R[0, 0] > R[1, 1]) and (R[0, 0] > R[2, 2]):
            s = 2.0 * math.sqrt(1.0 + R[0, 0] - R[1, 1] - R[2, 2])
            q[3] = (R[2, 1] - R[1, 2]) / s
            q[0] = 0.25 * s
            q[1] = (R[0, 1] + R[1, 0]) / s
            q[2] = (R[0, 2] + R[2, 0]) / s
        elif R[1, 1] > R[2, 2]:
            s = 2.0 * math.sqrt(1.0 + R[1, 1] - R[0, 0] - R[2, 2])
            q[3] = (R[0, 2] - R[2, 0]) / s
            q[0] = (R[0, 1] + R[1, 0]) / s
            q[1] = 0.25 * s
            q[2] = (R[1, 2] + R[2, 1]) / s
        else:
            s = 2.0 * math.sqrt(1.0 + R[2, 2] - R[0, 0] - R[1, 1])
            q[3] = (R[1, 0] - R[0, 1]) / s
            q[0] = (R[0, 2] + R[2, 0]) / s
            q[1] = (R[1, 2] + R[2, 1]) / s
            q[2] = 0.25 * s
    return q  # [x,y,z,w]


def quaternion_to_euler_deg(q):
    """Convert quaternion [x,y,z,w] to roll,pitch,yaw in degrees (x=roll, y=pitch, z=yaw)."""
    x, y, z, w = q
    # roll (x-axis rotation)
    sinr_cosp = 2.0 * (w * x + y * z)
    cosr_cosp = 1.0 - 2.0 * (x * x + y * y)
    roll = math.atan2(sinr_cosp, cosr_cosp)
    # pitch (y-axis)
    sinp = 2.0 * (w * y - z * x)
    if abs(sinp) >= 1:
        pitch = math.copysign(math.pi / 2.0, sinp)
    else:
        pitch = math.asin(sinp)
    # yaw (z-axis)
    siny_cosp = 2.0 * (w * z + x * y)
    cosy_cosp = 1.0 - 2.0 * (y * y + z * z)
    yaw = math.atan2(siny_cosp, cosy_cosp)
    return np.degrees([roll, pitch, yaw])


class AprilTagDetectorNode(Node):
    def __init__(self):
        super().__init__('apriltag_detector')
        self.bridge = CvBridge()

        # Subscribe to image & optional camera_info
        self.image_sub = self.create_subscription(Image, '/camera/camera/color/image_raw', self.image_callback, 10)
        self.camera_info_sub = self.create_subscription(CameraInfo, '/camera/camera/color/camera_info', self.camera_info_callback, 10)

        # Publisher
        self.pose_pub = self.create_publisher(PoseStamped, '/apriltag_pose', 10)

        # Default intrinsics (use calibration for accurate distances)
        self.camera_matrix = np.array([[615.0, 0.0, 320.0],
                                       [0.0, 615.0, 240.0],
                                       [0.0, 0.0, 1.0]], dtype=np.float64)
        self.dist_coeffs = np.zeros((5, 1), dtype=np.float64)
        self.camera_info_received = False

        # Detector (family can be changed)
        options = apriltag.DetectorOptions(families="tag36h11")
        self.detector = apriltag.Detector(options)

        # IMPORTANT: set this to the real printed tag size (meters)
        self.tag_size = 0.05  # default 5 cm — change to your tag's actual size

        # smoothing buffer for translations
        self.tvec_history = deque(maxlen=5)

        # publishing control
        self.last_publish_time = time.time()
        self.publish_interval = 0.1

        self.get_logger().info("AprilTag detector node starting. SciPy present: %s" % _HAS_SCIPY)

    def camera_info_callback(self, msg: CameraInfo):
        try:
            K = np.array(msg.k).reshape((3, 3))
            D = np.array(msg.d, dtype=np.float64)
            if D.size == 0:
                D = np.zeros((5,), dtype=np.float64)
            self.camera_matrix = K
            self.dist_coeffs = D.reshape((D.size, 1))
            self.camera_info_received = True
            # don't spam logs
            if hasattr(self, '_logged_camera_info') is False:
                self.get_logger().info("Camera intrinsics received from /camera_info")
                self._logged_camera_info = True
        except Exception as e:
            self.get_logger().warning(f"Failed to parse CameraInfo: {e}")

    def _try_solve_pnp(self, obj_pts, img_pts):
        """Try solvePnP with a couple of strategies; return (success, rvec, tvec)."""
        # Choose PnP flag
        if hasattr(cv2, 'SOLVEPNP_IPPE_SQUARE'):
            pnp_flag = cv2.SOLVEPNP_IPPE_SQUARE
        elif hasattr(cv2, 'SOLVEPNP_IPPE'):
            pnp_flag = cv2.SOLVEPNP_IPPE
        else:
            pnp_flag = cv2.SOLVEPNP_ITERATIVE

        # primary attempt
        try:
            retval, rvec, tvec = cv2.solvePnP(obj_pts, img_pts, self.camera_matrix, self.dist_coeffs, flags=pnp_flag)
            if retval is False:
                # older OpenCV sometimes returns (rvec,tvec) directly; handle that below
                pass
        except Exception:
            # some OpenCV versions have different return signature — try alternative call
            try:
                rvec, tvec = cv2.solvePnP(obj_pts, img_pts, self.camera_matrix, self.dist_coeffs, flags=pnp_flag)
                retval = True
            except Exception as e:
                self.get_logger().debug(f"solvePnP primary failed: {e}")
                retval = False
                rvec = None
                tvec = None

        # If solution exists but marker ends up behind camera (z <= 0), try alternative orderings
        if retval:
            # ensure tvec shape (3,1)
            tv = np.array(tvec).reshape(3, 1)
            if tv[2, 0] <= 0:
                # try reversing corner order
                try:
                    retval2, rvec2, tvec2 = cv2.solvePnP(obj_pts, img_pts[::-1], self.camera_matrix, self.dist_coeffs, flags=pnp_flag)
                    tv2 = np.array(tvec2).reshape(3, 1)
                    if retval2 and tv2[2, 0] > 0:
                        return True, rvec2, tvec2
                except Exception:
                    pass
                # try rotating index order (0,3,2,1)
                try:
                    alt = img_pts[[0, 3, 2, 1]]
                    retval3, rvec3, tvec3 = cv2.solvePnP(obj_pts, alt, self.camera_matrix, self.dist_coeffs, flags=pnp_flag)
                    tv3 = np.array(tvec3).reshape(3, 1)
                    if retval3 and tv3[2, 0] > 0:
                        return True, rvec3, tvec3
                except Exception:
                    pass
                # fallback: still return first solution but warn
            return True, rvec, tvec
        return False, None, None

    def image_callback(self, msg: Image):
        # convert ROS Image to cv image
        try:
            frame = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')
        except Exception as e:
            self.get_logger().error(f"cv_bridge conversion failed: {e}")
            return

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        detections = []
        try:
            detections = self.detector.detect(gray)
        except Exception as e:
            self.get_logger().error(f"AprilTag detection failed: {e}")
            return

        for det in detections:
            # det.corners -> shape (4,2)
            img_pts = np.array(det.corners, dtype=np.float64).reshape(4, 2)

            # corner subpixel refinement (cv2 wants float32)
            try:
                corners32 = img_pts.astype(np.float32).reshape(-1, 1, 2)
                criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 30, 0.001)
                cv2.cornerSubPix(gray, corners32, (5, 5), (-1, -1), criteria)
                img_pts = corners32.reshape(4, 2).astype(np.float64)
            except Exception:
                pass  # not critical

            # object points in tag coordinate frame: assume order matches det.corners (tl, tr, br, bl)
            half = self.tag_size / 2.0
            obj_pts = np.array([
                [-half,  half, 0.0],  # top-left
                [ half,  half, 0.0],  # top-right
                [ half, -half, 0.0],  # bottom-right
                [-half, -half, 0.0],  # bottom-left
            ], dtype=np.float64)

            # Solve PnP (with fallbacks)
            success, rvec, tvec = self._try_solve_pnp(obj_pts, img_pts)
            if not success:
                self.get_logger().warning(f"solvePnP failed for tag {det.tag_id}")
                continue

            # refine solution if possible
            try:
                rvec, tvec = cv2.solvePnPRefineLM(obj_pts, img_pts, self.camera_matrix, self.dist_coeffs, rvec, tvec)
            except Exception:
                pass

            # ensure shapes
            rvec = np.array(rvec).reshape(3, 1)
            tvec = np.array(tvec).reshape(3, 1)

            # smoothing translations (meters)
            self.tvec_history.append(tvec.flatten())
            avg_t = np.mean(np.array(self.tvec_history), axis=0)

            # rotation matrix
            R_mat, _ = cv2.Rodrigues(rvec)

            # quaternion + RPY (use SciPy if present)
            if _HAS_SCIPY:
                try:
                    rot = SciPyRotation.from_matrix(R_mat)
                    quat = rot.as_quat()  # [x, y, z, w]
                    rpy = rot.as_euler('xyz', degrees=True)
                except Exception:
                    quat = rotmat_to_quaternion(R_mat)
                    rpy = quaternion_to_euler_deg(quat)
            else:
                quat = rotmat_to_quaternion(R_mat)
                rpy = quaternion_to_euler_deg(quat)

            # Build and publish PoseStamped (position in meters)
            pose_msg = PoseStamped()
            pose_msg.header.stamp = self.get_clock().now().to_msg()
            pose_msg.header.frame_id = 'camera_frame'
            pose_msg.pose.position.x = float(avg_t[0])
            pose_msg.pose.position.y = float(avg_t[1])
            pose_msg.pose.position.z = float(avg_t[2])
            pose_msg.pose.orientation.x = float(quat[0])
            pose_msg.pose.orientation.y = float(quat[1])
            pose_msg.pose.orientation.z = float(quat[2])
            pose_msg.pose.orientation.w = float(quat[3])

            cur = time.time()
            if cur - self.last_publish_time >= self.publish_interval:
                self.pose_pub.publish(pose_msg)
                self.last_publish_time = cur
                self.get_logger().info(
                    f"Tag {det.tag_id} | pos(m)={avg_t.round(3)} | quat={np.round(quat,4)} | RPY(deg)={np.round(rpy,2)}"
                )

            # Draw overlays
            try:
                # draw axis if OpenCV supports it
                cv2.drawFrameAxes(frame, self.camera_matrix, self.dist_coeffs, rvec, tvec, self.tag_size * 0.5)
            except Exception:
                # fallback: draw polygon and text
                pts = np.int32(img_pts).reshape((-1, 1, 2))
                cv2.polylines(frame, [pts], True, (0, 255, 0), 2)
                c = tuple(np.round(det.center).astype(int))
                cv2.circle(frame, c, 4, (0, 0, 255), -1)
                cv2.putText(frame, f"Z={avg_t[2]:.3f}m", (c[0] + 10, c[1]), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 0, 0), 2)

        # show window (works on desktop)
        cv2.imshow("AprilTag Detection", frame)
        cv2.waitKey(1)


def main(args=None):
    rclpy.init(args=args)
    node = AprilTagDetectorNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        node.get_logger().info("Shutdown requested")
    finally:
        node.destroy_node()
        rclpy.shutdown()
        try:
            cv2.destroyAllWindows()
        except Exception:
            pass


if __name__ == "__main__":
    main()

