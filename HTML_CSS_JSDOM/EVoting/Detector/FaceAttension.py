import cv2
import numpy as np
import os
import pickle
from datetime import datetime
import csv

class SimpleFaceAttendanceSystem:
    def __init__(self):
        # Initialize face recognizer
        self.recognizer = cv2.face.LBPHFaceRecognizer_create()
        self.face_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        )
        
        self.known_face_ids = []
        self.known_face_names = []
        self.attendance_file = "attendance.csv"
        self.model_file = "face_model.yml"
        self.names_file = "face_names.pkl"
        self.attendance_records = {}
        self.faces_dir = "registered_faces"
        
        # Create directories
        if not os.path.exists(self.faces_dir):
            os.makedirs(self.faces_dir)
        
        # Load existing model
        self.load_model()
        
        # Initialize attendance file
        self.init_attendance_file()
    
    def init_attendance_file(self):
        """Initialize CSV file for attendance"""
        if not os.path.exists(self.attendance_file):
            with open(self.attendance_file, 'w', newline='') as f:
                writer = csv.writer(f)
                writer.writerow(['Name', 'Date', 'Time', 'Status'])
    
    def load_model(self):
        """Load saved face recognition model"""
        if os.path.exists(self.model_file) and os.path.exists(self.names_file):
            self.recognizer.read(self.model_file)
            with open(self.names_file, 'rb') as f:
                data = pickle.load(f)
                self.known_face_names = data['names']
                self.known_face_ids = data['ids']
            print(f"Loaded model with {len(self.known_face_names)} registered faces")
        else:
            print("No existing model found. Please register faces first.")
    
    def save_model(self):
        """Save face recognition model"""
        if len(self.known_face_ids) > 0:
            self.recognizer.write(self.model_file)
            data = {
                'names': self.known_face_names,
                'ids': self.known_face_ids
            }
            with open(self.names_file, 'wb') as f:
                pickle.dump(data, f)
            print(f"Model saved with {len(self.known_face_names)} faces")
    
    def collect_face_samples(self, name, num_samples=100):
        """Collect multiple face samples for training"""
        print(f"\nCollecting face samples for {name}")
        print("Please look at the camera and move your head slightly")
        print("Press 'q' to cancel")
        
        # Create person directory
        person_id = len(self.known_face_names) + 1
        person_dir = os.path.join(self.faces_dir, f"{person_id}_{name}")
        
        if not os.path.exists(person_dir):
            os.makedirs(person_dir)
        
        cap = cv2.VideoCapture(0)
        sample_count = 0
        
        while sample_count < num_samples:
            ret, frame = cap.read()
            if not ret:
                break
            
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = self.face_cascade.detectMultiScale(gray, 1.3, 5, minSize=(100, 100))
            
            for (x, y, w, h) in faces:
                sample_count += 1
                
                # Save face image
                face_roi = gray[y:y+h, x:x+w]
                face_roi = cv2.resize(face_roi, (200, 200))
                cv2.imwrite(f"{person_dir}/sample_{sample_count}.jpg", face_roi)
                
                # Draw rectangle
                cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
                cv2.putText(frame, f"Sample: {sample_count}/{num_samples}", 
                           (x, y-10), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            
            # Display info
            cv2.putText(frame, f"Registering: {name}", (10, 30),
                       cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
            cv2.putText(frame, f"Samples: {sample_count}/{num_samples}", (10, 70),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
            
            cv2.imshow('Register Face - Press q to cancel', frame)
            
            if cv2.waitKey(1) & 0xFF == ord('q'):
                cap.release()
                cv2.destroyAllWindows()
                return False
            
            if sample_count >= num_samples:
                break
        
        cap.release()
        cv2.destroyAllWindows()
        
        if sample_count >= num_samples:
            print(f"✓ Successfully collected {sample_count} samples for {name}")
            return True
        else:
            print(f"✗ Failed to collect enough samples")
            return False
    
    def train_model(self):
        """Train the face recognition model"""
        print("\nTraining model...")
        
        faces = []
        ids = []
        
        # Load all face samples
        for person_folder in os.listdir(self.faces_dir):
            person_path = os.path.join(self.faces_dir, person_folder)
            
            if os.path.isdir(person_path):
                # Extract ID and name from folder name
                parts = person_folder.split('_', 1)
                if len(parts) == 2:
                    person_id = int(parts[0])
                    person_name = parts[1]
                    
                    # Load all face images
                    for image_name in os.listdir(person_path):
                        image_path = os.path.join(person_path, image_name)
                        face_img = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
                        
                        if face_img is not None:
                            faces.append(face_img)
                            ids.append(person_id)
                    
                    # Add to known names
                    if person_name not in self.known_face_names:
                        self.known_face_names.append(person_name)
                        self.known_face_ids.append(person_id)
        
        if len(faces) > 0:
            # Train recognizer
            self.recognizer.train(faces, np.array(ids))
            self.save_model()
            print(f"✓ Model trained successfully with {len(faces)} samples")
            return True
        else:
            print("✗ No face samples found for training")
            return False
    
    def register_face(self, name):
        """Register a new face"""
        if name in self.known_face_names:
            print(f"{name} is already registered!")
            return False
        
        # Collect samples
        if self.collect_face_samples(name):
            # Train model
            return self.train_model()
        
        return False
    
    def mark_attendance(self, name):
        """Mark attendance for a person"""
        now = datetime.now()
        date_string = now.strftime("%Y-%m-%d")
        time_string = now.strftime("%H:%M:%S")
        
        # Check if already marked today
        today_key = f"{name}_{date_string}"
        
        if today_key not in self.attendance_records:
            self.attendance_records[today_key] = True
            
            # Write to CSV
            with open(self.attendance_file, 'a', newline='') as f:
                writer = csv.writer(f)
                writer.writerow([name, date_string, time_string, 'Present'])
            
            print(f"✓ Attendance marked for {name} at {time_string}")
            return True
        
        return False
    
    def recognize_faces(self, frame):
        """Recognize faces in frame"""
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = self.face_cascade.detectMultiScale(
            gray, scaleFactor=1.3, minNeighbors=5, minSize=(100, 100)
        )
        
        recognized_names = []
        
        for (x, y, w, h) in faces:
            # Extract and resize face
            face_roi = gray[y:y+h, x:x+w]
            face_roi = cv2.resize(face_roi, (200, 200))
            
            # Predict
            if len(self.known_face_ids) > 0:
                label, confidence = self.recognizer.predict(face_roi)
                
                # Lower confidence value means better match (0 is perfect match)
                if confidence < 70:  # Threshold for recognition
                    # Find name by ID
                    if label in self.known_face_ids:
                        idx = self.known_face_ids.index(label)
                        name = self.known_face_names[idx]
                        confidence_percent = int(100 - confidence)
                    else:
                        name = "Unknown"
                        confidence_percent = 0
                else:
                    name = "Unknown"
                    confidence_percent = 0
                
                recognized_names.append((name, confidence_percent, (x, y, w, h)))
        
        return recognized_names
    
    def draw_results(self, frame, recognized_faces):
        """Draw boxes and names on frame"""
        for name, confidence, (x, y, w, h) in recognized_faces:
            # Draw box
            color = (0, 255, 0) if name != "Unknown" else (0, 0, 255)
            cv2.rectangle(frame, (x, y), (x+w, y+h), color, 2)
            
            # Draw label with confidence
            label = f"{name} ({confidence}%)" if name != "Unknown" else "Unknown"
            cv2.rectangle(frame, (x, y-40), (x+w, y), color, cv2.FILLED)
            cv2.putText(frame, label, (x+5, y-10),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            
            # Auto mark attendance
            if name != "Unknown" and confidence > 60:
                self.mark_attendance(name)
        
        return frame
    
    def run_attendance(self):
        """Run the attendance system"""
        if len(self.known_face_names) == 0:
            print("No faces registered! Please register faces first.")
            return
        
        print("\nStarting Face Attendance System...")
        print("Press 'q' to quit")
        
        cap = cv2.VideoCapture(0)
        
        if not cap.isOpened():
            print("Error: Could not open camera")
            return
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            # Recognize faces
            recognized_faces = self.recognize_faces(frame)
            
            # Draw results
            frame = self.draw_results(frame, recognized_faces)
            
            # Show info
            cv2.putText(frame, f"Registered: {len(self.known_face_names)} people", 
                       (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            cv2.putText(frame, "Press 'q' to quit", 
                       (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            
            cv2.imshow('Face Attendance System', frame)
            
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
        
        cap.release()
        cv2.destroyAllWindows()
    
    def view_attendance(self, date=None):
        """View attendance records"""
        if not os.path.exists(self.attendance_file):
            print("No attendance records found")
            return
        
        with open(self.attendance_file, 'r') as f:
            reader = csv.DictReader(f)
            records = list(reader)
        
        if date:
            records = [r for r in records if r['Date'] == date]
        
        if len(records) == 0:
            print("No attendance records found")
            return
        
        print("\n" + "="*60)
        print(f"{'Name':<20} {'Date':<15} {'Time':<12} {'Status':<10}")
        print("="*60)
        
        for record in records:
            print(f"{record['Name']:<20} {record['Date']:<15} {record['Time']:<12} {record['Status']:<10}")
        
        print("="*60)
        print(f"Total: {len(records)} records\n")
    
    def delete_person(self, name):
        """Delete a registered person"""
        if name in self.known_face_names:
            idx = self.known_face_names.index(name)
            person_id = self.known_face_ids[idx]
            
            # Remove from lists
            self.known_face_names.pop(idx)
            self.known_face_ids.pop(idx)
            
            # Delete folder
            person_folder = f"{person_id}_{name}"
            person_path = os.path.join(self.faces_dir, person_folder)
            
            if os.path.exists(person_path):
                import shutil
                shutil.rmtree(person_path)
            
            # Retrain model
            if len(self.known_face_names) > 0:
                self.train_model()
            else:
                # Remove model files if no faces left
                if os.path.exists(self.model_file):
                    os.remove(self.model_file)
                if os.path.exists(self.names_file):
                    os.remove(self.names_file)
            
            print(f"✓ Deleted {name} from system")
            return True
        else:
            print(f"✗ {name} not found in system")
            return False
    
    def list_registered_people(self):
        """List all registered people"""
        if len(self.known_face_names) == 0:
            print("\nNo people registered")
        else:
            print("\n" + "="*30)
            print("Registered People:")
            print("="*30)
            for i, name in enumerate(self.known_face_names, 1):
                print(f"{i}. {name}")
            print("="*30)

def main():
    # Check if cv2.face is available
    try:
        cv2.face.LBPHFaceRecognizer_create()
    except AttributeError:
        print("\n" + "="*60)
        print("ERROR: opencv-contrib-python is required!")
        print("="*60)
        print("\nPlease install it using:")
        print("  pip uninstall opencv-python")
        print("  pip install opencv-contrib-python")
        print("\nNote: You need opencv-contrib-python, not opencv-python")
        print("="*60)
        return
    
    system = SimpleFaceAttendanceSystem()
    
    while True:
        print("\n" + "="*50)
        print("Face Attendance System - Main Menu")
        print("="*50)
        print("1. Register New Person")
        print("2. Run Attendance System")
        print("3. View Today's Attendance")
        print("4. View Attendance by Date")
        print("5. List Registered People")
        print("6. Delete Person")
        print("7. Exit")
        print("="*50)
        
        choice = input("Enter your choice (1-7): ").strip()
        
        if choice == '1':
            name = input("Enter person's name: ").strip()
            if name:
                system.register_face(name)
            else:
                print("Name cannot be empty!")
        
        elif choice == '2':
            system.run_attendance()
        
        elif choice == '3':
            today = datetime.now().strftime("%Y-%m-%d")
            system.view_attendance(date=today)
        
        elif choice == '4':
            date = input("Enter date (YYYY-MM-DD): ").strip()
            system.view_attendance(date=date)
        
        elif choice == '5':
            system.list_registered_people()
        
        elif choice == '6':
            name = input("Enter name to delete: ").strip()
            if name:
                confirm = input(f"Delete {name}? (yes/no): ").lower()
                if confirm == 'yes':
                    system.delete_person(name)
        
        elif choice == '7':
            print("\nExiting... Goodbye!")
            break
        
        else:
            print("Invalid choice! Please try again.")

if __name__ == "__main__":
    main()