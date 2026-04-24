"""
赛道数据模型
"""
from dataclasses import dataclass, field
from typing import List, Tuple, Dict, Any
import json


@dataclass
class Track:
    id: str = "monza"
    name: str = "蒙扎赛道"
    length_km: float = 5.793
    country: str = "意大利"
    
    centerline: List[Tuple[float, float]] = field(default_factory=list)
    left_boundary: List[Tuple[float, float]] = field(default_factory=list)
    right_boundary: List[Tuple[float, float]] = field(default_factory=list)
    start_line: Tuple[Tuple[float, float], Tuple[float, float]] = field(default_factory=lambda: ((0, 0), (0, 0)))
    
    corner_sectors: List[Dict] = field(default_factory=list)
    straight_sectors: List[Dict] = field(default_factory=list)
    
    base_lap_time: float = 80.0
    
    width: float = 20.0
    
    def get_track_bounds(self) -> Tuple[float, float, float, float]:
        if not self.centerline:
            return (0, 0, 1000, 1000)
        
        xs = [p[0] for p in self.centerline]
        ys = [p[1] for p in self.centerline]
        
        min_x, max_x = min(xs), max(xs)
        min_y, max_y = min(ys), max(ys)
        
        padding = 100
        return (min_x - padding, min_y - padding, max_x + padding, max_y + padding)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'id': self.id,
            'name': self.name,
            'length_km': self.length_km,
            'country': self.country,
            'centerline': self.centerline,
            'left_boundary': self.left_boundary,
            'right_boundary': self.right_boundary,
            'start_line': self.start_line,
            'corner_sectors': self.corner_sectors,
            'straight_sectors': self.straight_sectors,
            'base_lap_time': self.base_lap_time,
            'width': self.width,
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Track':
        return cls(
            id=data.get('id', 'monza'),
            name=data.get('name', '蒙扎赛道'),
            length_km=data.get('length_km', 5.793),
            country=data.get('country', '意大利'),
            centerline=data.get('centerline', []),
            left_boundary=data.get('left_boundary', []),
            right_boundary=data.get('right_boundary', []),
            start_line=data.get('start_line', ((0, 0), (0, 0))),
            corner_sectors=data.get('corner_sectors', []),
            straight_sectors=data.get('straight_sectors', []),
            base_lap_time=data.get('base_lap_time', 80.0),
            width=data.get('width', 20.0),
        )
    
    @classmethod
    def create_default_tracks(cls) -> List['Track']:
        tracks = []
        
        monza = cls(
            id='monza',
            name='蒙扎赛道',
            length_km=5.793,
            country='意大利',
            base_lap_time=78.0,
            width=20.0,
        )
        tracks.append(monza)
        
        silverstone = cls(
            id='silverstone',
            name='银石赛道',
            length_km=5.891,
            country='英国',
            base_lap_time=85.0,
            width=20.0,
        )
        tracks.append(silverstone)
        
        spa = cls(
            id='spa',
            name='斯帕赛道',
            length_km=7.004,
            country='比利时',
            base_lap_time=105.0,
            width=20.0,
        )
        tracks.append(spa)
        
        suzuka = cls(
            id='suzuka',
            name='铃鹿赛道',
            length_km=5.807,
            country='日本',
            base_lap_time=92.0,
            width=20.0,
        )
        tracks.append(suzuka)
        
        monaco = cls(
            id='monaco',
            name='摩纳哥赛道',
            length_km=3.337,
            country='摩纳哥',
            base_lap_time=75.0,
            width=14.0,
        )
        tracks.append(monaco)
        
        return tracks
