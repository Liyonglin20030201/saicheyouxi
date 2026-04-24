"""
改装零件数据模型
"""
from dataclasses import dataclass, field
from typing import Dict, Any, List


@dataclass
class Part:
    id: str = ""
    name: str = ""
    part_type: str = ""
    
    durability: float = 100.0
    max_durability: float = 100.0
    
    hp_bonus: float = 0.0
    ratio_bonus: float = 0.0
    handling_bonus: float = 0.0
    downforce_bonus: float = 0.0
    brake_bonus: float = 0.0
    
    quantity: int = 1
    
    def get_effectiveness(self) -> float:
        return self.durability / self.max_durability
    
    def use(self, wear_amount: float = 1.0) -> float:
        self.durability = max(0, self.durability - wear_amount)
        return self.durability
    
    def repair(self) -> None:
        self.durability = self.max_durability
    
    def is_broken(self) -> bool:
        return self.durability <= 0
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'id': self.id,
            'name': self.name,
            'part_type': self.part_type,
            'durability': self.durability,
            'max_durability': self.max_durability,
            'hp_bonus': self.hp_bonus,
            'ratio_bonus': self.ratio_bonus,
            'handling_bonus': self.handling_bonus,
            'downforce_bonus': self.downforce_bonus,
            'brake_bonus': self.brake_bonus,
            'quantity': self.quantity,
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Part':
        return cls(
            id=data.get('id', ''),
            name=data.get('name', ''),
            part_type=data.get('part_type', ''),
            durability=data.get('durability', 100.0),
            max_durability=data.get('max_durability', 100.0),
            hp_bonus=data.get('hp_bonus', 0.0),
            ratio_bonus=data.get('ratio_bonus', 0.0),
            handling_bonus=data.get('handling_bonus', 0.0),
            downforce_bonus=data.get('downforce_bonus', 0.0),
            brake_bonus=data.get('brake_bonus', 0.0),
            quantity=data.get('quantity', 1),
        )


@dataclass
class PartsInventory:
    parts: Dict[str, Part] = field(default_factory=dict)
    
    def add_part(self, part: Part) -> None:
        if part.id in self.parts:
            self.parts[part.id].quantity += part.quantity
        else:
            self.parts[part.id] = part
    
    def get_part(self, part_id: str) -> Part:
        return self.parts.get(part_id)
    
    def get_parts_by_type(self, part_type: str) -> List[Part]:
        return [p for p in self.parts.values() if p.part_type == part_type]
    
    def remove_part(self, part_id: str, quantity: int = 1) -> bool:
        if part_id not in self.parts:
            return False
        
        part = self.parts[part_id]
        if part.quantity >= quantity:
            part.quantity -= quantity
            if part.quantity <= 0:
                del self.parts[part_id]
            return True
        return False
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'parts': {k: v.to_dict() for k, v in self.parts.items()}
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'PartsInventory':
        inv = cls()
        parts_data = data.get('parts', {})
        for k, v in parts_data.items():
            inv.parts[k] = Part.from_dict(v)
        return inv
