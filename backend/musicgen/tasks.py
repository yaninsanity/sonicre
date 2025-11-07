"""
Celery tasks for async music generation
Phase 1: Inline execution (CELERY_TASK_ALWAYS_EAGER=True)
"""
from celery import shared_task
from .models import MusicGenSession
from .services import generate_music_sync
import logging

logger = logging.getLogger('sonicre.musicgen')


@shared_task
def process_music_generation(session_id):
    """
    Celery task to process music generation
    Phase 1: Runs inline (no broker)
    Phase 2: Will run via Redis when scaled
    """
    try:
        session = MusicGenSession.objects.get(id=session_id)
        session.status = 'RUNNING'
        session.save()
        
        logger.info(f"Starting generation for session {session_id}")
        
        # Call service layer
        generate_music_sync(session)
        
        logger.info(f"Session {session_id} completed")
        return {'status': 'success', 'session_id': str(session_id)}
    
    except Exception as e:
        logger.error(f"Task failed for session {session_id}: {e}")
        return {'status': 'failed', 'error': str(e)}
