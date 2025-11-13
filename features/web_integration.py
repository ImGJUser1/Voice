# features/web_integration.py
import requests
from bs4 import BeautifulSoup
import json
import re

class WebIntegration:
    """Web scraping and API integrations"""
    
    def __init__(self, assistant):
        self.assistant = assistant
        self.api_keys = {}
        self.search_history = []
        
    def initialize(self):
        """Initialize web integration"""
        self.load_api_keys()
        
    def load_api_keys(self):
        """Load API keys"""
        try:
            with open('data/config/api_keys.json', 'r') as f:
                self.api_keys = json.load(f)
        except FileNotFoundError:
            self.api_keys = {
                'weather': '8222a68f458999eb80c08123cc7ea547',
                'news': ''
            }
            
    def get_weather(self, city=None):
        """Get weather information"""
        if not city:
            city = self.assistant.memory.get_user_preference('location', 'Delhi')
            
        try:
            api_key = self.api_keys.get('weather')
            if not api_key:
                return "Weather API key not configured"
                
            url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={api_key}&units=metric"
            response = requests.get(url, timeout=10)
            data = response.json()
            
            if data["cod"] == 200:
                temp = data["main"]["temp"]
                desc = data["weather"][0]["description"]
                humidity = data["main"]["humidity"]
                return f"{temp}°C, {desc} in {city}. Humidity: {humidity}%"
            else:
                return f"Weather not available for {city}"
        except Exception as e:
            return f"Weather service unavailable: {str(e)}"
            
    def search_web(self, query, max_results=3):
        """Search the web for information"""
        try:
            # Simple web scraping example (in real implementation, use proper APIs)
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            
            # Use DuckDuckGo or other search engine
            search_url = f"https://html.duckduckgo.com/html/?q={query}"
            response = requests.get(search_url, headers=headers, timeout=10)
            soup = BeautifulSoup(response.content, 'html.parser')
            
            results = []
            for result in soup.find_all('a', class_='result__a')[:max_results]:
                title = result.get_text().strip()
                link = result.get('href', '')
                results.append({'title': title, 'link': link})
                
            self.search_history.append({
                'query': query,
                'results': results,
                'timestamp': datetime.now().isoformat()
            })
            
            return results
            
        except Exception as e:
            print(f"Web search error: {e}")
            return []
            
    def get_news_headlines(self, category='general', count=5):
        """Get news headlines"""
        try:
            # Using NewsAPI or similar service
            api_key = self.api_keys.get('news')
            if not api_key:
                return "News API key not configured"
                
            url = f"https://newsapi.org/v2/top-headlines?category={category}&pageSize={count}&apiKey={api_key}"
            response = requests.get(url, timeout=10)
            data = response.json()
            
            if data['status'] == 'ok':
                headlines = [article['title'] for article in data['articles'][:count]]
                return headlines
            else:
                return "Unable to fetch news"
                
        except Exception as e:
            return f"News service unavailable: {str(e)}"
            
    def scrape_website(self, url, elements=None):
        """Scrape specific website content"""
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            response = requests.get(url, headers=headers, timeout=10)
            soup = BeautifulSoup(response.content, 'html.parser')
            
            content = []
            if elements:
                for element in elements:
                    tags = soup.find_all(element)
                    for tag in tags[:5]:  # Limit to 5 elements
                        content.append(tag.get_text().strip())
            else:
                # Extract main content
                paragraphs = soup.find_all('p')[:10]
                content = [p.get_text().strip() for p in paragraphs if p.get_text().strip()]
                
            return content
            
        except Exception as e:
            return f"Scraping failed: {str(e)}"
            
    def can_handle(self, command):
        """Check if this module can handle the command"""
        web_keywords = [
            'search', 'look up', 'find', 'browse', 'scrape',
            'news', 'headlines', 'latest', 'trending'
        ]
        return any(keyword in command for keyword in web_keywords)
        
    def handle_command(self, command):
        """Handle web-related commands"""
        if 'search' in command or 'look up' in command:
            return self.handle_search_command(command)
            
        elif 'news' in command:
            return self.handle_news_command(command)
            
        elif 'weather' in command:
            return self.handle_weather_command(command)
            
        elif 'scrape' in command:
            return self.handle_scrape_command(command)
            
        return None
        
    def handle_search_command(self, command):
        """Handle search commands"""
        # Extract search query
        if 'for' in command:
            query_start = command.find('for') + 4
        elif 'search' in command:
            query_start = command.find('search') + 7
        else:
            query_start = command.find('look up') + 8
            
        query = command[query_start:].strip()
        
        if query:
            results = self.search_web(query, max_results=3)
            if results:
                response = f"Here's what I found about {query}:\n"
                for i, result in enumerate(results, 1):
                    response += f"{i}. {result['title']}\n"
                return response
            else:
                return f"No results found for {query}"
        else:
            return "What would you like me to search for?"
            
    def handle_news_command(self, command):
        """Handle news commands"""
        category = 'general'
        if 'tech' in command or 'technology' in command:
            category = 'technology'
        elif 'sports' in command:
            category = 'sports'
        elif 'business' in command:
            category = 'business'
            
        headlines = self.get_news_headlines(category, 3)
        if isinstance(headlines, list):
            response = f"Latest {category} news:\n"
            for i, headline in enumerate(headlines, 1):
                response += f"{i}. {headline}\n"
            return response
        else:
            return headlines
            
    def handle_weather_command(self, command):
        """Handle weather commands"""
        city = None
        if 'in' in command:
            city = command.split('in')[-1].strip()
            
        return self.get_weather(city)
        
    def handle_scrape_command(self, command):
        """Handle web scraping commands"""
        # Simple implementation - in real use, be careful about terms of service
        return "Web scraping functionality is available for specific websites."
        
    def shutdown(self):
        """Cleanup on shutdown"""
        pass