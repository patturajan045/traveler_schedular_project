from datetime import datetime
from typing import Any, List, Dict
from pymongo import MongoClient
from pymongo.database import Database

class TravelDatabase:
    """MongoDB database manager for travel scheduler"""
    
    def __init__(self, connection_string: str = "mongodb://localhost:27017"):
        self.connection_string = connection_string
        self.client: MongoClient | None = None
        self.db: Database | None = None
        self.connect()
    
    def connect(self):
        """Connect to MongoDB"""
        try:
            self.client = MongoClient(self.connection_string)
            if self.client:
                self.db = self.client.travel_scheduler
                # Test connection
                self.client.admin.command('ping')
                print(f"✅ Connected to MongoDB at {self.connection_string}")
                
                # Create indexes if they don't exist
                self._create_indexes()
                
        except Exception as e:
            print(f"❌ Failed to connect to MongoDB: {e}")
            print("💡 Make sure MongoDB is running on localhost:27017")
            self.db = None

    def _create_indexes(self):
        """Create database indexes for faster search"""
        # This is the function that was missing!
        if self.db is not None:
            self.db.trip_history.create_index("user_id")
            self.db.agent_memory.create_index("user_id")

    def save_trip_history(self, user_id: str, trip_data: Dict[str, Any]):
        """Save a generated trip to history"""
        if self.db is None: return
        
        trip_data["user_id"] = user_id
        trip_data["created_at"] = datetime.now()
        self.db.trip_history.insert_one(trip_data)

    def get_trip_history(self, user_id: str) -> List[Dict[str, Any]]:
        """Get trip history for a user"""
        if self.db is None: return []
        
        return list(self.db.trip_history.find(
            {"user_id": user_id},
            {"_id": 0}
        ).sort("created_at", -1))

    def save_agent_memory(self, user_id: str, agent_type: str, prompt: str, response: str):
        """Save chat history"""
        if self.db is None: return
        
        memory_data = {
            "user_id": user_id,
            "agent_type": agent_type,
            "prompt": prompt,
            "response": response,
            "timestamp": datetime.now()
        }
        self.db.agent_memory.insert_one(memory_data)

    def save_user_preferences(self, user_id: str, preferences: Dict[str, Any]):
        """Save or update user preferences"""
        if self.db is None: return
        
        self.db.user_preferences.update_one(
            {"user_id": user_id},
            {"$set": {"preferences": preferences, "updated_at": datetime.now()}},
            upsert=True
        )