# PyFrame: A simple photo frame made in Python

PyFrame is a simple Python-based photo frame which loads pictures from a Samba share and displays them with smart title generation. In addition, if the connected monitor is HDMI-CEC compliant, it will automatically be turned off at night and back on during the day.

## Installation

Install prerequisites:
```shell
sudo apt -y install python3 python3-pip python3-venv cifs-utils freeglut3-dev cec-utils libcec-dev
```

Install python packages from `requirements.txt`. A virtual environment is recommended, e.g.,
```shell
python3 -m venv .venv
source .venv/bin/activate
pip3 install -r requirements.txt
```

### Handling pictures location

By default, PyFrame expects the photos to be stored on a remote file server and mounted to `/mnt/photos`. If the files are stored locally, you can simply edit your configuration to point to the correct location.

As an example, to automatically mount a SMB share to `/mnt/photos` on boot, you can run:
```
sudo su -c "echo '<your file share here> /mnt/photos    cifs    ro,noexec,noserverino,user=nobody,guest 0 0' >> /etc/fstab"
```
making sure your file share uses forward slashes `/`, e.g. a share at `\\server\photos` would be entered as `//server/photos`.

### Autologin with non-root X server and no display manager

PyFrame is primarily designed for "kiosk"-style usages where it may be useful to automatically start it on boot. To do so in the simplest way possible, you may use the provided `x11-autologin.service.example` and `xinitrc.example` files.

First, copy `x11-autologin.service.example` to `/etc/systemd/system/x11-autologin.service` and open it. Replace the string `!!username!!` with the username you want to login with on launch. Then, enable the service via `systemctl enable x11-autologin.service`.

Then, copy `xinitrc.example` to `~/.xinitrc` (with `~` being the autologin user's home directory). You may need to edit `.xinitrc` to update the path to PyFrame's `init.sh` file.

If a VNC server is desired, install `x11vnc` and generate a password using `x11vnc -usepw` while logged in as the autologin user. Then, uncomment the appropriate line in `.xinitrc`. The VNC server will share the physical display used by PyFrame, making it easy to check that the output is displayed properly.