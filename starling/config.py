from pathlib import Path
import yaml


class Config:
    def __init__(self, config_path: str | Path):
        with open(config_path, "r") as f:
            config = yaml.safe_load(f) or {}

        # General settings
        self.output_dir = Path(config.get("output_dir", "."))
        self.output_dir.mkdir(parents=True, exist_ok=True)

        # Camera settings
        self.camera = config.get("camera", {})
        self.controls = self.camera.get("controls", {})
        self.filetype = self.camera.get("filetype", "jpg")
        self.stream = self.camera.get("stream", "main")

    @classmethod
    def from_default(cls):
        return cls(Path(__file__).parent / "config" / "default.yaml")