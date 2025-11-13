# core/memory_manager.py
import json
import sqlite3
from datetime import datetime, timedelta
from pathlib import Path

class MemoryManager:
    """Enhanced memory management system with semantic search"""
    
    def __init__(self, db_path="data/memories/memory.db"):
        self.db_path = db_path
        self.setup_database()
        
    def setup_database(self):
        """Initialize memory database"""
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Create memories table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS memories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                content TEXT NOT NULL,
                memory_type TEXT NOT NULL,
                source TEXT NOT NULL,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                importance INTEGER DEFAULT 5,
                embedding BLOB,
                tags TEXT,
                metadata TEXT
            )
        ''')
        
        # Create user preferences table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user_preferences (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL,
                updated DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Create command history table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS command_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                command TEXT NOT NULL,
                response TEXT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                success BOOLEAN DEFAULT TRUE
            )
        ''')
        
        # Create indexes for better performance
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_memories_timestamp ON memories(timestamp)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_memories_type ON memories(memory_type)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_command_history_timestamp ON command_history(timestamp)')
        
        conn.commit()
        conn.close()
        
    def add_memory(self, content, memory_type="general", source="user", importance=5, tags=None, metadata=None):
        """Add a new memory to the database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        tags_json = json.dumps(tags) if tags else '[]'
        metadata_json = json.dumps(metadata) if metadata else '{}'
        
        cursor.execute('''
            INSERT INTO memories (content, memory_type, source, importance, tags, metadata)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (content, memory_type, source, importance, tags_json, metadata_json))
        
        memory_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return memory_id
        
    def search_memories(self, query=None, memory_type=None, limit=10, days_back=30):
        """Search memories with filters"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        sql = "SELECT * FROM memories WHERE 1=1"
        params = []
        
        if query:
            sql += " AND content LIKE ?"
            params.append(f'%{query}%')
            
        if memory_type:
            sql += " AND memory_type = ?"
            params.append(memory_type)
            
        if days_back:
            cutoff_date = datetime.now() - timedelta(days=days_back)
            sql += " AND timestamp > ?"
            params.append(cutoff_date.isoformat())
            
        sql += " ORDER BY timestamp DESC LIMIT ?"
        params.append(limit)
        
        cursor.execute(sql, params)
        results = cursor.fetchall()
        
        # Convert to list of dictionaries
        memories = []
        for row in results:
            memory = {
                'id': row[0],
                'content': row[1],
                'memory_type': row[2],
                'source': row[3],
                'timestamp': row[4],
                'importance': row[5],
                'embedding': row[6],
                'tags': json.loads(row[7]) if row[7] else [],
                'metadata': json.loads(row[8]) if row[8] else {}
            }
            memories.append(memory)
            
        conn.close()
        return memories
        
    def get_recent_memories(self, limit=20):
        """Get most recent memories"""
        return self.search_memories(limit=limit, days_back=7)
        
    def get_memory_statistics(self):
        """Get memory system statistics"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Total memories
        cursor.execute("SELECT COUNT(*) FROM memories")
        total_memories = cursor.fetchone()[0]
        
        # Memory types
        cursor.execute("SELECT memory_type, COUNT(*) FROM memories GROUP BY memory_type")
        memory_types = cursor.fetchall()
        
        # Date range
        cursor.execute("SELECT MIN(timestamp), MAX(timestamp) FROM memories")
        date_range = cursor.fetchone()
        
        conn.close()
        
        return {
            'total_memories': total_memories,
            'memory_types': dict(memory_types),
            'oldest_memory': date_range[0] if date_range[0] else 'Never',
            'newest_memory': date_range[1] if date_range[1] else 'Never'
        }
        
    def log_command(self, command, response=None, success=True):
        """Log user commands for learning patterns"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO command_history (command, response, success)
            VALUES (?, ?, ?)
        ''', (command, response, success))
        
        conn.commit()
        conn.close()
        
    def get_recent_commands(self, limit=10):
        """Get recent command history"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT command, response, timestamp, success 
            FROM command_history 
            ORDER BY timestamp DESC 
            LIMIT ?
        ''', (limit,))
        
        results = cursor.fetchall()
        commands = []
        for row in results:
            commands.append({
                'command': row[0],
                'response': row[1],
                'timestamp': datetime.fromisoformat(row[2]),
                'success': bool(row[3])
            })
            
        conn.close()
        return commands
        
    def set_user_preference(self, key, value):
        """Set user preference"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT OR REPLACE INTO user_preferences (key, value, updated)
            VALUES (?, ?, CURRENT_TIMESTAMP)
        ''', (key, value))
        
        conn.commit()
        conn.close()
        
    def get_user_preference(self, key, default=None):
        """Get user preference"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('SELECT value FROM user_preferences WHERE key = ?', (key,))
        result = cursor.fetchone()
        
        conn.close()
        
        return result[0] if result else default
        
    def get_all_user_preferences(self):
        """Get all user preferences"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('SELECT key, value FROM user_preferences')
        results = cursor.fetchall()
        
        preferences = {row[0]: row[1] for row in results}
        conn.close()
        
        return preferences
        
    def cleanup_old_memories(self, days_old=365):
        """Clean up memories older than specified days"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cutoff_date = datetime.now() - timedelta(days=days_old)
        
        cursor.execute('DELETE FROM memories WHERE timestamp < ?', (cutoff_date.isoformat(),))
        deleted_count = cursor.rowcount
        
        conn.commit()
        conn.close()
        
        return deleted_count
        
    def close(self):
        """Close database connections"""
        # SQLite connections are closed automatically, but this is for future compatibility
        pass