import threading
import numpy as np
from typing import List, Dict, Any, Optional
from collections import deque, Counter
import joblib
import os


class SessionStabilityTracker:
    def __init__(self, window_size: int = 10, threshold: float = 0.7):
        self.window_size = window_size
        self.threshold = threshold
        self.frame_window = deque(maxlen=window_size)
        self.last_stable_value: Optional[str] = None

    def reset(self):
        self.frame_window.clear()
        self.last_stable_value = None

    def add_frame(self, raw_value: Optional[str]) -> Dict[str, Any]:
        self.frame_window.append(raw_value)

        window_len = len(self.frame_window)
        valid_frames = [v for v in self.frame_window if v is not None]

        if window_len < self.window_size:
            pending_dominant = None
            dominant_count = 0
            if valid_frames:
                c = Counter(valid_frames)
                pending_dominant, dominant_count = c.most_common(1)[0]
            return {
                'stability_status': 'pending',
                'pending_value': pending_dominant or raw_value,
                'stable_value': self.last_stable_value,
                'consensus_ratio': round(dominant_count / self.window_size, 3),
                'window_filled': False,
                'is_new_stable': False,
                'should_commit': False,
                'commit_value': None
            }

        counts = Counter(valid_frames)
        dominant_value, dominant_count = counts.most_common(1)[0] if counts else (None, 0)
        consensus_ratio = dominant_count / self.window_size

        is_new_stable = False
        should_commit = False
        commit_value = None

        if consensus_ratio >= self.threshold and dominant_value is not None:
            if dominant_value != self.last_stable_value:
                is_new_stable = True
                should_commit = True
                commit_value = dominant_value
                self.last_stable_value = dominant_value

            return {
                'stability_status': 'stable',
                'pending_value': dominant_value,
                'stable_value': self.last_stable_value,
                'consensus_ratio': round(consensus_ratio, 3),
                'window_filled': True,
                'is_new_stable': is_new_stable,
                'should_commit': should_commit,
                'commit_value': commit_value
            }
        else:
            return {
                'stability_status': 'pending',
                'pending_value': dominant_value if dominant_value is not None else raw_value,
                'stable_value': self.last_stable_value,
                'consensus_ratio': round(consensus_ratio, 3),
                'window_filled': True,
                'is_new_stable': False,
                'should_commit': False,
                'commit_value': None
            }


