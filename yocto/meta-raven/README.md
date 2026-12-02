# meta-raven

The raven-lab layer (Yocto 6.0 *wrynose*).

| Path | What |
|---|---|
| `conf/layer.conf` | collection `raven`, priority 10, depends on `core` |
| `recipes-core/images/raven-image.bb` | the lab image: OpenSSH, Python + pyserial, i2c-tools, usbutils, htop |
| `recipes-core/base-files/` | `/etc/motd` with the `raven-lab` banner (the HIL boot test looks for it) |

`raven-image` allows root login without a password, which is fine on the lab bench but not for
anything that leaves it (see the comment in the recipe).
