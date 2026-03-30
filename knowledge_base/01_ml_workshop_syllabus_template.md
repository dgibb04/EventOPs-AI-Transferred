# Machine Learning Workshop Syllabus Template

## Document ID: SYLLABUS-ML-001
## Version: 2.1
## Category: Syllabus Template

### Overview
This template provides a proven structure for delivering a full-day Introduction to Machine Learning workshop for beginners to intermediate learners. It has been validated across 15+ workshops with audiences of 20-50 attendees.

### Recommended Duration: 6-8 hours (including breaks)

### Target Audience
- Beginners with basic Python knowledge
- Students or professionals looking to understand ML fundamentals
- Recommended prerequisite: Comfortable with Python syntax, basic data structures

### Module Breakdown

#### Module 1: Introduction and Environment Setup (60-90 minutes)
- **Objectives**: Ensure all participants have a working development environment
- **Content**: Overview of ML landscape, setting up Jupyter Notebooks, verifying library installations (scikit-learn, pandas, numpy, matplotlib)
- **Setup Time Warning**: Allow at minimum 30 minutes for environment troubleshooting. Historically, 20-30% of attendees encounter installation issues.
- **Bandwidth Note**: Initial `pip install` of ML libraries requires approximately 500MB of downloads per machine. For venues with limited bandwidth, pre-load packages onto USB drives.

#### Module 2: Data Exploration and Preprocessing (60 minutes)
- **Objectives**: Understand data loading, cleaning, and basic EDA
- **Content**: Loading CSV datasets, handling missing values, feature scaling, train/test splits
- **Dataset Size**: Use datasets under 50MB to avoid memory issues on standard laptops
- **Hands-on Ratio**: 60% hands-on, 40% lecture

#### Module 3: Supervised Learning - Classification (75 minutes)
- **Objectives**: Build and evaluate a classification model
- **Content**: Decision trees, random forests, model evaluation metrics (accuracy, precision, recall)
- **Prerequisite**: Module 2 must be completed first — students need preprocessed data
- **Complexity Note**: Limit to 2 algorithms maximum to avoid cognitive overload

#### Module 4: Lunch Break (45-60 minutes)
- **Scheduling Note**: Always schedule lunch after the first hands-on coding block. Attendees need a mental break after intensive coding.

#### Module 5: Supervised Learning - Regression (60 minutes)
- **Objectives**: Understand regression problems and build a linear regression model
- **Content**: Linear regression, polynomial regression, R-squared evaluation
- **Dependency**: Can reference Module 3 concepts but should be self-contained enough for late arrivals

#### Module 6: Model Deployment Preview (45 minutes)
- **Objectives**: Show how a trained model can be saved and served
- **Content**: Model serialization with joblib, brief Flask API demo
- **Bandwidth Note**: Flask installation requires ~100MB. Consider pre-installing.
- **Scope Warning**: This is a preview only — full deployment is a separate workshop topic

#### Module 7: Wrap-Up and Q&A (30 minutes)
- **Objectives**: Consolidate learning, provide resources for continued study
- **Content**: Summary of key concepts, recommended next steps, feedback collection

### Pacing Guidelines
- **Rule of Thumb**: For every 30 minutes of lecture, include 20 minutes of hands-on exercises
- **Buffer Time**: Add 15% buffer to each module for questions and troubleshooting
- **Maximum Consecutive Coding**: Do not exceed 90 minutes of continuous coding without a break
- **Break Frequency**: Minimum 10-minute break every 90 minutes

### Common Pitfalls
1. Underestimating setup time — always assume at least 30% of attendees will have issues
2. Trying to cover too many algorithms — depth over breadth
3. Not having offline fallbacks for package installations
4. Skipping the lunch break to "catch up" — this degrades afternoon performance significantly