class StaticSignRecognizer:
    def __init__(self, config: Dict = None):
        self.config = config or {
            'static_threshold': 0.8,
            'smoothing_window': 5
        }
        
        self.sign_database = self._build_sign_database()
        self.prediction_history = deque(maxlen=self.config['smoothing_window'])
    
    def _build_sign_database(self) -> Dict[str, Dict]:
        database = {}
        
        sign_patterns = {
            'A': {
                'finger_states': {'thumb': True, 'index': False, 'middle': False, 'ring': False, 'pinky': False},
                'description': '拇指伸出，其余四指握拳'
            },
            'B': {
                'finger_states': {'thumb': False, 'index': True, 'middle': True, 'ring': True, 'pinky': True},
                'description': '四指伸直并拢，拇指弯曲'
            },
            'C': {
                'finger_states': {'thumb': True, 'index': True, 'middle': True, 'ring': True, 'pinky': True},
                'description': '手掌呈C形弯曲'
            },
            'D': {
                'finger_states': {'thumb': True, 'index': True, 'middle': False, 'ring': False, 'pinky': False},
                'description': '拇指和食指伸直，其余弯曲'
            },
            'E': {
                'finger_states': {'thumb': False, 'index': False, 'middle': False, 'ring': False, 'pinky': False},
                'description': '所有手指弯曲握拳'
            },
            'F': {
                'finger_states': {'thumb': False, 'index': False, 'middle': True, 'ring': True, 'pinky': True},
                'description': '食指和拇指指尖接触，其余伸直'
            },
            'G': {
                'finger_states': {'thumb': True, 'index': True, 'middle': False, 'ring': False, 'pinky': False},
                'description': '拇指和食指伸直形成G形'
            },
            'H': {
                'finger_states': {'thumb': False, 'index': True, 'middle': True, 'ring': False, 'pinky': False},
                'description': '食指和中指伸直并拢'
            },
            'I': {
                'finger_states': {'thumb': False, 'index': False, 'middle': False, 'ring': False, 'pinky': True},
                'description': '只有小指伸直'
            },
            'J': {
                'finger_states': {'thumb': False, 'index': False, 'middle': False, 'ring': False, 'pinky': True},
                'description': '小指画J形'
            },
            'K': {
                'finger_states': {'thumb': True, 'index': True, 'middle': True, 'ring': False, 'pinky': False},
                'description': '食指和中指伸直，拇指在中间'
            },
            'L': {
                'finger_states': {'thumb': True, 'index': True, 'middle': False, 'ring': False, 'pinky': False},
                'description': '拇指和食指形成L形'
            },
            'M': {
                'finger_states': {'thumb': False, 'index': False, 'middle': False, 'ring': False, 'pinky': False},
                'description': '三指覆盖在拇指上'
            },
            'N': {
                'finger_states': {'thumb': False, 'index': False, 'middle': False, 'ring': False, 'pinky': False},
                'description': '食指和中指覆盖在拇指上'
            },
            'O': {
                'finger_states': {'thumb': True, 'index': True, 'middle': True, 'ring': True, 'pinky': True},
                'description': '所有手指形成O形'
            },
            'P': {
                'finger_states': {'thumb': True, 'index': True, 'middle': True, 'ring': False, 'pinky': False},
                'description': '拇指、食指、中指形成P形'
            },
            'Q': {
                'finger_states': {'thumb': True, 'index': True, 'middle': False, 'ring': False, 'pinky': False},
                'description': '拇指和食指形成Q形'
            },
            'R': {
                'finger_states': {'thumb': False, 'index': True, 'middle': True, 'ring': False, 'pinky': False},
                'description': '食指和中指交叉'
            },
            'S': {
                'finger_states': {'thumb': False, 'index': False, 'middle': False, 'ring': False, 'pinky': False},
                'description': '拇指在其余四指前方握拳'
            },
            'T': {
                'finger_states': {'thumb': False, 'index': False, 'middle': False, 'ring': False, 'pinky': False},
                'description': '拇指被食指和中指夹住'
            },
            'U': {
                'finger_states': {'thumb': False, 'index': True, 'middle': True, 'ring': False, 'pinky': False},
                'description': '食指和中指伸直并拢'
            },
            'V': {
                'finger_states': {'thumb': False, 'index': True, 'middle': True, 'ring': False, 'pinky': False},
                'description': '食指和中指伸直分开'
            },
            'W': {
                'finger_states': {'thumb': False, 'index': True, 'middle': True, 'ring': True, 'pinky': False},
                'description': '食指、中指、无名指伸直'
            },
            'X': {
                'finger_states': {'thumb': False, 'index': True, 'middle': False, 'ring': False, 'pinky': False},
                'description': '食指弯曲如钩'
            },
            'Y': {
                'finger_states': {'thumb': True, 'index': False, 'middle': False, 'ring': False, 'pinky': True},
                'description': '拇指和小指伸出'
            },
            'Z': {
                'finger_states': {'thumb': False, 'index': True, 'middle': False, 'ring': False, 'pinky': False},
                'description': '食指画Z形'
            }
        }
        
        for sign_char, pattern in sign_patterns.items():
            database[sign_char] = {
                'type': 'letter',
                'category': 'static',
                'finger_states': pattern['finger_states'],
                'description': pattern['description'],
                'audio_text': sign_char
            }
        
        return database
    
    def recognize(self, hand_features: np.ndarray, hand_data: Dict) -> Dict[str, Any]:
        if hand_features.size == 0 or not hand_data:
            return {
                'success': False,
                'sign': None,
                'raw_sign': None,
                'confidence': 0.0,
                'message': '没有足够的手部数据'
            }
        
        finger_states = hand_data.get('finger_states', {})
        
        best_match = None
        best_confidence = 0.0
        
        for sign_char, sign_info in self.sign_database.items():
            if sign_info['category'] != 'static':
                continue
            
            match_score = self._calculate_finger_match(
                finger_states, 
                sign_info['finger_states']
            )
            
            if match_score > best_confidence:
                best_confidence = match_score
                best_match = sign_char
        
        self.prediction_history.append(best_match)
        
        if best_confidence < self.config['static_threshold']:
            return {
                'success': False,
                'sign': None,
                'raw_sign': None,
                'confidence': best_confidence,
                'message': '置信度低于阈值'
            }

        smoothed_sign = self._smooth_prediction()
        
        return {
            'success': True,
            'sign': smoothed_sign,
            'raw_sign': best_match,
            'confidence': best_confidence,
            'type': 'letter',
            'description': self.sign_database.get(best_match, {}).get('description', ''),
            'audio_text': best_match
        }
    
    def reset(self):
        self.prediction_history.clear()
    
    def _calculate_finger_match(
        self, 
        current_states: Dict[str, bool], 
        target_states: Dict[str, bool]
    ) -> float:
        fingers = ['thumb', 'index', 'middle', 'ring', 'pinky']
        matches = 0
        
        for finger in fingers:
            current = current_states.get(finger, False)
            target = target_states.get(finger, False)
            
            if current == target:
                matches += 1
        
        return matches / len(fingers)
    
    def _smooth_prediction(self) -> Optional[str]:
        if len(self.prediction_history) == 0:
            return None
        
        from collections import Counter
        counts = Counter(self.prediction_history)
        most_common = counts.most_common(1)
        
        if most_common:
            sign, count = most_common[0]
            if count >= len(self.prediction_history) * 0.6:
                return sign
        
        return None
    
    def get_all_letters(self) -> List[Dict]:
        letters = []
        for char, info in self.sign_database.items():
            if info['type'] == 'letter':
                letters.append({
                    'char': char,
                    'description': info['description'],
                    'finger_states': info['finger_states']
                })
        return letters


