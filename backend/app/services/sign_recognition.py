import numpy as np
from typing import List, Dict, Any, Optional
from collections import deque
import joblib
import os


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
        
        smoothed_sign = self._smooth_prediction()
        
        if best_confidence < self.config['static_threshold']:
            return {
                'success': False,
                'sign': None,
                'confidence': best_confidence,
                'message': '置信度低于阈值'
            }
        
        return {
            'success': True,
            'sign': smoothed_sign,
            'confidence': best_confidence,
            'type': 'letter',
            'description': self.sign_database.get(smoothed_sign, {}).get('description', ''),
            'audio_text': smoothed_sign
        }
    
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


class StabilitySession:
    """会话级稳定识别追踪器。

    维护最近若干帧的瞬时识别结果，只有当同一个手势在滑动窗口内
    出现比例达到阈值时才判定为“稳定”。稳定之前的都只是瞬时猜测
    （pending），不应触发 TTS 或写入正式句子。切换手势或开始新
    会话时不会把旧会话的结果带过来。
    """

    def __init__(self, window: int = 10, ratio: float = 0.7):
        self.window = window
        self.ratio = ratio
        self.history = deque(maxlen=window)
        # 已经对外发布过的稳定手势，避免同一次稳定重复触发 TTS
        self.published_value = None

    def reset(self) -> None:
        """开始新会话：清空历史，旧会话的稳定结果不再带过来。"""
        self.history.clear()
        self.published_value = None

    def update(self, value: Optional[str]) -> Dict[str, Any]:
        """吃进一帧的瞬时识别结果，返回当前会话稳定状态。

        返回字段：
          - status: 'pending' 或 'stable'
          - stable_value: 稳定手势（未稳定时为 None）
          - candidate: 窗口内出现最多的手势
          - count / window: 候选帧数 / 窗口容量
          - ratio: 候选占比
          - required_ratio: 判定稳定所需比例
          - just_published: 本帧是否首次达成新的稳定值（用于触发 TTS）
        """
        self.history.append(value)

        from collections import Counter
        counts = Counter(v for v in self.history if v is not None)

        candidate = None
        candidate_count = 0
        if counts:
            candidate, candidate_count = counts.most_common(1)[0]

        # 占比按窗口容量计算：即使窗口还没填满，也要求足够多的一致帧
        occurrence_ratio = candidate_count / self.window if self.window else 0.0
        is_stable = candidate is not None and occurrence_ratio >= self.ratio

        stable_value = candidate if is_stable else None

        # 手势切换后旧的已发布值失效，重新允许新的稳定值发布
        if stable_value != self.published_value:
            self.published_value = None

        just_published = False
        if is_stable and stable_value != self.published_value:
            self.published_value = stable_value
            just_published = True

        return {
            'status': 'stable' if is_stable else 'pending',
            'stable_value': stable_value,
            'candidate': candidate,
            'count': candidate_count,
            'window': self.window,
            'ratio': round(occurrence_ratio, 3),
            'required_ratio': self.ratio,
            'just_published': just_published
        }


class SignRecognitionService:
    def __init__(self, config: Dict = None):
        self.config = config or {}
        
        self.static_recognizer = StaticSignRecognizer(
            self.config.get('static_config', {})
        )
        
        self.dynamic_recognizer = DynamicSignRecognizer(
            self.config.get('dynamic_config', {})
        )
        
        self.mode = 'static'
        self.current_sentence = []
        self.sentence_buffer = []

        # 会话稳定识别状态放在服务层，路由不持有跨请求可变状态
        self.stability = StabilitySession(
            window=self.config.get('stability_window', 10),
            ratio=self.config.get('stability_ratio', 0.7)
        )
    
    def set_mode(self, mode: str) -> None:
        if mode in ['static', 'dynamic']:
            # 只有模式真正切换时才重置会话，否则同一模式的连续帧会被
            # 每帧清空窗口，导致稳定进度永远停在 1/10
            if mode != self.mode:
                self.mode = mode
                self.dynamic_recognizer.reset()
                # 切换模式即开始新会话，旧会话的稳定结果不带过来
                self.stability.reset()

    def start_session(self) -> None:
        """开始新会话：清空稳定性历史，不带入旧会话结果。"""
        self.stability.reset()
    
    def process_frame(
        self, 
        hand_features: np.ndarray, 
        hand_data: Dict
    ) -> Dict[str, Any]:
        result = {
            'mode': self.mode,
            'success': False,
            'result': None,
            'sentence': ''.join(self.current_sentence),
            'stability': None
        }

        recognition = None
        instant_value = None

        if self.mode == 'static':
            recognition = self.static_recognizer.recognize(hand_features, hand_data)
            if recognition['success']:
                instant_value = recognition['sign']
                result['result'] = {
                    'type': 'letter',
                    'value': recognition['sign'],
                    'confidence': recognition['confidence'],
                    'description': recognition['description'],
                    'audio_text': recognition['audio_text']
                }
        else:
            self.dynamic_recognizer.add_frame(hand_data)
            recognition = self.dynamic_recognizer.recognize()
            if recognition['success']:
                instant_value = recognition['word']
                result['result'] = {
                    'type': 'word',
                    'value': recognition['word'],
                    'confidence': recognition['confidence'],
                    'description': recognition['description'],
                    'audio_text': recognition['audio_text']
                }

        # 无论本帧是否有瞬时结果，都要喂给会话追踪器（None 也参与窗口，
        # 这样手势消失/切换时旧结果会自然被挤出，不会跨会话残留）
        stability = self.stability.update(instant_value)
        result['stability'] = stability

        # success 表示“已达到可正式发布的稳定结果”，只有此时才写句子、才允许 TTS
        if stability['status'] == 'stable':
            result['success'] = True
            if stability['just_published']:
                self._update_sentence(stability['stable_value'])
                result['sentence'] = ''.join(self.current_sentence)
                # 动态词汇发布后重置序列缓冲，准备识别下一个词
                if self.mode == 'dynamic':
                    self.dynamic_recognizer.reset()

        return result
    
    def _update_sentence(self, value: str) -> None:
        if not self.current_sentence or self.current_sentence[-1] != value:
            self.current_sentence.append(value)
    
    def clear_sentence(self) -> None:
        self.current_sentence = []
        self.sentence_buffer = []
        # 清空即视为开始新会话
        self.stability.reset()
    
    def get_learning_content(self) -> Dict[str, List]:
        return {
            'letters': self.static_recognizer.get_all_letters(),
            'words': self.dynamic_recognizer.get_all_words()
        }
