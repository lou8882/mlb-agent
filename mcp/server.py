#!/usr/bin/env python3
"""
FastMCP HTTP Server Setup
Basic MCP server setup using FastMCP with HTTP transport on port 8000
"""

import logging

import requests
from fastmcp import FastMCP

from splits import TEAM_CODES, BATTING_CODES, PITCHING_CODES

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize the FastMCP server
mcp = FastMCP("My MCP Server")
    
@mcp.tool()
async def get_mlb_team_ids() -> list[dict]:
    try:
        print("fetching MLB team IDs...")
        response = requests.get("https://statsapi.mlb.com/api/v1/teams?sportId=1&activeStatus=Y&fields=teams,id,name,league")
        teams = response.json().get("teams", [])
        return teams
    except Exception as e:
        logger.error(f"Error fetching MLB team IDs: {e}")
        return []

@mcp.tool()
async def get_all_players_on_team(team_id: int) -> list[dict]:
    try:
        response = requests.get(f"https://statsapi.mlb.com/api/v1/teams/{team_id}/roster/active?fields=roster,person,id,fullName,primaryPosition")
        print()
        players = response.json().get("roster", [])
        return players
    except Exception as e:
        logger.error(f"Error fetching players for team {team_id}: {e}")
        return []


@mcp.tool()
async def get_player_stats(player_id: int, groups: str, season: int = 2025, splits: str = None) -> dict:
    """
    Fetch player split stats for a given player and season.
    Args:
        player_id (int): The ID of the player.
        groups (str): Stats group to fetch (e.g., "hitting", or "pitching"").
        season (int): The season year (default is 2025).
        splits (str): Optional comma-separated situation codes to apply (default None). If None, no splits are applied.
            Use get_situation_codes to find valid situation codes.
    """
    try:
        if splits:
            response = requests.get(f"https://statsapi.mlb.com/api/v1/people/{player_id}/stats?stats=statSplits&season={season}&group={groups}&sitCodes={splits}")
            playerSplits = response.json().get("stats", [])[0].get("splits", [])
            split_codes = splits.split(",") if isinstance(splits, str) else [1]
            stats = {}
            print(split_codes, playerSplits)
            if len(playerSplits) == len(split_codes):
                for split in playerSplits:
                    stats[split["split"]["description"]] = split["stat"]
            else:
                for split in playerSplits:
                    if split.get("numTeams"):
                        stats[split["split"]["description"]] = split["stat"]
            return {"player_id": player_id, "stats": stats}
        else:
            response = requests.get(f"https://statsapi.mlb.com/api/v1/people/{player_id}/stats?stats=season&season={season}&group={groups}")
            playerSplits = response.json().get("stats", [])[0].get("splits", [])
            if len(playerSplits) == 1:
                return {"stats": playerSplits[0]["stat"]}
            else:
                playerStats = None
                for split in playerSplits:
                    if split["numTeams"]:
                        playerStats = split["stat"]
                        return {"stats": playerStats}
        return {"stats": {}}
    except Exception as e:
        logger.error(f"Error fetching player split stats for {player_id}: {e}")
        return {"player_id": player_id, "stats": []}


@mcp.tool()
async def get_player_recent_gamelog(player_id: int, number_of_games: int = 10) -> dict:
    """
    Fetch recent performance stats for a given player.
    Args:
        player_id (int): The ID of the player.
        number_of_games (int): The number of recent games to fetch (default is 10).
    Returns:
        dict: A dictionary containing the recent performance stats.
    """
    try:
        response = requests.get(f"https://statsapi.mlb.com/api/v1/people/{player_id}/stats?stats=gameLog&season=2025&gameType=R&limit={number_of_games}")
        game_logs = response.json().get("stats", [])[0].get("splits", [])
        recent_performance = game_logs[:number_of_games]
        return {"player_id": player_id, "recent_performance": recent_performance}
    except Exception as e:
        logger.error(f"Error fetching recent performance for player {player_id}: {e}")
        return {"player_id": player_id, "recent_performance": []}


@mcp.tool()
async def get_league_standings(league_id: int, season: int = 2025) -> dict:
    try:
        response = requests.get(f"https://statsapi.mlb.com/api/v1/standings?leagueId={league_id}&season={season}")
        standings = response.json().get("records", [])
        return {"league_id": league_id, "season": season, "standings": standings}
    except Exception as e:
        logger.error(f"Error fetching standings for league {league_id} in season {season}: {e}")
        return {"league_id": league_id, "season": season, "standings": []}


@mcp.tool()
async def get_team_stats(team_id: int, season: int = 2025, groups: str = "hitting,pitching", splits: str = None) -> dict:
    """
    Fetch team stats for a given team and season.
    Args:
        team_id (int): The ID of the team.
        season (int): The season year (default is 2025).
        groups (str): Comma-separated groups of stats to fetch (default is "hitting,pitching").
        splits (str): Optional comma-separated situation codes to apply (default None). If None, no splits are applied.
            Use get_situation_codes to find valid situation codes.
    Returns:
        dict: A dictionary containing the team stats.
    """
    try:
        if splits:
            url = f"https://statsapi.mlb.com/api/v1/teams/{team_id}/stats?season={season}&group={groups}&stats=statSplits&sitCodes={splits}"
        else:
            url = f"https://statsapi.mlb.com/api/v1/teams/{team_id}/stats?season={season}&group={groups}&stats=season"
        response = requests.get(url)

        stats = response.json().get("stats", [])
        return {"team_id": team_id, "season": season, "stats": stats}
    except Exception as e:
        logger.error(f"Error fetching stats for team {team_id} in season {season}: {e}")
        return {"team_id": team_id, "season": season, "stats": []}


@mcp.tool()
async def get_situation_codes(codeType: str) -> dict:
    """
    Fetch situation codes for team, batting, or pitching splits.
    Args:
        codeType (str): One of "team", "batting", or "pitching".
    Returns:
        dict: A dictionary containing the situation codes.
    """
    if codeType not in ["team", "batting", "pitching"]:
        return {"error": "Invalid codeType. Must be one of 'team', 'batting', or 'pitching'."}
    if codeType == "team":
        return {"codes": TEAM_CODES}
    elif codeType == "pitching":
        return {"codes": PITCHING_CODES}
    elif codeType == "batting":
        return {"codes": BATTING_CODES} 


if __name__ == "__main__":
    port = "8001"
    host = "0.0.0.0"
    log_level = "INFO"
    logger.setLevel(log_level)
    try: 
        mcp.run(
            transport="streamable-http",
            host=host,
            port=int(port),
        )
    except KeyboardInterrupt:
        logger.info("Server interrupted by user")
    except Exception as e:
        logger.error(f"Failed to start server: {e}")
        raise


