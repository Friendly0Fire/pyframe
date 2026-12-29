import yaml

class Config(yaml.YAMLObject):
    yaml_loader = yaml.SafeLoader
    yaml_tag = u'!Config'

    def __init__(self, restEndpoint = None, startTime = {}, stopTime = {}, cecEnabled = False, basePath = None, pathSeparator = None, locale = ""):
        print("Loading config...")
        self.restEndpoint = restEndpoint if restEndpoint is not None else {}
        self.startTime = startTime
        self.stopTime = stopTime
        self.cecEnabled = cecEnabled or False
        self.basePath = basePath if basePath is not None else "/mnt/photos"
        self.pathSeparator = pathSeparator if pathSeparator is not None else "/"
        self.locale = locale

def load_config(path="./config.yml"):
    """Loads PyFrame configuration from the provided file."""
    config = Config()
    with open(path, encoding="utf8") as stream:
        try:
            config = yaml.safe_load(stream)
        except yaml.YAMLError as exc:
            print(exc)

    return config