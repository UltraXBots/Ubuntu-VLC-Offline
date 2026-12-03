# VLC Offline Setup

A small Windows-installer-style GUI packaged as an AppImage. It installs VLC Media Player on **Ubuntu 24.04 LTS** without requiring an internet connection on the target computer.

## What this project builds

GitHub Actions creates two architecture-specific AppImages:

- `VLC-Offline-Setup-amd64.AppImage` — Intel/AMD 64-bit PCs
- `VLC-Offline-Setup-arm64.AppImage` — ARM 64-bit systems

Each AppImage contains:
- The setup wizard GUI
- VLC and the `.deb` dependencies downloaded for Ubuntu 24.04 and that architecture
- A local APT repository used only during installation

## Build it

1. Create a new, empty GitHub repository.
2. Upload the contents of this project (keep the `.github/workflows` folder).
3. Open **Actions → Build VLC Offline Setup → Run workflow**.
4. Wait for both architecture jobs to finish.
5. Open **Releases** and download the AppImage for the target machine.

The workflow also runs an offline package-install test in a clean Ubuntu 24.04 container before publishing.

## Use it on Ubuntu

1. Download the matching AppImage.
2. Right-click → Properties → Permissions → allow executing as a program (or use the file manager's equivalent).
3. Double-click the AppImage.
4. Click **Install VLC** and approve the system authorization prompt.
5. Wait for completion. No network connection is needed for the installation.

If AppImage launch reports a FUSE issue, try the AppImage's “extract and run” option if your file manager offers it, or install the Ubuntu package `libfuse2t64` while online first.

## Important compatibility notes

- Target OS: **Ubuntu 24.04 LTS**.
- The AMD64 build is for Intel/AMD x86-64 computers.
- The ARM64 build is for 64-bit ARM systems.
- The installer checks Ubuntu version and architecture before installing.
- Installing system software requires administrator authorization (`pkexec` / PolicyKit).
- The AppImage is intentionally self-contained for the VLC packages, but it still uses the target Ubuntu system's package manager and core system libraries.
- The package bundle is built from Ubuntu's repositories. Package sizes can be substantial because VLC has multimedia dependencies; the workflow reports the resulting size.
- This is an initial project template. Always test the generated AppImage on a separate Ubuntu 24.04 machine/VM before relying on it on a primary system.

## Project structure

- `app/installer.py` — setup wizard
- `scripts/install-vlc.sh` — offline installation script
- `scripts/build-appimage.sh` — AppDir and AppImage packaging
- `.github/workflows/build.yml` — AMD64 + ARM64 GitHub Actions build and release

## License

The project scripts are MIT licensed. VLC and all bundled Ubuntu packages retain their respective upstream licenses.
