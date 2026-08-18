terraform {
  required_version = ">= 1.10.0"

  # State lives in Craig's own bucket, not the Trailblazers HCP Terraform Cloud
  # organisation the student team used. Uses the S3-native lockfile (Terraform
  # 1.10+) rather than a DynamoDB lock table, matching the remexplore stack.
  #
  # Workspace -> key mapping is handled by `-backend-config="key=..."` at init
  # time so a single backend block serves every environment.
  backend "s3" {
    bucket       = "tc-tfstate-650244845886"
    key          = "env/v2/terraform.tfstate"
    region       = "us-east-1"
    encrypt      = true
    use_lockfile = true
  }
}