class DynamicSignRecognizer:
    def __init__(self, config: Dict = None):
        self.config = config or {
            'dynamic_threshold': 0.7,
            'sequence_length': 30
        }
        
        self.sequence_buffer = deque(maxlen=self.config['sequence_length'])
        self.vocabulary = self._build_vocabulary()
    
    def _build_vocabulary(self) -> Dict[str, Dict]:
        vocabulary = {
            '你好': {
                'type': 'greeting',
                'description': '右手握拳，拇指伸出，从太阳穴处向外挥动',
                'motion_pattern': 'thumb_wave',
                'audio_text': '你好'
            },
            '谢谢': {
                'type': 'expression',
                'description': '右手握拳，拇指伸出，从下巴处向外点动两下',
                'motion_pattern': 'thumb_tap',
                'audio_text': '谢谢'
            },
            '再见': {
                'type': 'greeting',
                'description': '手掌张开，前后挥动',
                'motion_pattern': 'wave_bye',
                'audio_text': '再见'
            },
            '请': {
                'type': 'expression',
                'description': '手掌向上，从身体一侧向另一侧移动',
                'motion_pattern': 'palm_up_move',
                'audio_text': '请'
            },
            '对不起': {
                'type': 'expression',
                'description': '右手握拳，在胸前画圈',
                'motion_pattern': 'fist_circle',
                'audio_text': '对不起'
            },
            '没关系': {
                'type': 'expression',
                'description': '双手张开，在胸前交叉然后分开',
                'motion_pattern': 'cross_open',
                'audio_text': '没关系'
            },
            '我': {
                'type': 'pronoun',
                'description': '用食指指向自己的胸口',
                'motion_pattern': 'point_chest',
                'audio_text': '我'
            },
            '你': {
                'type': 'pronoun',
                'description': '用食指指向对方',
                'motion_pattern': 'point_forward',
                'audio_text': '你'
            },
            '他/她': {
                'type': 'pronoun',
                'description': '用食指指向侧方',
                'motion_pattern': 'point_side',
                'audio_text': '他'
            },
            '爱': {
                'type': 'emotion',
                'description': '双手在胸前比心',
                'motion_pattern': 'heart_shape',
                'audio_text': '爱'
            },
            '喜欢': {
                'type': 'emotion',
                'description': '双手竖起拇指',
                'motion_pattern': 'thumbs_up',
                'audio_text': '喜欢'
            },
            '家': {
                'type': 'noun',
                'description': '双手在胸前形成屋顶形状',
                'motion_pattern': 'roof_shape',
                'audio_text': '家'
            },
            '吃': {
                'type': 'verb',
                'description': '手靠近嘴部做出吃饭动作',
                'motion_pattern': 'eat_motion',
                'audio_text': '吃'
            },
            '喝': {
                'type': 'verb',
                'description': '手做出喝水的动作',
                'motion_pattern': 'drink_motion',
                'audio_text': '喝'
            },
            '睡': {
                'type': 'verb',
                'description': '双手放在脸侧做出睡觉的样子',
                'motion_pattern': 'sleep_motion',
                'audio_text': '睡'
            }
        }
        
        return vocabulary
    
    def add_frame(self, hand_data: Dict) -> None:
        if hand_data:
            self.sequence_buffer.append(hand_data)
    
    def recognize(self) -> Dict[str, Any]:
        if len(self.sequence_buffer) < self.config['sequence_length'] // 2:
            return {
                'success': False,
                'word': None,
                'confidence': 0.0,
                'message': '序列长度不足'
            }
        
        motion_features = self._extract_motion_features()
        
        best_match = None
        best_confidence = 0.0
        
        for word, word_info in self.vocabulary.items():
            similarity = self._calculate_motion_similarity(
                motion_features, 
                word_info['motion_pattern']
            )
            
            if similarity > best_confidence:
                best_confidence = similarity
                best_match = word
        
        if best_confidence < self.config['dynamic_threshold']:
            return {
                'success': False,
                'word': None,
                'confidence': best_confidence,
                'message': '置信度低于阈值'
            }
        
        return {
            'success': True,
            'word': best_match,
            'confidence': best_confidence,
            'type': self.vocabulary[best_match]['type'],
            'description': self.vocabulary[best_match]['description'],
            'audio_text': self.vocabulary[best_match]['audio_text']
        }
    
    def _extract_motion_features(self) -> Dict[str, Any]:
        if len(self.sequence_buffer) == 0:
            return {}
        
        centers = []
        for frame in self.sequence_buffer:
            if frame and 'center' in frame:
                centers.append(frame['center'])
        
        if not centers:
            return {}
        
        x_coords = [c['x'] for c in centers]
        y_coords = [c['y'] for c in centers]
        
        dx = np.diff(x_coords)
        dy = np.diff(y_coords)
        
        direction_changes = self._detect_direction_changes(dx, dy)
        
        return {
            'x_range': max(x_coords) - min(x_coords),
            'y_range': max(y_coords) - min(y_coords),
            'avg_speed': np.mean(np.sqrt(dx ** 2 + dy ** 2)),
            'direction_changes': direction_changes,
            'x_dominant': np.mean(np.abs(dx)) > np.mean(np.abs(dy)) if len(dx) > 0 else False,
            'motion_pattern': self._infer_motion_pattern(dx, dy)
        }
    
    def _detect_direction_changes(self, dx: np.ndarray, dy: np.ndarray) -> int:
        if len(dx) == 0:
            return 0
        
        directions = []
        for dxi, dyi in zip(dx, dy):
            if abs(dxi) > abs(dyi):
                directions.append('left' if dxi < 0 else 'right')
            else:
                directions.append('up' if dyi < 0 else 'down')
        
        changes = 0
        for i in range(1, len(directions)):
            if directions[i] != directions[i - 1]:
                changes += 1
        
        return changes
    
    def _infer_motion_pattern(self, dx: np.ndarray, dy: np.ndarray) -> str:
        if len(dx) == 0:
            return 'unknown'
        
        x_range = np.max(dx) - np.min(dx) if len(dx) > 0 else 0
        y_range = np.max(dy) - np.min(dy) if len(dy) > 0 else 0
        
        if x_range > 0.2 and y_range < 0.1:
            return 'horizontal_swipe'
        elif y_range > 0.2 and x_range < 0.1:
            return 'vertical_swipe'
        elif x_range > 0.1 and y_range > 0.1:
            return 'circular'
        else:
            return 'small_motion'
    
    def _calculate_motion_similarity(
        self, 
        motion_features: Dict, 
        target_pattern: str
    ) -> float:
        if not motion_features:
            return 0.0
        
        pattern_scores = {
            'thumb_wave': 0.8 if motion_features.get('x_range', 0) > 0.15 else 0.3,
            'wave_bye': 0.85 if motion_features.get('direction_changes', 0) >= 2 else 0.25,
            'thumb_tap': 0.7 if motion_features.get('y_range', 0) < 0.1 else 0.3,
            'fist_circle': 0.9 if motion_features.get('motion_pattern') == 'circular' else 0.2,
            'default': 0.5
        }
        
        return pattern_scores.get(target_pattern, pattern_scores['default'])
    
    def get_all_words(self) -> List[Dict]:
        words = []
        for word, info in self.vocabulary.items():
            words.append({
                'word': word,
                'type': info['type'],
                'description': info['description'],
                'motion_pattern': info['motion_pattern']
            })
        return words
    
    def reset(self) -> None:
        self.sequence_buffer.clear()


