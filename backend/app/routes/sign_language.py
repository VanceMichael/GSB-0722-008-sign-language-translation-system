import base64
import numpy as np
import cv2
from flask import Blueprint, request, jsonify
from app.services.session_manager import session_manager


sign_language_bp = Blueprint('sign_language', __name__)


def _get_session_id(data=None):
    """从请求中解析当前用户的 session_id：优先 body，其次 header/query。

    每个用户在前端生成一个唯一 session_id 并在所有请求中携带，
    以此隔离各自的识别过程。缺省回退到 'default'（单用户场景）。
    """
    if data and isinstance(data, dict) and data.get('session_id'):
        return data['session_id']
    return (
        request.headers.get('X-Session-Id')
        or request.args.get('session_id')
        or 'default'
    )


@sign_language_bp.route('/process-frame', methods=['POST'])
def process_frame():
    try:
        data = request.get_json()
        
        if not data or 'frame' not in data:
            return jsonify({
                'success': False,
                'message': '缺少帧数据'
            }), 400
        
        frame_data = data['frame']
        mode = data.get('mode', 'static')

        # 取当前用户自己的会话，帧只在该会话内处理，互不干扰
        session = session_manager.get_session(_get_session_id(data))
        hand_tracking_service = session.hand_tracking
        sign_recognition_service = session.sign_recognition

        if mode in ['static', 'dynamic']:
            sign_recognition_service.set_mode(mode)
        
        try:
            frame_bytes = base64.b64decode(frame_data.split(',')[1] if ',' in frame_data else frame_data)
            nparr = np.frombuffer(frame_bytes, np.uint8)
            frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        except Exception as e:
            return jsonify({
                'success': False,
                'message': f'帧数据解析失败: {str(e)}'
            }), 400
        
        tracking_result = hand_tracking_service.process_frame(frame)
        
        hands_data = tracking_result['hands']
        primary_hand = hands_data[0] if hands_data else None
        
        hand_features = np.array([])
        if primary_hand:
            hand_features = hand_tracking_service.get_hand_features_vector(primary_hand)
        
        recognition_result = sign_recognition_service.process_frame(
            hand_features, 
            primary_hand
        )
        
        _, buffer = cv2.imencode('.jpg', tracking_result['annotated_frame'])
        annotated_frame_base64 = base64.b64encode(buffer).decode('utf-8')
        
        response = {
            'success': True,
            'tracking': {
                'hands_count': tracking_result['count'],
                'hands': [
                    {
                        'handedness': hand['handedness'],
                        'confidence': hand['confidence'],
                        'landmarks': hand['landmarks'],
                        'bounding_box': hand['bounding_box'],
                        'finger_states': hand['finger_states']
                    }
                    for hand in hands_data
                ]
            },
            'recognition': {
                'mode': recognition_result['mode'],
                'success': recognition_result['success'],
                'result': recognition_result['result'],
                'sentence': recognition_result['sentence'],
                'stability': recognition_result['stability']
            },
            'annotated_frame': f'data:image/jpeg;base64,{annotated_frame_base64}'
        }
        
        return jsonify(response)
    
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'处理帧时发生错误: {str(e)}'
        }), 500


@sign_language_bp.route('/set-mode', methods=['POST'])
def set_mode():
    try:
        data = request.get_json()
        mode = data.get('mode', 'static')
        
        if mode not in ['static', 'dynamic']:
            return jsonify({
                'success': False,
                'message': '无效的模式，必须是 static 或 dynamic'
            }), 400

        # 只切换当前用户会话的模式
        session = session_manager.get_session(_get_session_id(data))
        session.sign_recognition.set_mode(mode)
        
        return jsonify({
            'success': True,
            'message': f'模式已切换为: {mode}'
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'设置模式时发生错误: {str(e)}'
        }), 500


@sign_language_bp.route('/clear-sentence', methods=['POST'])
def clear_sentence():
    try:
        # 只清空当前用户会话的结果
        session = session_manager.get_session(_get_session_id(request.get_json(silent=True)))
        session.sign_recognition.clear_sentence()
        
        return jsonify({
            'success': True,
            'message': '句子已清空'
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'清空句子时发生错误: {str(e)}'
        }), 500


@sign_language_bp.route('/start-session', methods=['POST'])
def start_session():
    try:
        # 开始新会话：只重建当前用户的会话，旧结果不带过来，也不影响其他用户
        session_manager.start_session(_get_session_id(request.get_json(silent=True)))

        return jsonify({
            'success': True,
            'message': '已开始新的识别会话'
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'开始会话时发生错误: {str(e)}'
        }), 500


@sign_language_bp.route('/end-session', methods=['POST'])
def end_session():
    try:
        # 结束并回收当前用户会话（如停止识别时调用），释放追踪资源
        session_manager.end_session(_get_session_id(request.get_json(silent=True)))

        return jsonify({
            'success': True,
            'message': '会话已结束'
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'结束会话时发生错误: {str(e)}'
        }), 500


@sign_language_bp.route('/status', methods=['GET'])
def get_status():
    try:
        session = session_manager.get_session(_get_session_id())
        sign_recognition_service = session.sign_recognition
        return jsonify({
            'success': True,
            'status': {
                'hand_tracking_service': 'available',
                'sign_recognition_service': 'available',
                'current_mode': sign_recognition_service.mode,
                'current_sentence': ''.join(sign_recognition_service.current_sentence)
            }
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'获取状态时发生错误: {str(e)}'
        }), 500
