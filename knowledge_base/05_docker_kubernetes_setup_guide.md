# Docker and Kubernetes Workshop Setup Guide

## Document ID: SETUP-DOCKER-001
## Version: 1.5
## Category: Technical Setup Guide

### Overview
Environment setup guide for workshops covering containerization with Docker and orchestration with Kubernetes. Includes local development setup and common troubleshooting procedures.

### Total Setup Time Estimate: 45-75 minutes

### Hardware Requirements
- **CPU**: 64-bit processor with virtualization support (Intel VT-x or AMD-V)
- **RAM**: Minimum 8GB (16GB strongly recommended for Kubernetes)
- **Disk Space**: ~5GB for Docker Desktop, ~3GB additional for images
- **OS**: Windows 10/11 Pro/Enterprise (for Hyper-V), macOS 12+, or Linux
- **Important**: Windows Home Edition requires WSL2 backend — additional 10-15 min setup
- **Power**: Continuous power required — Docker and K8s are resource-intensive

### Software Prerequisites

#### Docker Desktop
- **Download Size**: ~500MB (Windows/macOS), ~200MB (Linux packages)
- **Post-Install Pulls**: Base images (alpine ~5MB, ubuntu ~30MB, node ~350MB, python ~400MB)
- **Installation Time**: 15-20 minutes including restart
- **Verification**: `docker run hello-world` should complete without errors

#### Kubernetes (Minikube)
- **Download Size**: ~80MB for minikube binary
- **Additional**: kubectl CLI ~50MB
- **First Start**: `minikube start` downloads ~500MB of Kubernetes components
- **Memory Allocation**: Minikube requires minimum 2GB RAM allocation (4GB recommended)
- **Verification**: `kubectl get nodes` should show one Ready node

#### Alternative: kind (Kubernetes in Docker)
- **Download Size**: ~10MB binary
- **Advantage**: Faster startup, lower resource overhead than Minikube
- **Disadvantage**: Less feature-complete for advanced topics

### Bandwidth Requirements
| Component | Download Size | Notes |
|-----------|--------------|-------|
| Docker Desktop | 500MB | One-time install |
| Base Docker images | 500MB-1GB | Depends on workshop content |
| Minikube + kubectl | 130MB | One-time install |
| K8s components | 500MB | First minikube start |
| **Total** | **~2GB** | Per attendee |

### Common Setup Issues
1. **Virtualization disabled in BIOS**: Docker won't start. Solution: Enter BIOS and enable Intel VT-x/AMD-V.
2. **Hyper-V conflicts on Windows**: VirtualBox and Hyper-V cannot coexist. Solution: Use WSL2 backend.
3. **Docker daemon not running**: Common after installation. Solution: Start Docker Desktop application and wait 30-60 seconds.
4. **Insufficient disk space**: Docker images accumulate quickly. Solution: Run `docker system prune` before workshop.
5. **Port conflicts**: Common ports (80, 8080, 3000) already in use. Solution: Map to alternative ports in docker-compose.

### Pre-Workshop Preparation Checklist
- [ ] Verify BIOS virtualization is enabled on all lab machines
- [ ] Pre-install Docker Desktop and verify with hello-world
- [ ] Pre-pull all required Docker images to avoid bandwidth issues during workshop
- [ ] Test minikube start/stop cycle on venue hardware
- [ ] Prepare offline Docker image tarballs (`docker save`) on USB drives
- [ ] Verify venue network allows Docker Hub access (some corporate firewalls block it)

### Workshop Pacing Recommendations
- **Pre-installed Docker**: 15 minutes for verification
- **Fresh Docker install**: 30-45 minutes (must account for restarts)
- **Adding Kubernetes**: Additional 20-30 minutes
- **Critical**: Schedule Docker setup as a completely separate block from first coding exercise
- **Break rule**: Take a break between setup and first hands-on exercise — setup is mentally draining
