import yaml
from datetime import datetime, time
from logging import Logger

class Config(yaml.YAMLObject):
    yaml_loader = yaml.SafeLoader
    yaml_tag = "!Config"

    start_time: dict[str, int] | None
    stop_time: dict[str, int] | None
    cec_enabled: bool
    base_path: str
    locale: str | None

    def post_init(self):
        """Post-init cleanup."""
        if self.cec_enabled is None:
            self.cec_enabled = True
        if self.base_path is None:
            raise ValueError("Config: base_path is missing")
        

    def is_active(self):
        """Checks whether the current time is within the configured start/stop time. If no start or stop time is provided, assumes to be always active."""

        if self.stop_time is None or self.start_time is None:
            return True
        
        now = datetime.now().time()
        startt = time(hour=self.start_time["hour"], minute=self.start_time["minute"])
        endt = time(hour=self.stop_time["hour"], minute=self.stop_time["minute"])
        return startt <= now and now <= endt

def load_config(logger: Logger, path="./config.yaml"):
    """Loads PyFrame configuration from the provided file."""
    config = Config()
    with open(path, encoding="utf8") as stream:
        try:
            config = yaml.safe_load(stream)
        except yaml.YAMLError as exc:
            print(exc)
    config.post_init()

    return config