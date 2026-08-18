variable "deploy_env" {
  type = string
  default = "local"
}

locals {
  local_run = var.deploy_env == "local"
  test_run = startswith(var.deploy_env, "test")
  prod_run = var.deploy_env == "prod"
  # These were conditional on local_run because HCP Terraform Cloud uploads only
  # the terraform/ directory, so CI had to copy lambdas/, the react app and
  # sample_data/ into it first. With state in S3 and Terraform running against a
  # full checkout, the repo's real layout works everywhere and the copy step is
  # gone.
  react_app_directory = "../swen-project-react-app"
  lambda_code_directory = "../lambdas"
  test_directory = "../tests"
  sample_data_directory = "../sample_data"
}

variable "user_passwords" {
  type = string
  default = ""
}

locals {
  password = local.test_run ? "testPassword123!" : var.user_passwords # Sometimes google tells you your password has been found if it sucks, this avoids that issue when testing
  users = {
    root_admin = { email = "root_admin@gmail.com", password = local.password, groups=["root_admin", "admin", "trail_manager", "user"] }
    admin = { email = "admin@gmail.com", password = local.password, groups=["admin", "trail_manager", "user"] }
    trail_manager = { email = "trail_manager@gmail.com", password = local.password, groups=["trail_manager", "user"] }
    user = { email = "user@gmail.com", password = local.password, groups=["user"] }
  }
}

locals {
  use_domain = !local.local_run && !local.test_run
  domain = "trailcount.io"
  cloudfront_sub_domain = "${var.deploy_env}"
  public_api_sub_domain = "public-api-${var.deploy_env}"
  registration_api_sub_domain = "registration-api-${var.deploy_env}"
  device_api_sub_domain = "device-api-${var.deploy_env}"
  verification_email = local.local_run ? var.local_user_email : "TrailCount@auth.${local.domain}"
}

// Will get populated from github actions and stored in the repo, not populated in a local run
variable "acm_certificate_arn" {
  type        = string
  default     = "arn:"
  description = "Domain certificate arn"
}

// Will get populated from github actions and stored in the repo, should be overriden for a local run too
variable "ses_identity_arn" {
  type        = string
  default     = "arn:"
  description = "SES identity arn"
}

variable "local_user_email" {
  type = string
  default = "email@g.rit.edu"
}

variable "bucket_name" {
  type    = string
  default = "trailcount-bucket"
}

# Set to false to disable auth
variable "authorization_enabled" {
  type = bool
  default = true
}

locals {
  gateway_method_authorization = var.authorization_enabled ? "CUSTOM" : "NONE"
  gateway_authorizer_type = var.authorization_enabled ? "TOKEN" : "NONE"
}

resource "random_integer" "random_suffix" {
  min = 10000000
  max = 99999999
}

variable "step_ca_version" {
  type    = string
  default = "0.30.2"
}

variable "fire_up_CA" {
  description = "Activate to build the full certificate authority, including the EC2 and the VPC endpoints to access it. EXPENSIVE, should not be on for non demo/prod environments with the exception of running tests."
  type = bool
  default = false
}

locals {
  enable_CA_resources = contains(["trailblazers", "prod"], var.deploy_env) || var.fire_up_CA
}

locals {
  allow_test_expiration = !local.prod_run
}