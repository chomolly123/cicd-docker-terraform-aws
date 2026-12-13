# 🚀 Automated CI/CD Pipeline to AWS (Terraform, Docker & GitHub Actions)

An end-to-end DevOps project demonstrating **Infrastructure as Code (IaC)**, **containerization**, and **zero-touch Continuous Integration & Continuous Deployment (CI/CD)** on AWS. Every push to the `main` branch automatically builds a new Docker image, pushes it to a private **Amazon ECR** registry, and deploys the updated container live to an **AWS EC2** instance.

---

## 📋 Table of Contents
- [Architecture Overview](#architecture-overview)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Prerequisites](#prerequisites)
- [Step-by-Step Setup & Deployment](#step-by-step-setup--deployment)
- [Testing Zero-Touch Auto-Deployment](#testing-zero-touch-auto-deployment)
- [Troubleshooting & Key Lessons Learned](#troubleshooting--key-lessons-learned)
- [Cleanup](#cleanup)

---

## 🏗️ Architecture Overview

```text
+-------------------+       git push (main)       +--------------------------+

|  Developer Local  | --------------------------> |     GitHub Repository    |
|  (VS Code / Git)  |                             |  (.github/workflows/...) |
+-------------------+                             +------------+-------------+
                                                               |
                                           1. Build & Tag Docker Image (SHA)
                                           2. Authenticate & Push Image
                                                               |
                                                               v
+-------------------+   4. Pull Image & Restart   +--------------------------+

|   AWS EC2 Server  | <-------------------------- |   Amazon ECR Registry    |
|  (Amazon Linux +  |      Container via SSH      |   (Private Docker Repo)  |
|   Docker Engine)  |                             +--------------------------+
+---------+---------+
          |
          v
  Live Web App (Port 80)
  http://<EC2-PUBLIC-IP>
```

### How It Works
1. **Application Layer (`app/`):** A Python **Flask** web application served by **Gunicorn** inside a lightweight `python:3.11-slim` Docker container. It exposes `/` (displaying the active Git commit version) and `/health` endpoints.
2. **Infrastructure Layer (`terraform/`):** Provisions an **Amazon ECR** private container registry (with image scanning enabled), an **IAM Role & Instance Profile** granting least-privilege read access to ECR, a **Security Group** opening ports `22` (SSH) and `80` (HTTP), and an **Amazon Linux 2023 (`t3.micro`) EC2** server pre-configured with Docker via `user_data`.
3. **CI/CD Automation (`.github/workflows/deploy.yml`):** Every `git push` to `main` triggers a GitHub Actions workflow that authenticates with AWS, builds the Docker image tagged with `${{ github.sha }}`, pushes it to ECR, and connects to EC2 over SSH to pull and run the new container.

---

## 🛠️ Tech Stack
* **Cloud Provider:** Amazon Web Services (EC2, ECR, IAM, VPC Security Groups)
* **Infrastructure as Code:** Terraform (`>= 1.5.0`)
* **Containerization:** Docker
* **CI/CD:** GitHub Actions
* **Application:** Python 3.11, Flask, Gunicorn

---

## 📁 Project Structure
```text
cicd-docker-terraform-aws/
├── .github/
│   └── workflows/
│       └── deploy.yml        # GitHub Actions CI/CD build & deploy pipeline
├── app/
│   ├── app.py                # Flask web app with dynamic APP_VERSION display
│   ├── Dockerfile            # Lightweight Python 3.11 container image definition
│   └── requirements.txt      # Flask and Gunicorn dependencies
├── terraform/
│   ├── providers.tf          # AWS provider and version constraints
│   ├── variables.tf          # Configurable region, project name, and key pair
│   ├── ecr.tf                # Private Amazon ECR repository with scan-on-push
│   ├── iam.tf                # EC2 IAM role & AmazonEC2ContainerRegistryReadOnly policy
│   ├── ec2.tf                # Security group & t3.micro EC2 instance with Docker setup
│   └── outputs.tf            # Outputs EC2 Public IP and ECR Repository URL
├── .gitignore                # Excludes state files, .pem keys, and local caches
└── README.md                 # Project documentation
```

---

## ✅ Prerequisites
Before deploying this project, ensure you have:
* **AWS Account** with an IAM user configured locally via `aws configure`.
* **EC2 Key Pair** created in your target AWS region (`us-east-1` by default) with the `.pem` file saved locally.
* **Terraform** and **Git** installed on your local machine.
* **GitHub Account** to host the repository and run GitHub Actions.

---

## 🚀 Step-by-Step Setup & Deployment

### 1. Clone the Repository
```bash
git clone https://github.com
cd cicd-docker-terraform-aws
```

### 2. Provision AWS Infrastructure with Terraform
Navigate to the `terraform/` directory and deploy the ECR registry, IAM profile, Security Group, and EC2 instance:
```bash
cd terraform
terraform init
terraform plan
terraform apply -auto-approve
```
Copy the **`ec2_public_ip`** printed in the Terraform outputs once deployment completes.

### 3. Configure GitHub Repository Secrets
In your GitHub repository, navigate to **Settings -> Secrets and variables -> Actions -> New repository secret** and add these **four individual secrets**:

| Secret Name | Value Description |
| :--- | :--- |
| `AWS_ACCESS_KEY_ID` | Your AWS IAM user's Access Key ID (`AKIA...`) |
| `AWS_SECRET_ACCESS_KEY` | Your AWS IAM user's Secret Access Key |
| `EC2_HOST` | The `ec2_public_ip` output from `terraform apply` (no leading/trailing spaces) |
| `EC2_SSH_KEY` | Full contents of your matching `.pem` private key file (including `BEGIN` and `END` lines) |

### 4. Deploy via Git Push
Push any commit to the `main` branch to trigger the CI/CD pipeline:
```bash
cd ..
git add .
git commit -m "Deploy containerized Flask app"
git push origin main
```
Monitor the workflow under the **Actions** tab in GitHub. Once all steps succeed, visit `http://<EC2_PUBLIC_IP>` in your browser.

---

## 🔄 Testing Zero-Touch Auto-Deployment
1. Edit the heading text inside `app/app.py`.
2. Commit and push the update:
   ```bash
   git add app/app.py
   git commit -m "Update application banner"
   git push origin main
   ```
3. Watch GitHub Actions automatically build the new image, push it to ECR, and replace the running container on EC2.
4. Refresh `http://<EC2_PUBLIC_IP>` to see your updated heading and new commit hash live.

---

## 💡 Troubleshooting & Key Lessons Learned
* **Individual GitHub Secrets vs. Combined Blocks:** Each secret (`AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `EC2_HOST`, `EC2_SSH_KEY`) must be stored separately with zero leading/trailing whitespace—extra spaces in `EC2_HOST` cause SSH port-parsing errors (`dial tcp: address tcp/ <IP>: unknown port`).
* **Matching EC2 Key Pairs After Recreation:** If an EC2 key pair is deleted and recreated in AWS with the same name, existing EC2 instances retain the old public key. Running `terraform apply -replace="aws_instance.app_server"` cleanly provisions a fresh instance bound to the updated key pair.
* **IAM Instance Profiles Over Hardcoded Keys:** Attaching `AmazonEC2ContainerRegistryReadOnly` to the EC2 instance via an IAM Instance Profile lets the server pull private images from ECR without storing permanent AWS credentials on disk.

---

## 🧹 Cleanup
To tear down all AWS resources created by this project and prevent ongoing charges:
```bash
cd terraform
terraform destroy -auto-approve
```
