import time
import threading
from typing import Dict, Any

from app.services.hand_tracking import HandTrackingService
from app.services.sign_recognition import SignRecognitionService


class RecognitionSession:
    """单个用户的识别会话，持有其独立的手部追踪与识别状态。

    每个会话都有自己的 MediaPipe 追踪器和识别服务，因此不同用户的
    帧、模式、句子、稳定性窗口彼此隔离，互不影响。
    """

    def __init__(self, config: Dict = None):
        config = config or {}
        self.hand_tracking = HandTrackingService(config.get('hand_tracking'))
        self.sign_recognition = SignRecognitionService(config.get('sign_recognition'))
        self.last_access = time.time()

    def touch(self) -> None:
        self.last_access = time.time()

    def release(self) -> None:
        # 释放 MediaPipe 资源
        try:
            self.hand_tracking.release()
        except Exception:
            pass


class SessionManager:
    """按 session_id 管理各用户的识别会话，状态全部留在服务层。

    路由只通过本管理器按 session_id 取会话，不自己保存任何跨请求状态。
    任何操作（开始/切换模式/清空/处理帧）都只作用于对应 session_id 的会话。
    """

    def __init__(self, config: Dict = None, idle_ttl: int = 1800):
        self.config = config or {}
        # 空闲多久（秒）后回收会话，避免长期泄漏 MediaPipe 资源
        self.idle_ttl = idle_ttl
        self._sessions: Dict[str, RecognitionSession] = {}
        self._lock = threading.Lock()

    def get_session(self, session_id: str) -> RecognitionSession:
        """取出（或惰性创建）指定用户的会话。"""
        key = session_id or 'default'
        with self._lock:
            self._evict_idle_locked()
            session = self._sessions.get(key)
            if session is None:
                session = RecognitionSession(self.config)
                self._sessions[key] = session
            session.touch()
            return session

    def start_session(self, session_id: str) -> RecognitionSession:
        """开始新会话：丢弃该 session_id 的旧会话，重新创建一个干净的。

        这样旧会话的稳定结果、句子、追踪状态都不会带过来，且只影响
        当前用户，不触碰其他用户的会话。
        """
        key = session_id or 'default'
        with self._lock:
            old = self._sessions.pop(key, None)
            if old is not None:
                old.release()
            session = RecognitionSession(self.config)
            self._sessions[key] = session
            return session

    def end_session(self, session_id: str) -> None:
        """结束并回收指定用户的会话。"""
        key = session_id or 'default'
        with self._lock:
            session = self._sessions.pop(key, None)
            if session is not None:
                session.release()

    def _evict_idle_locked(self) -> None:
        if self.idle_ttl <= 0:
            return
        now = time.time()
        stale = [
            key for key, sess in self._sessions.items()
            if now - sess.last_access > self.idle_ttl
        ]
        for key in stale:
            session = self._sessions.pop(key, None)
            if session is not None:
                session.release()


# 服务层单例：路由引用它，但不持有可变状态本身
session_manager = SessionManager()
