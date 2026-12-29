""""Utilities for controlling the display output."""
import subprocess
import logging
from config import Config

logger = logging.getLogger()

_cec_module_available = False
try:
    import cec
    _cec_module_available = True
except ImportError:
    _cec_module_available = False

class _Display:
    _config: Config
    _cec_available: bool
    _use_rest: bool
    
    _is_on: bool | None

    def __init__(self, config: Config):
        self.disable_auto_off()
        self._is_on = None
        self._config = config
        _cec_available = False
        if _cec_module_available:
            try:
                cec.init()
                _cec_available = True
            except Exception as ex:
                logger.error("Could not initialize CEC: %s", ex)
                _cec_available = False

        self._use_rest = config.restEndpoint and "turn_on" in config.restEndpoint and "turn_off" in config.restEndpoint

    def is_cec_available(self):
        """Returns whether HDMI CEC is available for the display."""
        return self._cec_available

    def is_on(self):
        """Returns the last cached state of the display."""
        return self._is_on

    def disable_auto_off(self):
        """Disables DPMS and screen blanking."""
        subprocess.call("xset s on -dpms")

    def turn_off(self):
        """Turns display off."""
        if subprocess.call("xset dpms force off") == 0:
            self._is_on = False

    def turn_on(self):
        """Turns display on."""
        if subprocess.call("xset dpms force on") == 0:
            self._is_on = True

    def set_state(self, new_state: bool):
        """Turns the display on or off as needed."""
        if self._cec_available:
            try:
                tv = cec.Device(0)

                self._is_on = tv.is_on()

                if new_state:
                    if self._is_on is not True:
                        logger.info("Powering TV on")
                        tv.power_on()
                        self._is_on = True
                else:
                    if displayOn is not False:
                        logger.info("Powering TV off")
                        tv.standby()
                        self._is_on = False
            except Exception as ex:
                logger.error("Exception in CEC TV handling: %s", ex)
                self._is_on = None  # Keep in indeterminate state, we'll check again on the next refresh
        elif self._use_rest:
            try:
                # Occasionally retest state if checking is available
                if "check" in config.restEndpoint and random.randint(1, 4) == 1:
                    displayOn = call_rest("check")

                if displayOn is None and "check" in config.restEndpoint:
                    displayOn = call_rest("check")

                if shouldBeOn and displayOn is not True:
                    if call_rest("turn_on"):
                        displayOn = True
                elif not shouldBeOn and displayOn is not False:
                    if call_rest("turn_off"):
                        displayOn = False
            except Exception as exreq:
                print("Exception in REST API TV handling:", exreq)
                displayOn = None  # Keep in indeterminate state, we'll check again on the next refresh
        else:
            if shouldBeOn and displayOn is not True:
                os.system("xset dpms force on")
                displayOn = True
            elif not shouldBeOn and displayOn is not False:
                os.system("xset dpms force off")
                displayOn = False

        return displayOn


display = _Display()
