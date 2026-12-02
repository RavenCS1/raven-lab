SUMMARY = "raven-lab image: small, SSH-reachable, with tools for poking at hardware"
LICENSE = "MIT"

inherit core-image

IMAGE_FEATURES += "ssh-server-openssh"

# Lab convenience only: root login without a password on the serial console and SSH.
# Remove these three before the image leaves the lab network.
IMAGE_FEATURES += "allow-empty-password empty-root-password allow-root-login"

IMAGE_INSTALL += " \
    python3 \
    python3-pyserial \
    i2c-tools \
    usbutils \
    htop \
"

IMAGE_ROOTFS_EXTRA_SPACE = "524288"
