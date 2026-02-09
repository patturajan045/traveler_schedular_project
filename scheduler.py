from weather_tool import WeatherTool
from knowledge_helper import TravelKnowledgeHelper
from agents import setup_agents
from database import TravelDatabase

class TravelScheduler:
    """Main Travel Scheduler with Phidata Agents"""
    
    def __init__(self, gemini_api_key: str, weather_api_key: str, 
                 mongodb_uri: str = "mongodb://localhost:27017"):
        self.gemini_api_key = gemini_api_key
        self.weather_api_key = weather_api_key
        self.user_id = "default_user"
        
        # Initialize custom tools and knowledge helper
        self.weather_tool = WeatherTool(weather_api_key)
        self.travel_knowledge = TravelKnowledgeHelper()
        
        # Initialize MongoDB database
        try:
            self.db = TravelDatabase(mongodb_uri)
            print("✅ MongoDB database connected successfully")
        except Exception as e:
            print(f"⚠️ Warning: MongoDB connection failed: {e}")
            print("📝 Continuing without database persistence...")
            self.db = None
        
        # Initialize specialized agents
        self.itinerary_agent, self.advisor_agent, self.memory_agent, self.memory = setup_agents(
            gemini_api_key, self.weather_tool
        )
    
    def plan_complete_trip(self, destination: str, start_date: str, end_date: str, 
                          preferences: str = "", budget: str = "moderate") -> str:
        """Plan a complete trip using the itinerary agent"""
        
        prompt = f"""
        Plan a comprehensive travel itinerary with these details:
        
        🏙️ **Destination:** {destination}
        📅 **Travel Dates:** {start_date} to {end_date}
        ❤️ **Preferences:** {preferences}
        💰 **Budget:** {budget}
        
        Please use your weather tools to check current conditions and forecast.
        Create a detailed plan that includes:
        
        1. **Day-by-day itinerary** with specific activities
        2. **Weather-appropriate suggestions** using current data
        3. **Restaurant and dining recommendations**
        4. **Transportation guide**
        5. **Accommodation suggestions**
        6. **Budget breakdown**
        7. **Cultural tips and local customs**
        8. **Emergency information**
        
        Remember this conversation for future trip planning assistance.
        """
        
        response = self.itinerary_agent.run(prompt)
        content = response.content if hasattr(response, 'content') else str(response)
        
        # Save trip to database
        if self.db:
            trip_data = {
                "destination": destination,
                "start_date": start_date,
                "end_date": end_date,
                "preferences": preferences,
                "budget": budget,
                "itinerary": content
            }
            self.db.save_trip_history(self.user_id, trip_data)
            self.db.save_agent_memory(self.user_id, "itinerary", prompt, content)
        
        return content
    
    def get_destination_recommendations(self, preferences: str, season: str = "", 
                                     budget: str = "moderate", duration: str = "1 week") -> str:
        """Get destination recommendations from the advisor agent"""
        
        prompt = f"""
        Based on my travel profile and preferences, recommend the best destinations:
        
        🎯 **Preferences:** {preferences}
        🌸 **Season:** {season}
        💰 **Budget:** {budget}
        ⏰ **Duration:** {duration}
        
        Please:
        1. Check weather conditions for potential destinations
        2. Consider my past travel history if any
        3. Provide 5 detailed destination recommendations
        4. Include budget estimates and best timing
        5. Explain why each destination fits my preferences
        """
        
        response = self.advisor_agent.run(prompt)
        content = response.content if hasattr(response, 'content') else str(response)
        
        if self.db:
            user_prefs = {
                "preferences": preferences,
                "season": season,
                "budget": budget,
                "duration": duration
            }
            self.db.save_user_preferences(self.user_id, user_prefs)
            self.db.save_agent_memory(self.user_id, "advisor", prompt, content)
        
        return content

    def get_travel_tips(self, destination: str, style: str) -> str:
        """Get travel tips from advisor agent"""
        prompt = f"""
        Give me specific travel tips for:
        🌍 Destination: {destination}
        🎒 Travel Style: {style}
        
        Include:
        1. Safety advice
        2. Packing essentials
        3. Local customs to respect
        4. Money saving tips
        5. Hidden gems
        """
        response = self.advisor_agent.run(prompt)
        content = response.content if hasattr(response, 'content') else str(response)
        
        if self.db:
            self.db.save_agent_memory(self.user_id, "advisor", prompt, content)
            
        return content

    def optimize_itinerary(self, current_itinerary: str, feedback: str) -> str:
        """Optimize an existing itinerary based on feedback"""
        prompt = f"""
        Optimize this itinerary based on the feedback:
        
        📋 Current Itinerary:
        {current_itinerary}
        
        💭 User Feedback:
        {feedback}
        
        Please provide the updated itinerary with changes highlighted.
        """
        response = self.itinerary_agent.run(prompt)
        content = response.content if hasattr(response, 'content') else str(response)
        
        if self.db:
            self.db.save_agent_memory(self.user_id, "itinerary", prompt, content)
            
        return content

    def recall_travel_history(self) -> str:
        """Recall travel history from database"""
        if not self.db:
            return "⚠️ Database not connected. History unavailable."
            
        history = self.db.get_trip_history(self.user_id)
        if not history:
            return "📭 No travel history found."
            
        formatted_history = "### 📚 Your Travel History\n\n"
        for trip in history:
            dest = trip.get('destination', 'Unknown')
            # Handle different date keys safely
            start = trip.get('start_date', trip.get('dates', '?'))
            formatted_history += f"- **{dest}** ({start})\n"
            
        return formatted_history

    def chat_with_agent(self, message: str, agent_type: str = "advisor") -> str:
        """Chat directly with a specific agent"""
        
        match agent_type:
            case "itinerary":
                agent = self.itinerary_agent
            case "memory":
                agent = self.memory_agent
            case _:
                agent = self.advisor_agent
        
        response = agent.run(message)
        content = response.content if hasattr(response, 'content') else str(response)
        
        if self.db:
            self.db.save_agent_memory(self.user_id, agent_type, message, content)
        
        return content