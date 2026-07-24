import base64
import numpy as np
import cv2
from flask import Blueprint, request, jsonify
from app.services.sign_recognition import SessionManager


sign_language_bp = Blueprint('sign_language', __name__)

session_manager = SessionManager()


def _get_session_id(data):
    session_id = data.get('session_id') if data else None
    if not session_id:
        return None, jsonify({
            'success': False,
            'message': '缺少 session_id，请在开始识别时生成会话标识'
        }), 400
    return session_id, None, None


@sign_language_bp.route('/process-frame', methods=['POST'])
def process_frame():
    try:
        data = request.get_json()
        
        if not data or 'frame' not in data:
            return jsonify({
                'success': False,
                'message': '缺少帧数据'
            }), 400
        
        session_id, err, code = _get_session_id(data)
        if err:
            return err, code
        
        frame_data = data['frame']
        mode = data.get('mode', 'static')
        
        try:
            frame_bytes = base64.b64decode(frame_data.split(',')[1] if ',' in frame_data else frame_data)
            nparr = np.frombuffer(frame_bytes, np.uint8)
            frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        except Exception as e:
            return jsonify({
                'success': False,
                'message': f'帧数据解析失败: {str(e)}'
            }), 400
        
        session = session_manager.get_session(session_id)
        if mode in ['static', 'dynamic']:
            session.set_mode(mode)
        session_result = session.process_frame(frame)
        
        recognition_result = session_result['recognition']
        hands_data = session_result['hands_data']
        
        _, buffer = cv2.imencode('.jpg', session_result['annotated_frame'])
        annotated_frame_base64 = base64.b64encode(buffer).decode('utf-8')
        
        response = {
            'success': True,
            'session_id': session_id,
            'tracking': {
                'hands_count': session_result['tracking']['count'],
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
                'stability_status': recognition_result['stability_status'],
                'pending_value': recognition_result['pending_value'],
                'stable_value': recognition_result['stable_value'],
                'consensus_ratio': recognition_result['consensus_ratio'],
                'window_filled': recognition_result['window_filled'],
                'is_new_stable': recognition_result['is_new_stable'],
                'sentence': recognition_result['sentence']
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
        
        session_id, err, code = _get_session_id(data)
        if err:
            return err, code
        
        session = session_manager.get_session(session_id)
        session.set_mode(mode)
        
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
        data = request.get_json()
        session_id, err, code = _get_session_id(data)
        if err:
            return err, code
        
        session = session_manager.get_session(session_id)
        session.clear_sentence()
        
        return jsonify({
            'success': True,
            'message': '句子已清空'
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'清空句子时发生错误: {str(e)}'
        }), 500


@sign_language_bp.route('/end-session', methods=['POST'])
def end_session():
    try:
        data = request.get_json()
        session_id, err, code = _get_session_id(data)
        if err:
            return err, code
        
        session_manager.end_session(session_id)
        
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
        session_id = request.args.get('session_id')
        
        if not session_id or not session_manager.has_session(session_id):
            return jsonify({
                'success': True,
                'status': {
                    'hand_tracking_service': 'available',
                    'sign_recognition_service': 'available',
                    'current_mode': 'static',
                    'current_sentence': '',
                    'last_stable_value': None
                }
            })
        
        session = session_manager.get_session(session_id)
        return jsonify({
            'success': True,
            'status': session.get_status()
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'获取状态时发生错误: {str(e)}'
        }), 500
