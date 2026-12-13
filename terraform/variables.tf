variable "aws_region" {
  description = "AWS region"
  type        = string
  default     = "us-east-1"
}

variable "project_name" {
  description = "Project prefix"
  type        = string
  default     = "cicd-flask-app"
}

variable "key_name" {
  description = "Name of your existing AWS EC2 Key Pair"
  type        = string
  default     = "nextwork-keypair"
}