class SignRecognitionService:
    def __init__(self, config: Dict = None):
        self.config = config or {}
        
        self.static_recognizer = StaticSignRecognizer(
            self.config.get('static_config', {})
        )
        
        self.dynamic_recognizer = DynamicSignRecognizer(
            self.config.get('dynamic_config', {})
        )
        
        stability_config = self.config.get('stability_config', {})
        self.static_stability = SessionStabilityTracker(
            window_size=stability_config.get('static_window_size', 10),
            threshold=stability_config.get('static_threshold', 0.7)
        )
        self.dynamic_stability = SessionStabilityTracker(
            window_size=stability_config.get('dynamic_window_size', 1),
            threshold=stability_config.get('dynamic_threshold', 1.0)
        )
        
        self.mode = 'static'
        self.current_sentence: List[str] = []
    
    def set_mode(self, mode: str) -> None:
        if mode in ['static', 'dynamic'] and mode != self.mode:
            self.mode = mode
            self.dynamic_recognizer.reset()
            self.static_recognizer.reset()
            self.static_stability.reset()
            self.dynamic_stability.reset()
    
    def process_frame(
        self, 
        hand_features: np.ndarray, 
        hand_data: Dict
    ) -> Dict[str, Any]:
        raw_value = None
        result_obj = None
        recog_success = False

        if self.mode == 'static':
            recognition = self.static_recognizer.recognize(hand_features, hand_data)
            if recognition['success'] and recognition.get('raw_sign') is not None:
                recog_success = True
                raw_value = recognition['raw_sign']
                result_obj = {
                    'type': 'letter',
                    'value': recognition['raw_sign'],
                    'confidence': recognition['confidence'],
                    'description': recognition['description'],
                    'audio_text': recognition['audio_text']
                }
            stability = self.static_stability.add_frame(raw_value if recog_success else None)
        else:
            self.dynamic_recognizer.add_frame(hand_data)
            recognition = self.dynamic_recognizer.recognize()
            if recognition['success'] and recognition.get('word') is not None:
                recog_success = True
                raw_value = recognition['word']
                result_obj = {
                    'type': 'word',
                    'value': recognition['word'],
                    'confidence': recognition['confidence'],
                    'description': recognition['description'],
                    'audio_text': recognition['audio_text']
                }
                self.dynamic_recognizer.reset()
            stability = self.dynamic_stability.add_frame(raw_value if recog_success else None)

        if stability['should_commit'] and stability['commit_value']:
            last = self.current_sentence[-1] if self.current_sentence else None
            if stability['commit_value'] != last:
                self.current_sentence.append(stability['commit_value'])

        result = {
            'mode': self.mode,
            'success': recog_success,
            'result': result_obj,
            'stability_status': stability['stability_status'],
            'pending_value': stability['pending_value'],
            'stable_value': stability['stable_value'],
            'consensus_ratio': stability['consensus_ratio'],
            'window_filled': stability['window_filled'],
            'is_new_stable': stability['is_new_stable'],
            'sentence': ''.join(self.current_sentence)
        }

        return result
    
    def clear_sentence(self) -> None:
        self.current_sentence = []
        self.static_stability.reset()
        self.dynamic_stability.reset()
        self.static_recognizer.reset()
        self.dynamic_recognizer.reset()
    
    def get_learning_content(self) -> Dict[str, List]:
        return {
            'letters': self.static_recognizer.get_all_letters(),
            'words': self.dynamic_recognizer.get_all_words()
        }


