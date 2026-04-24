"""
锦标赛积分榜数据模型
"""
from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional
from datetime import datetime

from config.settings import POINTS_SYSTEM


@dataclass
class Team:
    id: int = 0
    name: str = ""
    points: int = 0
    wins: int = 0
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'id': self.id,
            'name': self.name,
            'points': self.points,
            'wins': self.wins,
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Team':
        return cls(
            id=data.get('id', 0),
            name=data.get('name', ''),
            points=data.get('points', 0),
            wins=data.get('wins', 0),
        )


@dataclass
class RaceResult:
    position: int = 0
    driver_name: str = ""
    team_id: int = 0
    team_name: str = ""
    total_time: float = 0.0
    best_lap: float = 0.0
    laps_completed: int = 0
    points_earned: int = 0
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'position': self.position,
            'driver_name': self.driver_name,
            'team_id': self.team_id,
            'team_name': self.team_name,
            'total_time': self.total_time,
            'best_lap': self.best_lap,
            'laps_completed': self.laps_completed,
            'points_earned': self.points_earned,
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'RaceResult':
        return cls(
            position=data.get('position', 0),
            driver_name=data.get('driver_name', ''),
            team_id=data.get('team_id', 0),
            team_name=data.get('team_name', ''),
            total_time=data.get('total_time', 0.0),
            best_lap=data.get('best_lap', 0.0),
            laps_completed=data.get('laps_completed', 0),
            points_earned=data.get('points_earned', 0),
        )


@dataclass
class TrackRecord:
    track_id: str = ""
    track_name: str = ""
    best_lap_time: float = float('inf')
    best_lap_driver: str = ""
    best_lap_date: Optional[str] = None
    
    recent_laps: List[float] = field(default_factory=list)
    max_recent_laps: int = 5
    
    def add_lap_time(self, lap_time: float, driver_name: str = "") -> None:
        if lap_time < self.best_lap_time:
            self.best_lap_time = lap_time
            self.best_lap_driver = driver_name
            self.best_lap_date = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        self.recent_laps.append(lap_time)
        if len(self.recent_laps) > self.max_recent_laps:
            self.recent_laps.pop(0)
    
    def get_average_recent_lap(self) -> float:
        if not self.recent_laps:
            return 0.0
        return sum(self.recent_laps) / len(self.recent_laps)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'track_id': self.track_id,
            'track_name': self.track_name,
            'best_lap_time': self.best_lap_time,
            'best_lap_driver': self.best_lap_driver,
            'best_lap_date': self.best_lap_date,
            'recent_laps': self.recent_laps,
            'max_recent_laps': self.max_recent_laps,
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'TrackRecord':
        return cls(
            track_id=data.get('track_id', ''),
            track_name=data.get('track_name', ''),
            best_lap_time=data.get('best_lap_time', float('inf')),
            best_lap_driver=data.get('best_lap_driver', ''),
            best_lap_date=data.get('best_lap_date'),
            recent_laps=data.get('recent_laps', []),
            max_recent_laps=data.get('max_recent_laps', 5),
        )


@dataclass
class Championship:
    teams: Dict[int, Team] = field(default_factory=dict)
    current_round: int = 0
    total_rounds: int = 5
    round_results: Dict[int, List[RaceResult]] = field(default_factory=dict)
    
    def add_team(self, team: Team) -> None:
        self.teams[team.id] = team
    
    def get_standings(self) -> List[Team]:
        return sorted(self.teams.values(), key=lambda t: (-t.points, -t.wins))
    
    def record_round_result(self, round_num: int, results: List[RaceResult]) -> None:
        self.round_results[round_num] = results
        
        for result in results:
            if result.team_id in self.teams:
                self.teams[result.team_id].points += result.points_earned
                if result.position == 1:
                    self.teams[result.team_id].wins += 1
    
    def get_points_for_position(self, position: int) -> int:
        if position <= len(POINTS_SYSTEM):
            return POINTS_SYSTEM[position - 1]
        return 0
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'teams': {k: v.to_dict() for k, v in self.teams.items()},
            'current_round': self.current_round,
            'total_rounds': self.total_rounds,
            'round_results': {k: [r.to_dict() for r in v] for k, v in self.round_results.items()},
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Championship':
        ch = cls()
        teams_data = data.get('teams', {})
        for k, v in teams_data.items():
            ch.teams[int(k)] = Team.from_dict(v)
        
        ch.current_round = data.get('current_round', 0)
        ch.total_rounds = data.get('total_rounds', 5)
        
        results_data = data.get('round_results', {})
        for k, v in results_data.items():
            ch.round_results[int(k)] = [RaceResult.from_dict(r) for r in v]
        
        return ch
