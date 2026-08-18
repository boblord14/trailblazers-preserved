# First environment built and deployed under TrailCount ownership.
#
# The name matters: `test_run = startswith(deploy_env, "test")`, which switches
# off `use_domain`. That means no CloudFront alias, no API Gateway custom
# domains, no ACM certificate and no DNS records — the stack serves from the
# default *.cloudfront.net name and touches nothing in Squarespace.
#
# `enable_CA_resources` is false here too (the env is neither "trailblazers" nor
# "prod", and fire_up_CA stays at its default of false), so there is no VPC,
# no interface endpoints, no t3.small step-ca instance and no ECR repository.
# Those are the whole cost story; without them this environment is a few dollars
# a month.
deploy_env = "testv2"

# Required unconditionally by cognito.tf for the user-pool email configuration,
# even when no custom domain is in play.
ses_identity_arn = "arn:aws:ses:us-east-1:650244845886:identity/auth.trailcount.io"

# Deliberately left at their defaults:
#   acm_certificate_arn   - unused, every custom domain is gated on use_domain
#   user_passwords        - unused, test_run seeds the built-in test password
#   fire_up_CA = false    - no certificate authority in this environment
#   authorization_enabled - true, keep the API authorizer in place
