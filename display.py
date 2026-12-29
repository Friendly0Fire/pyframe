""""Utilities for controlling the display output."""

import subprocess
from logging import Logger

from config import Config

_cec_module_available = False
try:
    import cec
    _cec_module_available = True
except ImportError:
    _cec_module_available = False

class Display:
    """Encapsulates display management."""

    _cec_available: bool
    _is_on: bool | None
    _logger: Logger

    def __init__(self, config: Config, logger: Logger):
        self._is_on = None
        self._cec_available = False
        self._logger = logger
        if _cec_module_available and config.cec_enabled:
            try:
                cec.init()
                self._cec_available = True
            except Exception as ex:
                self._logger.error("Could not initialize CEC: %s", ex)
                self._cec_available = False
                
        self.disable_auto_off()

    def is_cec_available(self):
        """Returns whether HDMI CEC is available for the display."""
        return self._cec_available

    def is_on(self):
        """Returns the last cached state of the display."""
        return self._is_on

    def disable_auto_off(self):
        """Disables DPMS and screen blanking."""
        if subprocess.call("xset dpms 0 0 0", shell=True) == 0:
            self._logger.info("Disabled screen blanking.")
        else:
            self._logger.info("Failed to disable screen blanking.")

    def set_state(self, new_state: bool):
        """Turns the display on or off as needed."""
        
        cec_on = None
        if self._cec_available:
            try:
                tv = cec.Device(0)

                cec_on = tv.is_on()

                if new_state:
                    if cec_on is not True:
                        self._logger.info("Powering TV on")
                        tv.power_on()
                        cec_on = True
                else:
                    if self._is_on is not False:
                        self._logger.info("Powering TV off")
                        tv.standby()
                        cec_on = False
            except Exception as ex:
                self._logger.error("Exception in CEC TV handling: %s", ex)
        else:
            cec_on = True # Pretend TV is on if CEC is not available

        dpms_on = None
        if new_state is True:
            if subprocess.call("xset dpms force on", shell=True) == 0:
                dpms_on = True
        else:
            if subprocess.call("xset dpms force off", shell=True) == 0:
                dpms_on = False

        if cec_on is not None and dpms_on is not None:
            self._is_on = cec_on and dpms_on
        else:
            self._is_on = None

        return self._is_on
