import os


class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'sign-language-secret-key-2024')
    
    DEBUG = os.environ.get('FLASK_DEBUG', 'False').lower() == 'true'
    
    MAX_CONTENT_LENGTH = 50 * 1024 * 1024
    
    MEDIA_PIPE_CONFIG = {
        'max_num_hands': 2,
        'min_detection_confidence': 0.7,
        'min_tracking_confidence': 0.5
    }
    
    SIGN_RECOGNITION_CONFIG = {
        'static_threshold': 0.8,
        'dynamic_threshold': 0.7,
        'sequence_length': 30,
        'smoothing_window': 5,
        # 会话稳定识别：最近 stability_window 帧里同一手势占比达到
        # stability_ratio 才算“稳定”（可正式发布 / 触发 TTS）
        'stability_window': 10,
        'stability_ratio': 0.7
    }
    
    TTS_CONFIG = {
        'language': 'zh-CN',
        'slow': False
    }
