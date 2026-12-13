output "ec2_public_ip" {
  description = "Public IP address of the EC2 server"
  value       = aws_instance.app_server.public_ip
}

output "ecr_repository_url" {
  description = "URL of the Amazon ECR repository"
  value       = aws_ecr_repository.app_repo.repository_url
}
