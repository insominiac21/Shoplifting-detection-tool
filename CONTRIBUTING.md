# Contributing to Shoplifting Detection System

Thank you for your interest in contributing! This document provides guidelines for contributing to the project.

## Code of Conduct

- Be respectful and inclusive
- Focus on constructive feedback
- Welcome diverse perspectives
- Help others learn and improve

## How to Contribute

### 1. Report Bugs

Before creating a bug report, check the issue list to avoid duplicates.

**Include:**
- Clear title and description
- Python version and OS
- Steps to reproduce
- Expected vs actual behavior
- Error messages and logs
- Hardware specs (if relevant)

**Example:**
```
Title: USB Camera Detection Fails on Port 1

Description:
Camera works on index 0, but script only checks up to index 10
Expected: Script finds camera on any port
Actual: Camera not detected when on index > 10
```

### 2. Suggest Enhancements

**Include:**
- Clear description of feature
- Use case and motivation
- Possible implementation approach
- Any relevant research or references

### 3. Submit Pull Requests

**Before starting:**
1. Fork the repository
2. Create a feature branch: `git checkout -b feature/your-feature`
3. Make changes
4. Test thoroughly
5. Commit with clear messages
6. Push to your fork
7. Open Pull Request

**PR Guidelines:**
- Link related issues
- Describe changes clearly
- Include test cases if applicable
- Update documentation
- Follow code style guidelines

## Development Setup

```bash
# Clone your fork
git clone https://github.com/your-username/Shoplifting-Detection-using-yolov8.git
cd Shoplifting-Detection-using-yolov8

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install in development mode
pip install -r requirements.txt

# Start developing!
```

## Code Style

### Python

Follow PEP 8 style guide:

```python
# Good
def process_frame(frame, confidence_threshold=0.8):
    """
    Process video frame for shoplifting detection.
    
    Args:
        frame: Input video frame
        confidence_threshold: Minimum confidence for detection
        
    Returns:
        Processed frame with bounding boxes
    """
    # Clear variable names
    detected_objects = model.predict(frame)
    
    # Comments for complex logic
    for obj in detected_objects:
        if obj.confidence >= confidence_threshold:
            draw_bounding_box(frame, obj)
    
    return frame

# Avoid
def proc(f,t=0.8):
    # unclear variable names
    d = m.predict(f)
    for x in d:
        if x.conf >= t: draw_box(f, x)
    return f
```

### Naming Conventions

- Variables: `snake_case` (e.g., `frame_count`)
- Classes: `PascalCase` (e.g., `ShopliftingDetector`)
- Constants: `UPPER_SNAKE_CASE` (e.g., `CONFIDENCE_THRESHOLD`)
- Private methods: `_leading_underscore` (e.g., `_initialize_model`)

### Documentation

```python
def analyze_detection(predictions, duration_threshold=0.5):
    """
    Analyze model predictions and filter by duration.
    
    Args:
        predictions (list): List of detection predictions
        duration_threshold (float): Minimum duration in seconds
        
    Returns:
        dict: Filtered detections with metadata
        
    Raises:
        ValueError: If duration_threshold is negative
        
    Example:
        >>> predictions = model.predict(frame)
        >>> result = analyze_detection(predictions, 1.0)
        >>> print(result['shoplifting_events'])
    """
```

## Areas for Contribution

### High Priority

1. **Performance Optimization**
   - GPU acceleration improvements
   - Model inference optimization
   - Frame processing pipeline efficiency

2. **Robustness**
   - Better error handling
   - Camera connection resilience
   - Network streaming stability

3. **Testing**
   - Unit tests for core functions
   - Integration tests for detection pipeline
   - Test cases for edge cases

### Medium Priority

1. **Features**
   - Alternative detection models
   - Multi-camera support
   - Cloud integration
   - Mobile app for monitoring

2. **Documentation**
   - API documentation
   - Video tutorials
   - Deployment guides

3. **Deployment**
   - Docker containerization
   - Kubernetes manifests
   - Cloud deployment templates

### Lower Priority

1. **UI/UX Improvements**
   - Enhanced web dashboard
   - Mobile responsive design
   - Advanced analytics visualizations

2. **Research**
   - Custom dataset collection
   - Model fine-tuning
   - Behavior analysis improvements

## Testing

### Running Tests

```bash
# If tests exist
python -m pytest tests/

# Or for individual test file
python -m pytest tests/test_detection.py -v
```

### Writing Tests

```python
# tests/test_detection.py
import unittest
from shoplifting_detection import ShopliftingDetector

class TestShopliftingDetector(unittest.TestCase):
    def setUp(self):
        self.detector = ShopliftingDetector()
    
    def test_model_initialization(self):
        self.assertIsNotNone(self.detector.model)
    
    def test_prediction_output_shape(self):
        # Test with sample frame
        result = self.detector.predict(sample_frame)
        self.assertIsNotNone(result)
```

## Commit Messages

Write clear, concise commit messages:

```bash
# Good
git commit -m "Add duration-based filtering to reduce false positives"
git commit -m "Fix GPU memory leak in model inference"
git commit -m "Improve web dashboard responsiveness"

# Avoid
git commit -m "Fixed stuff"
git commit -m "Updates"
git commit -m "WIP"
```

### Format

```
<type>(<scope>): <subject>

<body>

<footer>
```

Types: `feat`, `fix`, `docs`, `style`, `refactor`, `perf`, `test`, `chore`

Example:
```
feat(detection): add duration-based event filtering

Implement minimum duration threshold to prevent false positives.
Yellow box shows monitoring status, red box shows confirmed detection.

Fixes #42
```

## Documentation Updates

When adding features, update:

1. **README.md** - High-level overview
2. **SETUP.md** - Installation/configuration
3. **Code comments** - Implementation details
4. **Docstrings** - Function/class documentation

## Performance Benchmarking

Before submitting performance-related PRs:

```python
import time
import numpy as np

def benchmark_detection():
    times = []
    for i in range(100):
        start = time.time()
        # Code to benchmark
        elapsed = time.time() - start
        times.append(elapsed)
    
    print(f"Average: {np.mean(times):.4f}s")
    print(f"Median: {np.median(times):.4f}s")
    print(f"Std Dev: {np.std(times):.4f}s")
```

## Review Process

1. Automated tests run on PR
2. Code review by maintainers
3. Feedback and discussion
4. Modifications if needed
5. Approval and merge

## Reporting Security Issues

Do NOT open public issues for security vulnerabilities.

Instead, email: security@project-email.com

Include:
- Description of vulnerability
- Steps to reproduce
- Impact assessment
- Suggested fix (if available)

## Questions?

- Check [README.md](README.md) and [SETUP.md](SETUP.md)
- Search existing issues
- Open a discussion issue
- Contact maintainers

---

Thank you for contributing to improve shoplifting detection technology!

**Last Updated**: January 2025