class RecognitionSession:
    def __init__(self, config: Dict = None):
        from app.services.hand_tracking import HandTrackingService
        self.config = config or {}
        self.hand_tracking = HandTrackingService(
            self.config.get('hand_tracking_config')
        )
        self.sign_recognition = SignRecognitionService(self.config)
        self.created_at = __import__('time').time()

    def process_frame(self, frame: np.ndarray) -> Dict[str, Any]:
        tracking_result = self.hand_tracking.process_frame(frame)
        hands_data = tracking_result['hands']
        primary_hand = hands_data[0] if hands_data else None

        hand_features = np.array([])
        if primary_hand:
            hand_features = self.hand_tracking.get_hand_features_vector(primary_hand)

        recognition_result = self.sign_recognition.process_frame(
            hand_features,
            primary_hand
        )

        return {
            'tracking': tracking_result,
            'recognition': recognition_result,
            'hands_data': hands_data,
            'annotated_frame': tracking_result['annotated_frame']
        }

    def clear_sentence(self):
        self.sign_recognition.clear_sentence()

    def set_mode(self, mode: str):
        self.sign_recognition.set_mode(mode)

    def get_status(self) -> Dict[str, Any]:
        return {
            'hand_tracking_service': 'available',
            'sign_recognition_service': 'available',
            'current_mode': self.sign_recognition.mode,
            'current_sentence': ''.join(self.sign_recognition.current_sentence),
            'last_stable_value': self.sign_recognition.static_stability.last_stable_value
                if self.sign_recognition.mode == 'static'
                else self.sign_recognition.dynamic_stability.last_stable_value
        }

    def release(self):
        self.hand_tracking.release()


class SessionManager:
    def __init__(self, config: Dict = None):
        self.config = config or {}
        self._sessions: Dict[str, RecognitionSession] = {}
        self._lock = threading.Lock()

    def get_session(self, session_id: str) -> RecognitionSession:
        with self._lock:
            if session_id not in self._sessions:
                self._sessions[session_id] = RecognitionSession(self.config)
            return self._sessions[session_id]

    def end_session(self, session_id: str) -> bool:
        with self._lock:
            if session_id in self._sessions:
                self._sessions[session_id].release()
                del self._sessions[session_id]
                return True
            return False

    def has_session(self, session_id: str) -> bool:
        with self._lock:
            return session_id in self._sessions

    def cleanup_old_sessions(self, max_age_seconds: int = 3600) -> int:
        import time
        now = time.time()
        removed = 0
        with self._lock:
            expired = [
                sid for sid, sess in self._sessions.items()
                if now - sess.created_at > max_age_seconds
            ]
            for sid in expired:
                self._sessions[sid].release()
                del self._sessions[sid]
                removed += 1
        return removed
