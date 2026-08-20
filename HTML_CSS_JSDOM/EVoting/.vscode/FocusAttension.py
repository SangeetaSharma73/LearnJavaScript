import cv2
import numpy as np
from collections import deque
import time

class AttentionDetector:
    def __init__(self):
        # Try to import mediapipe
        self.use_mediapipe = False
        try:
            import mediapipe as mp
            self.mp_face_mesh = mp.solutions.face_mesh
            self.face_mesh = self.mp_face_mesh.FaceMesh(
                max_num_faces=1,
                refine_landmarks=True,
                min_detection_confidence=0.5,
                min_tracking_confidence=0.5
            )
            self.mp_drawing = mp.solutions.drawing_utils
            self.use_mediapipe = True
            print("Using MediaPipe for face detection")
            
            # Eye landmarks indices
            self.LEFT_EYE = [33, 160, 158, 133, 153, 144]
            self.RIGHT_EYE = [362, 385, 387, 263, 373, 380]
            
        except (ImportError, AttributeError) as e:
            print(f"MediaPipe not available: {e}")
            print("Using OpenCV Haar Cascades instead")
            # Fallback to OpenCV
            self.face_cascade = cv2.CascadeClassifier(
                cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
            )
            self.eye_cascade = cv2.CascadeClassifier(
                cv2.data.haarcascades + 'haarcascade_eye.xml'
            )
        
        # Attention metrics
        self.attention_score = 0
        self.eye_closure_frames = 0
        self.attention_history = deque(maxlen=30)  # 1 second at 30fps
        self.last_attention_time = time.time()
        
    def calculate_ear(self, eye_landmarks):
        """Calculate Eye Aspect Ratio (EAR) to detect blinks/closure"""
        # Vertical distances
        v1 = np.linalg.norm(eye_landmarks[1] - eye_landmarks[5])
        v2 = np.linalg.norm(eye_landmarks[2] - eye_landmarks[4])
        # Horizontal distance
        h = np.linalg.norm(eye_landmarks[0] - eye_landmarks[3])
        
        ear = (v1 + v2) / (2.0 * h)
        return ear
    
    def get_head_pose(self, landmarks, img_shape):
        """Estimate head pose angles"""
        h, w = img_shape[:2]
        
        # Key facial landmarks for pose estimation
        nose_tip = landmarks[1]
        chin = landmarks[152]
        left_eye = landmarks[33]
        right_eye = landmarks[263]
        left_mouth = landmarks[61]
        right_mouth = landmarks[291]
        
        # Convert to pixel coordinates
        points_2d = np.array([
            [nose_tip.x * w, nose_tip.y * h],
            [chin.x * w, chin.y * h],
            [left_eye.x * w, left_eye.y * h],
            [right_eye.x * w, right_eye.y * h],
            [left_mouth.x * w, left_mouth.y * h],
            [right_mouth.x * w, right_mouth.y * h]
        ], dtype=np.float64)
        
        # 3D model points
        points_3d = np.array([
            [0.0, 0.0, 0.0],
            [0.0, -330.0, -65.0],
            [-225.0, 170.0, -135.0],
            [225.0, 170.0, -135.0],
            [-150.0, -150.0, -125.0],
            [150.0, -150.0, -125.0]
        ])
        
        # Camera matrix
        focal_length = w
        center = (w / 2, h / 2)
        camera_matrix = np.array([
            [focal_length, 0, center[0]],
            [0, focal_length, center[1]],
            [0, 0, 1]
        ], dtype=np.float64)
        
        dist_coeffs = np.zeros((4, 1))
        
        # Solve PnP
        success, rotation_vec, translation_vec = cv2.solvePnP(
            points_3d, points_2d, camera_matrix, dist_coeffs
        )
        
        # Convert rotation vector to angles
        rotation_mat, _ = cv2.Rodrigues(rotation_vec)
        angles, _, _, _, _, _ = cv2.RQDecomp3x3(rotation_mat)
        
        pitch = angles[0] * 360
        yaw = angles[1] * 360
        roll = angles[2] * 360
        
        return pitch, yaw, roll
    
    def detect_attention_mediapipe(self, frame):
        """Detect attention using MediaPipe"""
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.face_mesh.process(rgb_frame)
        
        attention_status = "No Face Detected"
        attention_level = 0
        pitch, yaw, roll, avg_ear = 0, 0, 0, 0
        
        if results.multi_face_landmarks:
            landmarks = results.multi_face_landmarks[0].landmark
            h, w = frame.shape[:2]
            
            # Get eye landmarks
            left_eye = np.array([[landmarks[i].x * w, landmarks[i].y * h] 
                                for i in self.LEFT_EYE])
            right_eye = np.array([[landmarks[i].x * w, landmarks[i].y * h] 
                                 for i in self.RIGHT_EYE])
            
            # Calculate EAR
            left_ear = self.calculate_ear(left_eye)
            right_ear = self.calculate_ear(right_eye)
            avg_ear = (left_ear + right_ear) / 2.0
            
            # Get head pose
            pitch, yaw, roll = self.get_head_pose(landmarks, frame.shape)
            
            # Determine attention factors
            eyes_open = avg_ear > 0.2
            head_forward = abs(pitch) < 25 and abs(yaw) < 25
            
            # Calculate attention score
            if eyes_open and head_forward:
                attention_level = 100
                attention_status = "Attentive"
            elif eyes_open and not head_forward:
                attention_level = 60
                attention_status = "Distracted (Head Turn)"
            elif not eyes_open:
                attention_level = 20
                attention_status = "Eyes Closed"
            else:
                attention_level = 40
                attention_status = "Low Attention"
        
        return attention_status, attention_level, pitch, yaw, roll, avg_ear
    
    def detect_attention_opencv(self, frame):
        """Detect attention using OpenCV Haar Cascades"""
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = self.face_cascade.detectMultiScale(gray, 1.3, 5)
        
        attention_status = "No Face Detected"
        attention_level = 0
        
        if len(faces) > 0:
            (x, y, w, h) = faces[0]
            cv2.rectangle(frame, (x, y), (x+w, y+h), (255, 0, 0), 2)
            
            roi_gray = gray[y:y+h, x:x+w]
            roi_color = frame[y:y+h, x:x+w]
            
            # Detect eyes
            eyes = self.eye_cascade.detectMultiScale(roi_gray, 1.1, 5, minSize=(20, 20))
            
            # Draw eyes
            for (ex, ey, ew, eh) in eyes:
                cv2.rectangle(roi_color, (ex, ey), (ex+ew, ey+eh), (0, 255, 0), 2)
            
            # Estimate attention based on face and eye detection
            if len(eyes) >= 2:
                # Check if face is centered
                frame_center_x = frame.shape[1] // 2
                face_center_x = x + w // 2
                offset = abs(frame_center_x - face_center_x)
                
                if offset < 100:
                    attention_level = 100
                    attention_status = "Attentive"
                else:
                    attention_level = 60
                    attention_status = "Slightly Off-Center"
            elif len(eyes) == 1:
                attention_level = 50
                attention_status = "Partial Detection"
            else:
                attention_level = 30
                attention_status = "Eyes Not Detected"
        
        return attention_status, attention_level, 0, 0, 0, 0
    
    def detect_attention(self, frame):
        """Main function to detect attention level"""
        if self.use_mediapipe:
            status, level, pitch, yaw, roll, ear = self.detect_attention_mediapipe(frame)
        else:
            status, level, pitch, yaw, roll, ear = self.detect_attention_opencv(frame)
        
        # Update history
        self.attention_history.append(level)
        avg_attention = np.mean(self.attention_history) if self.attention_history else 0
        
        # Draw visualization
        self.draw_attention_ui(frame, status, avg_attention, pitch, yaw, roll, ear)
        
        return frame, avg_attention
    
    def draw_attention_ui(self, frame, status, attention, pitch, yaw, roll, ear):
        """Draw attention metrics on frame"""
        h, w = frame.shape[:2]
        
        # Status box
        color = (0, 255, 0) if attention > 70 else (0, 165, 255) if attention > 40 else (0, 0, 255)
        cv2.rectangle(frame, (10, 10), (400, 150), (0, 0, 0), -1)
        cv2.rectangle(frame, (10, 10), (400, 150), color, 2)
        
        # Text information
        cv2.putText(frame, f"Status: {status}", (20, 40), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        cv2.putText(frame, f"Attention: {int(attention)}%", (20, 70), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        
        if self.use_mediapipe:
            cv2.putText(frame, f"EAR: {ear:.3f}", (20, 100), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
            cv2.putText(frame, f"Pitch: {int(pitch)}° Yaw: {int(yaw)}°", (20, 130), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        else:
            cv2.putText(frame, "Mode: OpenCV Haar Cascades", (20, 100), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        
        # Attention bar
        bar_width = int((w - 40) * (attention / 100))
        cv2.rectangle(frame, (20, h - 40), (w - 20, h - 20), (50, 50, 50), -1)
        cv2.rectangle(frame, (20, h - 40), (20 + bar_width, h - 20), color, -1)
        cv2.putText(frame, "Attention Level", (20, h - 45), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)

def main():
    # Initialize detector
    detector = AttentionDetector()
    
    # Start video capture
    cap = cv2.VideoCapture(0)
    
    if not cap.isOpened():
        print("Error: Could not open camera")
        return
    
    print("Biometric Attention Detection Started")
    print("Press 'q' to quit")
    
    while True:
        ret, frame = cap.read()
        if not ret:
            print("Error: Could not read frame")
            break
        
        # Detect attention
        processed_frame, attention_level = detector.detect_attention(frame)
        
        # Display
        cv2.imshow('Biometric Attention Detection', processed_frame)
        
        # Quit on 'q' press
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    
    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()