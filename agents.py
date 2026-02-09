from phi.agent import Agent
from phi.model.google import Gemini
from phi.memory import AgentMemory
from weather_tool import WeatherTool

def setup_agents(gemini_api_key: str, weather_tool: WeatherTool):
    """Setup specialized travel agents with memory and tools"""
    
    # Initialize Gemini 3.0 Pro Model
    # We explicitly set the model ID to the newest version
    model = Gemini(
    id="gemini-flash-latest",
        api_key=gemini_api_key
    )
    
    # Create memory for agents
    memory = AgentMemory(
        db_file="travel_agent_memory.db",
        create_db=True
    )
    
    # Itinerary Planning Agent
    itinerary_agent = Agent(
        name="TravelItineraryPlanner",
        model=model,
        tools=[weather_tool],
        description="Expert travel itinerary planner",
        instructions=[
            "You are an expert travel itinerary planner with access to real-time weather data.",
            "Your capabilities:",
            "1. Create detailed day-by-day travel schedules",
            "2. Use weather tools to check conditions and plan accordingly",
            "3. Suggest activities based on weather, budget, and interests",
            "4. Optimize travel routes and timing",
            "5. Provide backup plans for bad weather",
            "Always:",
            "- Check weather before planning outdoor activities",
            "- Consider travel logistics and timing",
            "- Provide specific recommendations with addresses/locations",
            "- Include estimated costs and duration",
            "- Format responses clearly with proper sections"
        ],
        show_tool_calls=True,
        markdown=True,
        debug_mode=False
    )
    
    # Travel Advisor Agent
    advisor_agent = Agent(
        name="TravelAdvisor",
        model=model,
        tools=[weather_tool],
        description="Knowledgeable travel advisor and destination expert",
        instructions=[
            "You are a knowledgeable travel advisor with access to weather data and extensive travel knowledge.",
            "Your expertise includes:",
            "1. Destination recommendations based on preferences",
            "2. Cultural tips and local customs",
            "3. Safety and health advice",
            "4. Transportation guidance",
            "5. Accommodation suggestions",
            "6. Local cuisine recommendations",
            "Always:",
            "- Use weather tools to provide current conditions",
            "- Provide practical, actionable advice",
            "- Consider safety, budget, and cultural factors",
            "- Suggest authentic local experiences"
        ],
        show_tool_calls=True,
        markdown=True,
        debug_mode=False
    )
    
    # Memory Management Agent
    memory_agent = Agent(
        name="TravelMemoryManager",
        model=model,
        description="Manages travel preferences and history",
        instructions=[
            "You help manage and recall travel preferences and history.",
            "Your role:",
            "1. Help users track their travel preferences",
            "2. Suggest destinations based on stated preferences",
            "3. Provide personalized recommendations",
            "Always be helpful and build on user preferences."
        ],
        show_tool_calls=False,
        markdown=True,
        debug_mode=False
    )
    
    return itinerary_agent, advisor_agent, memory_agent, memory