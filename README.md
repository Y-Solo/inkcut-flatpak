# InkCut Flatpak — personal repository, auto-updated from PyPI

This repository packages InkCut (GPL-3.0, https://github.com/inkcut/inkcut)
as a Flatpak and publishes it as a personal Flatpak repository on GitHub Pages.

## Why this repository exists

InkCut has no official Flatpak and no automatic update channel for Flatpak
users. The user wanted a clean, user-level Flatpak with automatic updates
handled by Bluefin's `uupd` (`flatpak update --user`), to drive two USB
cutters from the same machine:

- **Graphtec FC2250-60** (USB printer interface, GP-GL protocol);
- **Silhouette Cameo 3** (USB).

A GitHub Actions workflow checks the latest InkCut release on PyPI once a day,
updates the pinned version in `flatpak/python3-inkcut.yaml`, rebuilds the
Flatpak, signs the repository with a dedicated GPG key and deploys it to GitHub
Pages.

This repository is not affiliated with InkCut and is not published on
Flathub.

## Trust chain

| Item | Who controls it / what is verified |
|---|---|
| Application code | `inkcut-<version>-py3-none-any.whl` downloaded from PyPI (`files.pythonhosted.org`), URL and SHA-256 pinned in `flatpak/python3-inkcut.yaml`. |
| Python dependencies | Pinned wheels/sdists with SHA-256 in `flatpak/python3-inkcut.yaml`, `python3-build-deps.yaml` and `python3-pyqt6.yaml`, generated with Flatpak's `flatpak-pip-generator` against the `org.gnome.Sdk//51` runtime. |
| Packaging | Files in `flatpak/` built by GitHub Actions on GitHub runners. |
| Updates | `scripts/update-manifest.py` reads the PyPI JSON API and updates the InkCut wheel pin, version and metainfo release. |
| Repository signature | Dedicated GPG key; private key only in GitHub Actions secrets (`GPG_PRIVATE_KEY`, `GPG_KEY_ID`); public key in `inkcut.flatpakrepo`. |
| Hosting | GitHub Pages. |

Limits: trust rests on the official `inkcut/inkcut` PyPI/GitHub project and on
PyPI, GitHub and the GitHub account owning this repository. Dependency
versions are updated manually (only the InkCut wheel is bumped automatically);
if a future InkCut release adds a new dependency, the build fails and the
dependency manifest must be regenerated.

## Flatpak permissions

- **USB access**: `--device=all` is required to drive the cutters (Graphtec
  FC2250-60 and Silhouette Cameo 3) over `/dev/usb/lp*` / USB.
- **Files**: common user folders (Documents, Downloads, Pictures, Music,
  Videos, Desktop, Public, Templates) and `/run/media` (USB stick).
- **Network**: not granted.
- Wayland/X11, IPC, and GPU access are provided as needed by the runtime.

On the host, the user must be allowed to access the USB cutter (group `lp`
and/or a udev rule for the device).

## Install

```bash
flatpak remote-add --user --if-not-exists inkcut \
  https://y-solo.github.io/inkcut-flatpak/inkcut.flatpakrepo
flatpak install --user inkcut io.github.inkcut.InkCut
```

Automatic updates are handled by `uupd` (`flatpak update --user`). Manual
update:

```bash
flatpak update --user io.github.inkcut.InkCut
```

## Using the cutters

- **Graphtec FC2250-60**: choose a Graphtec/GP-GL device profile in InkCut,
  connection USB/Printer, set the cutting width and force.
- **Silhouette Cameo 3**: choose the Silhouette/Cameo GP-GL profile, USB.
- Always run a low-force test cut on scrap first.
