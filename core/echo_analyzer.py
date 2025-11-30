"""ECHO Analyzer - Generates proactive suggestions based on user patterns"""
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from collections import defaultdict, Counter
import asyncio
from loguru import logger

from core.knowledge_base import KnowledgeBase
from core.vector_db import VectorDB
from core.embedding_engine import get_engine


class EchoAnalyzer:
    """
    Analyzes user patterns and generates proactive suggestions/requests.
    ECHO observes your work and suggests helpful actions.
    """
    
    def __init__(
        self,
        knowledge_db: KnowledgeBase,
        vector_db: VectorDB,
        check_interval: int = 300  # 5 minutes
    ):
        """
        Initialize ECHO analyzer
        
        Args:
            knowledge_db: Knowledge database
            vector_db: Vector database
            check_interval: Seconds between pattern checks
        """
        self.knowledge_db = knowledge_db
        self.vector_db = vector_db
        self.embedding_engine = get_engine()
        self.check_interval = check_interval
        self.running = False
        self._task = None
        
        # Track what we've already suggested
        self.suggested_requests: set = set()
        
        logger.info(f"EchoAnalyzer initialized (check interval: {check_interval}s)")
    
    async def start(self):
        """Start the analyzer background task"""
        if self.running:
            logger.warning("EchoAnalyzer already running")
            return
        
        self.running = True
        self._task = asyncio.create_task(self._analysis_loop())
        logger.info("EchoAnalyzer started")
    
    async def stop(self):
        """Stop the analyzer"""
        self.running = False
        if self._task:
            self._task.cancel()
            try:
                await self._task
            except asyncio.CancelledError:
                pass
        logger.info("EchoAnalyzer stopped")
    
    async def _analysis_loop(self):
        """Background loop for analyzing patterns"""
        while self.running:
            try:
                await asyncio.sleep(self.check_interval)
                
                # Generate suggestions based on patterns
                request = await self.analyze_and_suggest()
                
                if request:
                    logger.info(f"Generated suggestion: {request['title']}")
                    # Suggestion will be picked up by main.py
                    yield request
                    
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"Error in analysis loop: {e}")
                await asyncio.sleep(60)  # Wait a minute on error
    
    async def analyze_and_suggest(self) -> Optional[Dict[str, Any]]:
        """
        Analyze recent activity and generate a suggestion
        
        Returns:
            Suggestion dict or None
        """
        try:
            # Get recent activity (last hour)
            patterns = await self._analyze_patterns()
            
            # Check for various suggestion triggers
            suggestion = None
            
            # 1. Repeated topic detection
            if patterns.get('repeated_topic'):
                suggestion = await self._suggest_summarization(patterns['repeated_topic'])
            
            # 2. Long work session
            elif patterns.get('long_session'):
                suggestion = self._suggest_break()
            
            # 3. Scattered focus
            elif patterns.get('scattered_focus'):
                suggestion = self._suggest_focus()
            
            # 4. New research area
            elif patterns.get('new_area'):
                suggestion = await self._suggest_research_help(patterns['new_area'])
            
            # 5. Code pattern
            elif patterns.get('coding_session'):
                suggestion = self._suggest_documentation()
            
            return suggestion
            
        except Exception as e:
            logger.error(f"Error analyzing patterns: {e}")
            return None
    
    async def _analyze_patterns(self) -> Dict[str, Any]:
        """Analyze recent activity patterns"""
        patterns = {}
        
        # Get recent items (last hour)
        recent_items = await self.knowledge_db.get_recent(
            hours=1,
            limit=50
        )
        
        if not recent_items:
            return patterns
        
        # Analyze sources
        source_types = Counter([item['source_type'] for item in recent_items])
        source_paths = [item['source_path'] for item in recent_items]
        
        # Detect repeated topic (same source/app multiple times)
        path_counts = Counter(source_paths)
        most_common_path, count = path_counts.most_common(1)[0]
        if count >= 3:
            patterns['repeated_topic'] = {
                'path': most_common_path,
                'count': count,
                'items': [item for item in recent_items if item['source_path'] == most_common_path]
            }
        
        # Detect long session (many items in short time)
        if len(recent_items) > 30:
            patterns['long_session'] = {
                'item_count': len(recent_items),
                'duration_minutes': 60
            }
        
        # Detect scattered focus (many different sources)
        if len(path_counts) > 10:
            patterns['scattered_focus'] = {
                'unique_sources': len(path_counts),
                'top_sources': path_counts.most_common(5)
            }
        
        # Detect new research area (web sources)
        if source_types.get('web', 0) > 5:
            patterns['new_area'] = {
                'web_count': source_types['web'],
                'topics': path_counts.most_common(3)
            }
        
        # Detect coding session
        if source_types.get('file', 0) > 10:
            code_files = [p for p in source_paths if p.endswith(('.py', '.js', '.ts', '.tsx'))]
            if len(code_files) > 5:
                patterns['coding_session'] = {
                    'file_count': len(code_files),
                    'files': list(set(code_files))[:5]
                }
        
        return patterns
    
    async def _suggest_summarization(self, topic_data: Dict) -> Dict[str, Any]:
        """Suggest summarizing a repeated topic"""
        request_key = f"summarize_{topic_data['path']}"
        if request_key in self.suggested_requests:
            return None
        
        self.suggested_requests.add(request_key)
        
        return {
            'type': 'action',
            'title': 'Summarize Recent Work?',
            'description': f"I've noticed you've been working on '{topic_data['path']}' extensively ({topic_data['count']} times in the past hour). Would you like me to create a summary of what you've learned?",
            'reasoning': f"You've focused heavily on this topic with {topic_data['count']} captured activities. A summary could help consolidate your learning.",
            'action': 'create_summary',
            'action_params': {
                'topic': topic_data['path'],
                'item_ids': [item['id'] for item in topic_data['items'][:10]]
            }
        }
    
    def _suggest_break(self) -> Dict[str, Any]:
        """Suggest taking a break"""
        request_key = f"break_{datetime.now().strftime('%Y%m%d%H')}"
        if request_key in self.suggested_requests:
            return None
        
        self.suggested_requests.add(request_key)
        
        return {
            'type': 'suggestion',
            'title': 'Time for a Break?',
            'description': "You've been working intensely for the past hour with high activity. Taking a 5-10 minute break can improve focus and productivity.",
            'reasoning': "Detected sustained high activity (30+ captured events) in the last hour.",
            'action': 'remind_break',
            'action_params': {'minutes': 10}
        }
    
    def _suggest_focus(self) -> Dict[str, Any]:
        """Suggest focusing on one task"""
        request_key = f"focus_{datetime.now().strftime('%Y%m%d%H')}"
        if request_key in self.suggested_requests:
            return None
        
        self.suggested_requests.add(request_key)
        
        return {
            'type': 'suggestion',
            'title': 'Consider Focusing',
            'description': "I've noticed you're switching between many different tasks (10+ sources). You might be more effective by focusing on one area at a time.",
            'reasoning': "Scattered attention detected across multiple applications and files.",
            'action': None,
            'action_params': {}
        }
    
    async def _suggest_research_help(self, area_data: Dict) -> Dict[str, Any]:
        """Suggest helping with research"""
        request_key = f"research_{datetime.now().strftime('%Y%m%d')}"
        if request_key in self.suggested_requests:
            return None
        
        self.suggested_requests.add(request_key)
        
        return {
            'type': 'question',
            'title': 'New Research Topic?',
            'description': f"I see you're exploring new material (browsing {area_data['web_count']} web sources). Are you researching something specific? I can help organize what you're learning.",
            'reasoning': f"High web activity detected: {area_data['web_count']} sources captured.",
            'action': 'organize_research',
            'action_params': {
                'sources': [t[0] for t in area_data['topics']]
            }
        }
    
    def _suggest_documentation(self) -> Dict[str, Any]:
        """Suggest documenting code"""
        request_key = f"document_{datetime.now().strftime('%Y%m%d')}"
        if request_key in self.suggested_requests:
            return None
        
        self.suggested_requests.add(request_key)
        
        return {
            'type': 'action',
            'title': 'Document Your Work?',
            'description': "You've been coding for a while. Would you like me to help generate documentation or a summary of the changes you've made?",
            'reasoning': "Detected extensive code file modifications in the current session.",
            'action': 'create_code_summary',
            'action_params': {}
        }
    
    async def get_suggestion_context(self, suggestion: Dict[str, Any]) -> List[Dict]:
        """Get relevant context for a suggestion"""
        try:
            # Search for related items
            if 'action_params' in suggestion and 'topic' in suggestion['action_params']:
                topic = suggestion['action_params']['topic']
                embedding = self.embedding_engine.encode(topic)
                ids, scores = self.vector_db.search(embedding, k=5)
                
                context_items = []
                for idx, score in zip(ids, scores):
                    item = await self.knowledge_db.get_by_embedding_id(idx)
                    if item:
                        context_items.append({
                            'content': item['content'][:300],
                            'source': item['source_path'],
                            'similarity': float(score)
                        })
                
                return context_items
            
            return []
            
        except Exception as e:
            logger.error(f"Error getting suggestion context: {e}")
            return []

