import requests
from repositories.steam_game_info import get_steam_game_info

def get_trending_games(limit=10):
    url = "https://store.steampowered.com/api/featuredcategories"
    try:
        res = requests.get(url)
        res.raise_for_status()
        data = res.json()

        top_sellers = data.get("top_sellers", {}).get("items", [])
        trending = []
        seen_ids = set([1675200])
        
        for item in top_sellers:
            appid = item.get("id")
        
            if appid in seen_ids:
                continue
            
            game_info = get_steam_game_info(appid)
            
            if game_info:
                trending.append(game_info)
                seen_ids.add(appid)
            
            if len(trending) >= limit:
                break
            
        return trending

    except Exception as e:
        print("Error fetching trending games:", e)
        return []