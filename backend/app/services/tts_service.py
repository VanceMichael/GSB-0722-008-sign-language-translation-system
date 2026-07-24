import os
import io
import tempfile
from gtts import gTTS
from typing import Dict, Any, Optional


class TTSService:
    def __init__(self, config: Dict = None):
        self.config = config or {
            'language': 'zh-CN',
            'slow': False
        }
        
        self.temp_dir = tempfile.gettempdir()
    
    def text_to_speech(
        self, 
        text: str, 
        language: Optional[str] = None,
        slow: Optional[bool] = None
    ) -> Dict[str, Any]:
        if not text or not text.strip():
            return {
                'success': False,
                'message': '文本内容为空'
            }
        
        lang = language or self.config['language']
        is_slow = slow if slow is not None else self.config['slow']
        
        try:
            tts = gTTS(text=text, lang=lang, slow=is_slow)
            
            audio_buffer = io.BytesIO()
            tts.write_to_fp(audio_buffer)
            audio_buffer.seek(0)
            
            audio_data = audio_buffer.getvalue()
            
            return {
                'success': True,
                'audio_data': audio_data,
                'format': 'mp3',
                'text': text,
                'language': lang,
                'slow': is_slow
            }
            
        except Exception as e:
            return {
                'success': False,
                'message': f'语音合成失败: {str(e)}'
            }
    
    def save_to_file(
        self, 
        text: str, 
        output_path: str,
        language: Optional[str] = None,
        slow: Optional[bool] = None
    ) -> Dict[str, Any]:
        result = self.text_to_speech(text, language, slow)
        
        if not result['success']:
            return result
        
        try:
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            
            with open(output_path, 'wb') as f:
                f.write(result['audio_data'])
            
            return {
                'success': True,
                'file_path': output_path,
                'text': text,
                'language': result['language']
            }
            
        except Exception as e:
            return {
                'success': False,
                'message': f'保存音频文件失败: {str(e)}'
            }
    
    def batch_text_to_speech(
        self, 
        texts: list,
        language: Optional[str] = None,
        slow: Optional[bool] = None
    ) -> Dict[str, Any]:
        results = []
        
        for text in texts:
            result = self.text_to_speech(text, language, slow)
            results.append({
                'text': text,
                'result': result
            })
        
        success_count = sum(1 for r in results if r['result']['success'])
        
        return {
            'success': success_count == len(texts),
            'total': len(texts),
            'success_count': success_count,
            'results': results
        }
    
    def get_supported_languages(self) -> Dict[str, str]:
        return {
            'zh-CN': '中文（简体）',
            'zh-TW': '中文（繁体）',
            'en': '英语',
            'en-US': '英语（美国）',
            'en-GB': '英语（英国）',
            'ja': '日语',
            'ko': '韩语',
            'fr': '法语',
            'de': '德语',
            'es': '西班牙语',
            'pt': '葡萄牙语',
            'ru': '俄语',
            'ar': '阿拉伯语',
            'hi': '印地语'
        }
