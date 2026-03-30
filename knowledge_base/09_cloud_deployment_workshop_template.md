# Cloud Deployment Workshop Syllabus Template

## Document ID: SYLLABUS-CLOUD-001
## Version: 1.4
## Category: Syllabus Template

### Overview
Template for a hands-on workshop covering cloud deployment fundamentals using AWS, GCP, or Azure. Designed for developers with basic coding experience who are new to cloud platforms.

### Recommended Duration: 6-7 hours (full day, including breaks)

### Target Audience
- Developers with experience building web applications locally
- Students interested in DevOps and cloud computing
- Recommended prerequisite: Comfortable with command line, basic networking concepts (HTTP, DNS, ports)

### Module Breakdown

#### Module 1: Cloud Fundamentals and Account Setup (75 minutes)
- **Objectives**: Understand cloud computing concepts, set up cloud accounts
- **Content**: IaaS/PaaS/SaaS overview, regions and availability zones, cloud console navigation, CLI tool installation
- **Critical Preparation**: Cloud accounts MUST be created before the workshop. Account creation involves credit card entry and email verification — never attempt during workshop time.
- **Bandwidth**: Cloud CLI tools (~100MB download)
- **Pre-Event Task**: Send attendees account creation instructions 1 week before workshop with step-by-step screenshots

#### Module 2: Virtual Machines and SSH (60 minutes)
- **Objectives**: Launch a VM instance, connect via SSH
- **Content**: Instance types, SSH key generation, security groups/firewall rules, connecting to running instances
- **Port Requirement**: SSH (port 22) must be accessible from venue network
- **Venue Check**: Verify venue network does not block port 22 (common in universities and corporate networks)
- **Fallback**: Use browser-based cloud shell if SSH is blocked

#### Module 3: Break (15 minutes)

#### Module 4: Containerization and Registry (75 minutes)
- **Objectives**: Build a Docker image, push to cloud container registry
- **Content**: Writing Dockerfiles, building images, tagging, pushing to ECR/GCR/ACR
- **Dependency**: Requires Docker installed locally (see SETUP-DOCKER-001)
- **Bandwidth**: Pushing images requires ~100-500MB upload per attendee depending on image size
- **Alternative**: Use cloud-based build services (Cloud Build, CodeBuild) to avoid local Docker requirement

#### Module 5: Lunch (45 minutes)

#### Module 6: Application Deployment (90 minutes)
- **Objectives**: Deploy a containerized application to the cloud
- **Content**: Managed services (ECS, Cloud Run, App Service), environment variables, logging, health checks
- **Hands-on**: Deploy a sample web application and verify it's publicly accessible
- **Cost Warning**: Running cloud resources incurs costs. Use free tier eligible instances. Remind attendees to shut down resources after workshop.
- **Bandwidth**: Sustained internet required for deployment commands and verification

#### Module 7: Infrastructure as Code Preview (45 minutes)
- **Objectives**: Introduction to infrastructure as code concepts
- **Content**: Brief overview of Terraform or CloudFormation, declarative vs imperative infrastructure
- **Scope**: This is a preview only — full IaC is a separate workshop
- **Hands-on**: Deploy a simple resource using a provided template

#### Module 8: Cleanup and Wrap-Up (30 minutes)
- **Objectives**: Ensure all cloud resources are terminated, recap learning
- **Content**: Resource cleanup walkthrough, cost monitoring setup, next steps for continued learning
- **CRITICAL**: Walk through resource deletion step-by-step. Attendees who forget to terminate resources will incur charges. Have organizers verify cleanup for each attendee before they leave.

### Pacing Guidelines
- **Account Setup**: Must be completed pre-workshop — do NOT allocate workshop time for this
- **Network Dependency**: Every module after Module 1 requires internet. Have a contingency plan for network outages.
- **Cost Awareness**: Mention cost implications at the start and remind at every hands-on section
- **Cleanup Time**: Never skip or rush the cleanup module — this prevents unexpected cloud bills

### Special Requirements
- **Cloud Credits**: Arrange cloud credits or free tier eligibility for all attendees
- **Instructor Cloud Account**: Separate instructor account for demos (never use personal production account)
- **Backup Demos**: Pre-record key deployment demos in case of network issues
