import json
import yaml
from pathlib import Path
from typing import Dict, List, Optional, Any
from pydantic import BaseModel
from enum import Enum


class DrillPreset(str, Enum):
    LIGHT = "light"
    STANDARD = "standard"
    INTENSIVE = "intensive"
    CUSTOM = "custom"


class DrillPresetConfig(BaseModel):
    preset_name: str
    defect_count_range: tuple[int, int]
    severity_weights: Dict[str, float]
    type_weights: Dict[str, float]
    field_defect_probability: float


PRESETS = {
    DrillPreset.LIGHT: DrillPresetConfig(
        preset_name="轻度演练",
        defect_count_range=(1, 3),
        severity_weights={"critical": 0.1, "major": 0.3, "minor": 0.6},
        type_weights={
            "MISSING_FIELD": 0.3,
            "INCOMPLETE_CONTENT": 0.3,
            "FORMAT_VIOLATION": 0.2,
            "DELAYED_RECORDING": 0.1,
            "DATE_INCONSISTENCY": 0.1
        },
        field_defect_probability=0.3
    ),
    DrillPreset.STANDARD: DrillPresetConfig(
        preset_name="标准演练",
        defect_count_range=(3, 6),
        severity_weights={"critical": 0.2, "major": 0.5, "minor": 0.3},
        type_weights={
            "MISSING_SIGNATURE": 0.15,
            "MISSING_FIELD": 0.2,
            "DATE_INCONSISTENCY": 0.15,
            "TIME_SEQUENCE_ERROR": 0.1,
            "FORMAT_VIOLATION": 0.15,
            "DELAYED_RECORDING": 0.1,
            "INCOMPLETE_CONTENT": 0.15
        },
        field_defect_probability=0.5
    ),
    DrillPreset.INTENSIVE: DrillPresetConfig(
        preset_name="强化演练",
        defect_count_range=(6, 10),
        severity_weights={"critical": 0.4, "major": 0.4, "minor": 0.2},
        type_weights={
            "MISSING_SIGNATURE": 0.2,
            "DATE_INCONSISTENCY": 0.2,
            "TIME_SEQUENCE_ERROR": 0.15,
            "DELAYED_RECORDING": 0.15,
            "MISSING_FIELD": 0.15,
            "INCOMPLETE_CONTENT": 0.15
        },
        field_defect_probability=0.7
    )
}


class DrillConfigManager:
    def __init__(self):
        self.presets = PRESETS
        self.custom_config: Optional[DrillPresetConfig] = None
        self.active_preset: Optional[DrillPreset] = None

    @classmethod
    def from_preset(cls, preset: DrillPreset) -> 'DrillConfigManager':
        manager = cls()
        manager.active_preset = preset
        manager.custom_config = manager.presets.get(preset)
        return manager

    @classmethod
    def from_yaml(cls, yaml_path: str) -> 'DrillConfigManager':
        manager = cls()
        manager.active_preset = DrillPreset.CUSTOM

        with open(yaml_path, 'r', encoding='utf-8') as f:
            data = yaml.safe_load(f)

        manager.custom_config = DrillPresetConfig(**data)
        return manager

    @classmethod
    def from_json(cls, json_path: str) -> 'DrillConfigManager':
        manager = cls()
        manager.active_preset = DrillPreset.CUSTOM

        with open(json_path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        manager.custom_config = DrillPresetConfig(**data)
        return manager

    def get_config(self) -> DrillPresetConfig:
        if self.custom_config:
            return self.custom_config
        return self.presets.get(DrillPreset.STANDARD)

    def get_defect_count(self) -> tuple[int, int]:
        return self.get_config().defect_count_range

    def get_severity_weights(self) -> Dict[str, float]:
        return self.get_config().severity_weights

    def get_type_weights(self) -> Dict[str, float]:
        return self.get_config().type_weights

    def get_field_defect_probability(self) -> float:
        return self.get_config().field_defect_probability