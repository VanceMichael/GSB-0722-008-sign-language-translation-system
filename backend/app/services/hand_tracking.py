import cv2
import numpy as np
import mediapipe as mp
from typing import List, Dict, Any, Optional


class HandTrackingService:
    def __init__(self, config: Dict = None):
        self.config = config or {
            'max_num_hands': 2,
            'min_detection_confidence': 0.7,
            'min_tracking_confidence': 0.5
        }
        
        self.mp_hands = mp.solutions.hands
        self.mp_drawing = mp.solutions.drawing_utils
        self.mp_drawing_styles = mp.solutions.drawing_styles
        
        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=self.config['max_num_hands'],
            min_detection_confidence=self.config['min_detection_confidence'],
            min_tracking_confidence=self.config['min_tracking_confidence']
        )
        
        self.hand_connections = [
            (0, 1), (1, 2), (2, 3), (3, 4),
            (0, 5), (5, 6), (6, 7), (7, 8),
            (0, 9), (9, 10), (10, 11), (11, 12),
            (0, 13), (13, 14), (14, 15), (15, 16),
            (0, 17), (17, 18), (18, 19), (19, 20),
            (5, 9), (9, 13), (13, 17)
        ]
    
    def process_frame(self, frame: np.ndarray) -> Dict[str, Any]:
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        results = self.hands.process(rgb_frame)
        
        hands_data = []
        annotated_frame = frame.copy()
        
        if results.multi_hand_landmarks:
            for idx, (hand_landmarks, handedness) in enumerate(
                zip(results.multi_hand_landmarks, results.multi_handedness)
            ):
                hand_info = self._extract_hand_info(
                    hand_landmarks, 
                    handedness, 
                    frame.shape,
                    idx
                )
                hands_data.append(hand_info)
                
                self._draw_landmarks(annotated_frame, hand_landmarks)
        
        return {
            'hands': hands_data,
            'count': len(hands_data),
            'annotated_frame': annotated_frame
        }
    
    def _extract_hand_info(
        self, 
        hand_landmarks, 
        handedness, 
        frame_shape: tuple,
        hand_idx: int
    ) -> Dict[str, Any]:
        h, w, _ = frame_shape
        
        landmarks = []
        for landmark in hand_landmarks.landmark:
            landmarks.append({
                'x': landmark.x,
                'y': landmark.y,
                'z': landmark.z,
                'visibility': landmark.visibility if hasattr(landmark, 'visibility') else 1.0
            })
        
        normalized_landmarks = self._normalize_landmarks(landmarks)
        
        handedness_label = handedness.classification[0].label
        confidence = handedness.classification[0].score
        
        bounding_box = self._calculate_bounding_box(landmarks, w, h)
        
        angles = self._calculate_angles(landmarks)
        
        finger_states = self._detect_finger_states(landmarks)
        
        return {
            'hand_idx': hand_idx,
            'handedness': handedness_label,
            'confidence': confidence,
            'landmarks': landmarks,
            'normalized_landmarks': normalized_landmarks,
            'bounding_box': bounding_box,
            'angles': angles,
            'finger_states': finger_states,
            'center': {
                'x': sum(l['x'] for l in landmarks) / len(landmarks),
                'y': sum(l['y'] for l in landmarks) / len(landmarks)
            }
        }
    
    def _normalize_landmarks(self, landmarks: List[Dict]) -> List[Dict]:
        if not landmarks:
            return landmarks
        
        wrist = landmarks[0]
        base_x, base_y = wrist['x'], wrist['y']
        
        max_dist = 0
        for lm in landmarks:
            dist = np.sqrt((lm['x'] - base_x) ** 2 + (lm['y'] - base_y) ** 2)
            max_dist = max(max_dist, dist)
        
        normalized = []
        for lm in landmarks:
            normalized.append({
                'x': (lm['x'] - base_x) / max_dist if max_dist > 0 else 0,
                'y': (lm['y'] - base_y) / max_dist if max_dist > 0 else 0,
                'z': lm['z']
            })
        
        return normalized
    
    def _calculate_bounding_box(
        self, 
        landmarks: List[Dict], 
        width: int, 
        height: int
    ) -> Dict[str, int]:
        x_coords = [lm['x'] for lm in landmarks]
        y_coords = [lm['y'] for lm in landmarks]
        
        padding = 0.1
        x_min = min(x_coords) - padding
        x_max = max(x_coords) + padding
        y_min = min(y_coords) - padding
        y_max = max(y_coords) + padding
        
        return {
            'x': int(x_min * width),
            'y': int(y_min * height),
            'width': int((x_max - x_min) * width),
            'height': int((y_max - y_min) * height)
        }
    
    def _calculate_angles(self, landmarks: List[Dict]) -> Dict[str, float]:
        angles = {}
        
        angle_definitions = {
            'thumb_angle': [1, 2, 3],
            'index_angle': [5, 6, 7],
            'middle_angle': [9, 10, 11],
            'ring_angle': [13, 14, 15],
            'pinky_angle': [17, 18, 19],
            'wrist_index': [0, 5, 6],
            'wrist_middle': [0, 9, 10]
        }
        
        for name, points in angle_definitions.items():
            angle = self._calculate_angle_between_points(
                landmarks[points[0]],
                landmarks[points[1]],
                landmarks[points[2]]
            )
            angles[name] = angle
        
        return angles
    
    def _calculate_angle_between_points(
        self, 
        p1: Dict, 
        p2: Dict, 
        p3: Dict
    ) -> float:
        v1 = np.array([p1['x'] - p2['x'], p1['y'] - p2['y']])
        v2 = np.array([p3['x'] - p2['x'], p3['y'] - p2['y']])
        
        dot_product = np.dot(v1, v2)
        norm_v1 = np.linalg.norm(v1)
        norm_v2 = np.linalg.norm(v2)
        
        if norm_v1 == 0 or norm_v2 == 0:
            return 0.0
        
        cos_angle = dot_product / (norm_v1 * norm_v2)
        cos_angle = np.clip(cos_angle, -1.0, 1.0)
        
        angle = np.degrees(np.arccos(cos_angle))
        return angle
    
    def _detect_finger_states(self, landmarks: List[Dict]) -> Dict[str, bool]:
        finger_states = {}
        
        finger_tips = [4, 8, 12, 16, 20]
        finger_mcps = [2, 5, 9, 13, 17]
        finger_names = ['thumb', 'index', 'middle', 'ring', 'pinky']
        
        for tip_idx, mcps_idx, finger_name in zip(finger_tips, finger_mcps, finger_names):
            if finger_name == 'thumb':
                is_extended = landmarks[tip_idx]['x'] > landmarks[tip_idx - 1]['x']
            else:
                is_extended = landmarks[tip_idx]['y'] < landmarks[mcps_idx]['y']
            
            finger_states[finger_name] = is_extended
        
        return finger_states
    
    def _draw_landmarks(self, frame: np.ndarray, landmarks) -> None:
        self.mp_drawing.draw_landmarks(
            frame,
            landmarks,
            self.mp_hands.HAND_CONNECTIONS,
            self.mp_drawing_styles.get_default_hand_landmarks_style(),
            self.mp_drawing_styles.get_default_hand_connections_style()
        )
    
    def get_hand_features_vector(self, hand_data: Dict) -> np.ndarray:
        if not hand_data:
            return np.array([])
        
        features = []
        
        for lm in hand_data.get('normalized_landmarks', []):
            features.extend([lm['x'], lm['y'], lm['z']])
        
        angles = hand_data.get('angles', {})
        for angle_key in sorted(angles.keys()):
            features.append(angles[angle_key])
        
        finger_states = hand_data.get('finger_states', {})
        for finger in ['thumb', 'index', 'middle', 'ring', 'pinky']:
            features.append(1.0 if finger_states.get(finger, False) else 0.0)
        
        return np.array(features)
    
    def release(self):
        if self.hands:
            self.hands.close()
