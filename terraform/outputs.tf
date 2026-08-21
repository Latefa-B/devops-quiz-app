output "cluster_name"   { value = aws_eks_cluster.main.name }
output "ecr_backend_url"   { value = aws_ecr_repository.app["backend"].repository_url }
output "ecr_frontend_url" { value = aws_ecr_repository.app["frontend"].repository_url }
output "aws_account_id" { value = data.aws_caller_identity.current.account_id }
