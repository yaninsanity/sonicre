"""
Service layer for Music Generation
Handles async API calls and business logic
"""
import aiohttp
import asyncio
from django.conf import settings
from system_config.models import SystemConfig
import logging

logger = logging.getLogger('sonicre.musicgen')

# Retry configuration
MAX_RETRIES = 3
BACKOFF_SECONDS = [1, 3, 7]


async def call_music_api(session_data):
    """
    Async call to Music Generation API with retry logic
    
    Args:
        session_data: dict with keys: endpoint, payload, api_key
    
    Returns:
        dict with API response
    
    Raises:
        Exception if all retries fail
    """
    endpoint = session_data['endpoint']
    payload = session_data['payload']
    api_key = session_data['api_key']
    
    headers = {
        'Authorization': f'Bearer {api_key}',
        'Content-Type': 'application/json'
    }
    
    last_error = None
    
    for attempt in range(MAX_RETRIES):
        try:
            async with aiohttp.ClientSession() as client_session:
                async with client_session.post(
                    endpoint,
                    json=payload,
                    headers=headers,
                    timeout=aiohttp.ClientTimeout(total=120)
                ) as response:
                    if response.status == 200:
                        result = await response.json()
                        logger.info(f"MusicAPI success on attempt {attempt + 1}")
                        return result
                    else:
                        error_text = await response.text()
                        last_error = f"HTTP {response.status}: {error_text}"
                        logger.warning(f"MusicAPI attempt {attempt + 1} failed: {last_error}")
        
        except asyncio.TimeoutError:
            last_error = "Request timeout"
            logger.warning(f"MusicAPI attempt {attempt + 1} timed out")
        
        except Exception as e:
            last_error = str(e)
            logger.error(f"MusicAPI attempt {attempt + 1} error: {last_error}")
        
        # Wait before retry (except on last attempt)
        if attempt < MAX_RETRIES - 1:
            await asyncio.sleep(BACKOFF_SECONDS[attempt])
    
    # All retries failed
    raise Exception(f"MusicAPI failed after {MAX_RETRIES} attempts. Last error: {last_error}")


def generate_music_sync(session):
    """
    Synchronous wrapper for music generation (for Celery Phase 1)
    
    Args:
        session: MusicGenSession instance
    """
    import os
    from django.utils import timezone
    
    try:
        # Get SystemConfig
        config = SystemConfig.get_config()
        
        # Prepare API call
        session_data = {
            'endpoint': session.music_api_endpoint,
            'payload': session.music_api_payload,
            'api_key': config.musicapi_api_key
        }
        
        # Call API (sync wrapper)
        result = asyncio.run(call_music_api(session_data))
        
        # Save result
        session.music_api_result = result
        session.output_path = result.get('output_path', '')
        session.duration_out = result.get('duration', 0)
        session.cost_usd = result.get('cost_usd', 0)
        session.status = 'SUCCESS'
        session.completed_at = timezone.now()
        session.save()
        
        # Assign learning materials
        session.assign_learning_materials()
        
        # Deduct quota
        if not session.user.profile.is_unlimited:
            session.user.profile.consume_quota(1)
        
        logger.info(f"Session {session.id} completed successfully")
        return session
    
    except Exception as e:
        session.status = 'FAILED'
        session.error_message = str(e)
        session.completed_at = timezone.now()
        session.save()
        logger.error(f"Session {session.id} failed: {e}")
        raise
