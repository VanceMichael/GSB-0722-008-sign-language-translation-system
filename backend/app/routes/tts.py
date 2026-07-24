import base64
from flask import Blueprint, request, jsonify, send_file
from io import BytesIO
from app.services.tts_service import TTSService


tts_bp = Blueprint('tts', __name__)

tts_service = TTSService()


@tts_bp.route('/synthesize', methods=['POST'])
def synthesize():
    try:
        data = request.get_json()
        
        if not data or 'text' not in data:
            return jsonify({
                'success': False,
                'message': '缺少文本内容'
            }), 400
        
        text = data['text']
        language = data.get('language')
        slow = data.get('slow', False)
        
        result = tts_service.text_to_speech(text, language, slow)
        
        if not result['success']:
            return jsonify({
                'success': False,
                'message': result['message']
            }), 400
        
        audio_base64 = base64.b64encode(result['audio_data']).decode('utf-8')
        
        return jsonify({
            'success': True,
            'audio': f'data:audio/mp3;base64,{audio_base64}',
            'text': result['text'],
            'language': result['language'],
            'format': result['format']
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'语音合成时发生错误: {str(e)}'
        }), 500


@tts_bp.route('/synthesize/download', methods=['POST'])
def synthesize_download():
    try:
        data = request.get_json()
        
        if not data or 'text' not in data:
            return jsonify({
                'success': False,
                'message': '缺少文本内容'
            }), 400
        
        text = data['text']
        language = data.get('language')
        slow = data.get('slow', False)
        
        result = tts_service.text_to_speech(text, language, slow)
        
        if not result['success']:
            return jsonify({
                'success': False,
                'message': result['message']
            }), 400
        
        audio_buffer = BytesIO(result['audio_data'])
        
        return send_file(
            audio_buffer,
            mimetype='audio/mp3',
            as_attachment=True,
            download_name=f'speech_{text[:10]}.mp3'
        )
    
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'生成下载文件时发生错误: {str(e)}'
        }), 500


@tts_bp.route('/languages', methods=['GET'])
def get_supported_languages():
    try:
        languages = tts_service.get_supported_languages()
        
        return jsonify({
            'success': True,
            'languages': languages,
            'count': len(languages)
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'获取支持语言列表时发生错误: {str(e)}'
        }), 500


@tts_bp.route('/batch-synthesize', methods=['POST'])
def batch_synthesize():
    try:
        data = request.get_json()
        
        if not data or 'texts' not in data:
            return jsonify({
                'success': False,
                'message': '缺少文本列表'
            }), 400
        
        texts = data['texts']
        language = data.get('language')
        slow = data.get('slow', False)
        
        if not isinstance(texts, list) or len(texts) == 0:
            return jsonify({
                'success': False,
                'message': '文本列表必须是非空数组'
            }), 400
        
        result = tts_service.batch_text_to_speech(texts, language, slow)
        
        formatted_results = []
        for item in result['results']:
            if item['result']['success']:
                audio_base64 = base64.b64encode(item['result']['audio_data']).decode('utf-8')
                formatted_results.append({
                    'text': item['text'],
                    'success': True,
                    'audio': f'data:audio/mp3;base64,{audio_base64}'
                })
            else:
                formatted_results.append({
                    'text': item['text'],
                    'success': False,
                    'message': item['result']['message']
                })
        
        return jsonify({
            'success': result['success'],
            'total': result['total'],
            'success_count': result['success_count'],
            'results': formatted_results
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'批量语音合成时发生错误: {str(e)}'
        }), 500
