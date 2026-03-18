# OpenGL/C++ Environment Setup Guide

## Document ID: SETUP-OPENGL-001
## Version: 2.1
## Category: Technical Setup Guide

### Overview
Comprehensive setup guide for workshops involving OpenGL graphics programming with C++. This guide covers Windows, macOS, and Linux configurations and documents common failure points.

### Total Setup Time Estimate: 45-60 minutes (first-time setup)

### Hardware Requirements
- **GPU**: Any GPU with OpenGL 3.3+ support (most GPUs from 2010 onward)
- **RAM**: Minimum 4GB, recommended 8GB
- **Disk Space**: ~2GB for full toolchain installation
- **Display**: Monitor capable of at least 1280x720 resolution
- **Power**: Continuous power supply required — C++ compilation is CPU-intensive and drains laptop batteries in ~1.5 hours

### Software Prerequisites

#### Windows Setup
1. **Visual Studio 2022 Community Edition**
   - Download size: ~1.5GB (C++ Desktop Development workload)
   - Installation time: 20-30 minutes on average internet
   - **Critical**: Select "Desktop development with C++" workload during installation
2. **GLFW Library** (windowing): ~5MB download
3. **GLAD** (OpenGL loader): Generated online at https://glad.dav1d.de — requires internet
4. **GLM** (mathematics library): Header-only, ~2MB

#### macOS Setup
1. **Xcode Command Line Tools**: `xcode-select --install` (~2GB)
2. **Homebrew**: Required for dependency management
3. **GLFW**: `brew install glfw` (~10MB)
4. **Note**: macOS supports OpenGL up to 4.1 only. Newer features require Metal or MoltenVK.

#### Linux Setup
1. **Build Essentials**: `sudo apt install build-essential cmake` (~200MB)
2. **OpenGL Development Libraries**: `sudo apt install libgl1-mesa-dev libglfw3-dev` (~50MB)
3. **GLAD**: Same online generator as Windows

### Bandwidth Requirements Summary
| Component | Download Size | Notes |
|-----------|--------------|-------|
| Visual Studio 2022 | 1.5GB | Windows only |
| Xcode CLI Tools | 2GB | macOS only |
| GLFW + GLAD + GLM | ~20MB | All platforms |
| CMake | ~50MB | If not included with IDE |
| **Total (Windows)** | **~1.6GB** | |
| **Total (macOS)** | **~2.1GB** | |
| **Total (Linux)** | **~300MB** | |

### Common Setup Issues
1. **"OpenGL context creation failed"**: Usually means GPU drivers are outdated. Solution: Update GPU drivers before the workshop.
2. **CMake configuration errors**: Often caused by missing GLFW path. Solution: Set `GLFW_DIR` environment variable.
3. **Linker errors on Windows**: Missing library paths. Solution: Ensure Visual Studio project links against `opengl32.lib`, `glfw3.lib`.
4. **macOS deprecation warnings**: Apple deprecated OpenGL in macOS 10.14. Warnings are harmless but can confuse beginners. Suppress with `-DGL_SILENCE_DEPRECATION`.

### Pre-Workshop Preparation Checklist
- [ ] Test compilation of a basic GLFW window creation program on all 3 OS platforms
- [ ] Prepare USB drives with offline installers for Visual Studio, Xcode CLI tools
- [ ] Pre-generate GLAD loader files (in case venue Wi-Fi is unreliable)
- [ ] Verify venue projector supports the resolution needed for code demonstrations
- [ ] Prepare a pre-configured VM image as a last resort for attendees with incompatible hardware

### Recommended Workshop Pacing for Setup
- **If pre-installed**: 15 minutes for verification and troubleshooting
- **If installing fresh**: 45-60 minutes minimum. Consider scheduling setup as a separate pre-workshop session the evening before.
- **Critical Rule**: Never schedule setup and first coding exercise in the same 90-minute block. Setup always overruns.
