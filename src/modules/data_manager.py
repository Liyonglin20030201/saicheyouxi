"""
数据持久化模块
使用pickle序列化存储三个持久化集合：
1. 每条赛道的最佳圈速记录及最近五场比赛的历史圈速列表
2. 改装零件库存数量和对应的零件属性数据
3. 车队锦标赛积分榜
"""
import os
import pickle
from typing import Dict, Any, Optional, List

from config.settings import (
    DATA_FILES,
    DEFAULT_PARTS,
    DEFAULT_TEAMS
)
from src.models.track import Track
from src.models.championship import Team, Championship, TrackRecord
from src.models.parts import Part, PartsInventory


class DataManager:
    def __init__(self, data_dir: str = "data"):
        self.data_dir = data_dir
        self._ensure_data_dir()
        
        self.track_records: Dict[str, TrackRecord] = {}
        self.parts_inventory: PartsInventory = PartsInventory()
        self.championship: Championship = Championship()
        
        self._load_all_data()
    
    def _ensure_data_dir(self) -> None:
        if not os.path.exists(self.data_dir):
            os.makedirs(self.data_dir)
    
    def _get_file_path(self, file_name: str) -> str:
        return os.path.join(self.data_dir, file_name)
    
    def _save_pickle(self, data: Any, file_name: str) -> bool:
        try:
            file_path = self._get_file_path(file_name)
            with open(file_path, 'wb') as f:
                pickle.dump(data, f)
            return True
        except Exception as e:
            print(f"保存数据失败: {e}")
            return False
    
    def _load_pickle(self, file_name: str, default_value: Any) -> Any:
        try:
            file_path = self._get_file_path(file_name)
            if os.path.exists(file_path):
                with open(file_path, 'rb') as f:
                    return pickle.load(f)
            return default_value
        except Exception as e:
            print(f"加载数据失败: {e}")
            return default_value
    
    def _load_all_data(self) -> None:
        self._load_track_records()
        self._load_parts_inventory()
        self._load_championship()
    
    def _load_track_records(self) -> None:
        loaded = self._load_pickle(DATA_FILES['track_records'], {})
        
        if loaded:
            self.track_records = {}
            for track_id, data in loaded.items():
                if isinstance(data, dict):
                    self.track_records[track_id] = TrackRecord.from_dict(data)
                else:
                    self.track_records[track_id] = data
    
    def _load_parts_inventory(self) -> None:
        loaded = self._load_pickle(DATA_FILES['parts_inventory'], None)
        
        if loaded:
            if isinstance(loaded, dict):
                self.parts_inventory = PartsInventory.from_dict(loaded)
            else:
                self.parts_inventory = loaded
        else:
            self._create_default_parts()
    
    def _create_default_parts(self) -> None:
        for part_data in DEFAULT_PARTS:
            part = Part(
                id=part_data['id'],
                name=part_data['name'],
                part_type=part_data['type'],
                hp_bonus=part_data.get('hp_bonus', 0.0),
                ratio_bonus=part_data.get('ratio_bonus', 0.0),
                handling_bonus=part_data.get('handling_bonus', 0.0),
                downforce_bonus=part_data.get('downforce_bonus', 0.0),
                brake_bonus=part_data.get('brake_bonus', 0.0),
                durability=part_data['durability'],
                max_durability=part_data['max_durability'],
                quantity=1
            )
            self.parts_inventory.add_part(part)
    
    def _load_championship(self) -> None:
        loaded = self._load_pickle(DATA_FILES['championship'], None)
        
        if loaded:
            if isinstance(loaded, dict):
                self.championship = Championship.from_dict(loaded)
            else:
                self.championship = loaded
        else:
            self._create_default_championship()
    
    def _create_default_championship(self) -> None:
        for team_data in DEFAULT_TEAMS:
            team = Team(
                id=team_data['id'],
                name=team_data['name'],
                points=team_data['points'],
                wins=team_data['wins']
            )
            self.championship.add_team(team)
    
    def save_all_data(self) -> bool:
        success = True
        
        if not self._save_track_records():
            success = False
        
        if not self._save_parts_inventory():
            success = False
        
        if not self._save_championship():
            success = False
        
        return success
    
    def _save_track_records(self) -> bool:
        records_dict = {k: v.to_dict() for k, v in self.track_records.items()}
        return self._save_pickle(records_dict, DATA_FILES['track_records'])
    
    def _save_parts_inventory(self) -> bool:
        return self._save_pickle(self.parts_inventory.to_dict(), DATA_FILES['parts_inventory'])
    
    def _save_championship(self) -> bool:
        return self._save_pickle(self.championship.to_dict(), DATA_FILES['championship'])
    
    def get_track_record(self, track_id: str) -> Optional[TrackRecord]:
        return self.track_records.get(track_id)
    
    def get_or_create_track_record(self, track: Track) -> TrackRecord:
        track_id = track.id
        if track_id not in self.track_records:
            self.track_records[track_id] = TrackRecord(
                track_id=track_id,
                track_name=track.name
            )
        return self.track_records[track_id]
    
    def add_lap_record(self, track: Track, lap_time: float, driver_name: str = "") -> None:
        record = self.get_or_create_track_record(track)
        record.add_lap_time(lap_time, driver_name)
    
    def get_best_lap(self, track_id: str) -> float:
        record = self.get_track_record(track_id)
        if record:
            return record.best_lap_time
        return float('inf')
    
    def get_part(self, part_id: str) -> Optional[Part]:
        return self.parts_inventory.get_part(part_id)
    
    def add_part(self, part: Part) -> None:
        self.parts_inventory.add_part(part)
    
    def get_parts_by_type(self, part_type: str) -> List[Part]:
        return self.parts_inventory.get_parts_by_type(part_type)
    
    def get_championship_standings(self) -> List[Team]:
        return self.championship.get_standings()
    
    def get_team(self, team_id: int) -> Optional[Team]:
        return self.championship.teams.get(team_id)
    
    def update_championship_results(self, round_num: int, results: List[Any]) -> None:
        self.championship.record_round_result(round_num, results)
    
    def reset_championship(self) -> None:
        self.championship = Championship()
        self._create_default_championship()
    
    def reset_track_records(self) -> None:
        self.track_records = {}
    
    def reset_parts_inventory(self) -> None:
        self.parts_inventory = PartsInventory()
        self._create_default_parts()
    
    def reset_all_data(self) -> None:
        self.reset_track_records()
        self.reset_parts_inventory()
        self.reset_championship()
        self.save_all_data()
