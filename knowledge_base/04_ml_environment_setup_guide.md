# Machine Learning Environment Setup Guide

## Document ID: SETUP-ML-001
## Version: 3.0
## Category: Technical Setup Guide

### Overview
Setup guide for Python-based machine learning workshops. Covers Anaconda/Miniconda environments, Jupyter Notebooks, and common ML library installations.

### Total Setup Time Estimate: 30-45 minutes

### Hardware Requirements
- **CPU**: Any modern multi-core processor (2015+)
- **RAM**: Minimum 8GB (16GB recommended for deep learning modules)
- **Disk Space**: ~5GB for Anaconda + common ML libraries
- **GPU**: Optional — only needed for deep learning workshops (NVIDIA CUDA-compatible)
- **Power**: Recommended — model training is CPU-intensive

### Software Stack

#### Option A: Anaconda (Recommended for Workshops)
- **Download Size**: ~800MB
- **Includes**: Python 3.x, Jupyter Notebook, numpy, pandas, scikit-learn, matplotlib
- **Advantage**: Single installer, minimal troubleshooting
- **Installation Time**: 10-15 minutes

#### Option B: Miniconda + Manual Installation
- **Download Size**: ~80MB (base installer)
- **Additional Downloads**: ~400MB for common ML packages
- **Advantage**: Smaller base install, more control
- **Disadvantage**: More steps, more can go wrong

#### Option C: Google Colab (Cloud Fallback)
- **Download Size**: None (browser-based)
- **Requirements**: Google account, stable internet connection
- **Bandwidth**: Requires ~2Mbps sustained per user for responsive experience
- **Advantage**: Zero local setup, pre-installed libraries
- **Disadvantage**: Requires internet throughout the workshop

### Required Python Libraries
```
numpy>=1.24.0          # ~30MB
pandas>=2.0.0          # ~40MB
scikit-learn>=1.3.0    # ~30MB
matplotlib>=3.7.0      # ~50MB
seaborn>=0.12.0        # ~5MB
jupyter>=1.0.0         # ~100MB
```
**Total pip install size**: ~500MB including dependencies

### Deep Learning Extension (Optional)
```
tensorflow>=2.15.0     # ~600MB (CPU) / ~2GB (GPU)
torch>=2.1.0           # ~800MB (CPU) / ~2.5GB (GPU)
```
**Warning**: Deep learning frameworks require significant bandwidth. For workshops with >20 attendees, pre-installation is mandatory unless venue has >100Mbps bandwidth.

### Bandwidth Requirements by Scenario
| Scenario | Per-Attendee Bandwidth | 30-Attendee Total |
|----------|----------------------|-------------------|
| Anaconda fresh install | 800MB one-time | 24GB burst |
| pip install ML basics | 500MB one-time | 15GB burst |
| Google Colab session | 2Mbps sustained | 60Mbps sustained |
| Deep learning packages | 2GB one-time | 60GB burst |

### Common Setup Issues
1. **Python version conflicts**: Multiple Python installations cause path issues. Solution: Use Anaconda environments to isolate.
2. **pip install timeout**: Large packages timeout on slow connections. Solution: Use `--timeout 300` flag or install from local wheel files.
3. **Jupyter kernel not found**: Environment not registered as Jupyter kernel. Solution: `python -m ipykernel install --user --name=workshop`
4. **Permission errors on macOS**: System Python conflicts. Solution: Always use Anaconda Python, never system Python.
5. **Windows PATH issues**: Python/pip not found after install. Solution: Ensure "Add to PATH" is checked during installation.

### Pre-Workshop Preparation Checklist
- [ ] Create a conda environment YAML file with all required packages
- [ ] Test environment creation from YAML on Windows, macOS, and Linux
- [ ] Prepare USB drives with Anaconda installers + cached packages
- [ ] Set up a test Jupyter notebook that imports all required libraries
- [ ] Prepare Google Colab fallback notebook with all code pre-loaded
- [ ] Test Colab access from venue network (some corporate venues block Google services)

### Workshop Pacing Recommendations
- **Pre-installed environment**: 15 minutes for verification
- **Anaconda fresh install**: 30-45 minutes (schedule as first block)
- **Troubleshooting buffer**: Always reserve 15 additional minutes beyond the estimate
- **Fallback trigger**: If >30% of attendees have issues after 30 minutes, switch to Google Colab
