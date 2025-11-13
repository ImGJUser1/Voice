# core/memoria_integration.py
"""
Memoria Integration for Hi Jamme Pro
Self-contained JSON-based memory system (no external deps)
"""

from typing import List, Dict, Any
from datetime import datetime
from utils.helpers import Helpers

class MemoriaIntegration:
    """Complete memory integration using persistent JSON storage"""
    
    def __init__(self, storage_path: str = "data/memories/memoria.json"):
        self.storage_path = storage_path
        self.memories: List[Dict[str, Any]] = Helpers.safe_json_load(storage_path, [])
        print("🧠 Memoria integration initialized (persistent JSON)")
    
    def add_memory(self, content: str, memory_type: str = "general", source: str = "user", **kwargs) -> int:
        """Add a memory entry with metadata"""
        memory = {
            "id": len(self.memories) + 1,
            "content": content,
            "type": memory_type,
            "source": f"{source}:{memory_type}",
            "timestamp": datetime.now().isoformat(),
            "metadata": kwargs
        }
        self.memories.append(memory)
        Helpers.safe_json_save(self.storage_path, self.memories)
        print(f"🧠 Added memory ({memory_type}): {content[:50]}...")
        return memory["id"]
    
    def search_memories(self, query: str, limit: int = 10) -> List[Dict[str, Any]]:
        """Simple keyword search across memories"""
        query_lower = query.lower()
        matches = [
            m for m in self.memories 
            if (
                query_lower in m["content"].lower() or 
                query_lower in str(m.get("metadata", "")).lower()
            )
        ]
        return matches[:limit]
    
    def log_conversation(self, user_message: str, assistant_response: str) -> None:
        """Log a full conversation turn"""
        conv_content = f"User: {user_message}\nAssistant: {assistant_response}"
        self.add_memory(conv_content, memory_type="conversation", source="voice")
    
    def log_activity(self, activity_type: str, details: str) -> None:
        """Log system/app activity"""
        activity_content = f"{activity_type}: {details}"
        self.add_memory(activity_content, memory_type="activity", source="system")
    
    def get_memory_stats(self) -> Dict[str, Any]:
        """Get memory usage statistics"""
        types_count = {}
        for m in self.memories:
            t = m["type"]
            types_count[t] = types_count.get(t, 0) + 1
        
        return {
            "status": "active",
            "total_memories": len(self.memories),
            "types": types_count,
            "storage_path": self.storage_path
        }
    
    def is_available(self) -> bool:
        """Always available (internal implementation)"""
        return True
    
    def close(self) -> None:
        """Ensure final save"""
        Helpers.safe_json_save(self.storage_path, self.memories)
        print("🧠 Memoria integration closed")