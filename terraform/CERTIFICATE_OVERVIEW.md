# CloudFront and API Gateway Deployment Guide

This guide explains how to configure and deploy the Trail Count application using AWS CloudFront (CDN) and API Gateway for production use. This will go over obtaining a certificate for the trailcount domain in AWS Certificate Manager, and configuring the domain registrar to use the custom domain.

## Overview

The infrastructure supports the follwing:

   - CloudFront CDN distribution
   - Private S3 bucket (accessed only via CloudFront)
   - Custom domain for cloud runs
   - HTTPS/SSL support
   - Geographic restrictions (US/CA only)
   - Optimized caching

## Prerequisites

Before deploying with CloudFront and API Gateway, ensure you have:

1. **AWS Account** with appropriate permissions
2. **Domain Name** (if using custom domain)

## Variables Configuration

Variables are defined in [variables.tf](variables.tf), these can be overridden to adjust when and where the site is being hosted, but should be handled automatically. By default the custom domain will be used for every environment other than `local` and `test`.

### Required Variable to Set For Custom Domain (Handled By Github Actions)

This certificate can be created in [Step 1: Obtain SSL Certificate](#step-1-obtain-ssl-certificate-if-using-custom-domain) if it doesn't already exist
```hcl
# ACM Certificate ARN (must be in us-east-1 region)
# Get this from AWS Certificate Manager console
acm_certificate_arn = "arn:aws:acm:us-east-1:123456789012:certificate/12345678-1234-1234-1234-123456789012"
```

### Locals Automatically Set

```hcl
  # Wheter or not to use a custom domain
  use_domain = !local.local_run && !local.test_run
  # The Root Domain
  domain = "trailcount.io"
  # The Cloudfront Sub Domain To Prefix The Domain With
  cloudfront_sub_domain = "${var.deploy_env}"
  # The API Gateway Sub Domains To Prefix The Domain With
  public_api_sub_domain = "public-api-${var.deploy_env}"
  registration_api_sub_domain = "registration-api-${var.deploy_env}"
  device_api_sub_domain = "device-api-${var.deploy_env}"
```

### Optional Variables

```hcl
# Bucket name (only used if use_domain is false)
bucket_name = "trailcount-bucket"
```

### Default User Account Information

The following information **should** be changed and can be found in `variables.tf` under the `users` `local`:
```hcl
  root_admin = { username = "root_admin", password = "password", email = "root_admin@gmail.com" }
  admin = { username = "admin", password = "password", email = "admin@gmail.com" }
  trail_manager = { username = "trail_manager", password = "password", email = "trail_manager@gmail.com" }
  user = { username = "user", password = "password",  email = "user@gmail.com" }
```

## Step-by-Step Deployment

### Step 1: Obtain SSL Certificate (if using custom domain)

1. Go to AWS Certificate Manager (ACM) in the **us-east-1** region
2. Request a public certificate
    1. Enter your domain name with a wildcard subdomain so we only need one certificate that coveres everything (`*.trailcount.io`)
    2. Leave Disable Export
    3. Choose DNS validation
    4. Leave `RSA 2048` Key alogrith
    5. Create the certificate
3. Complete validation (add DNS records to your domain)
    1.  Open the domain registrar (In our case squarespace)
    2. Navigate to DNS -> DNS Settings
    3. Repeat the following steps for each domain (If you didn't use a wildcard, otherwise just do them once)
       1. Add a record under `Custom records`
       2. Enter in type: `CNAME`
       3. Enter in name: **CNAME name** from the AWS certificate **(omitting the domain name, ie. `.trailcount.io.`)**
       4. Priority will be `-` and TTL can be left at `4 hrs`
       5. Enter in alias data: **CNAME value** from AWS certificate
       6. Click save, and leave these DNS on squarespace even after the certificate is validated (works for certificate renewal)
4. Wait for AWS to Issue the certificate, this should take ~5 minutes
5. Copy the `Amazon Resource Name (ARN)` from the aws console of the created certificate
6. Go to the repository and navigate to Settings -> Secrets and variables -> Actions -> Variables
7. Update the `DOMAIN_CERTIFICATE_ARN` variable to the new ARN

**Important:** CloudFront requires certificates to be in the **us-east-1** region, even if your other resources are in different regions.

### Step 2: Configure Variables

Outlined above, but should work automatically. Ensure the repository has the correct certificate arn.

### Step 3: Push Code to Environment Branch

This will automatically trigger the github action to apply your changes

### Step 4: Configure DNS (if using custom domain)

After `terraform apply` completes:

1. Get the terraform apply output and look for `website_url`, `public_api_domain`, `device_api_domain`, `registration_api_domain`

2. For every output, add your domain url to the domain registrar (In our case squarespace)
 -  Navigate to DNS -> DNS Settings
 - Add a record under `Custom records`
 - Enter in type: `CNAME`
 - Enter in name: The local value for the specific record (eg. `cloudfront_sub_domain`, `public_api_sub_domain`, `device_api_sub_domain`, `registration_api_sub_domain`)
   - **Note: This is the value of the local, not the characters itself, so for cloudfront_sub_domain it may be "_tst_" rather than "_cloudfront_sub_domain_"**
 - Priority will be `-` and TTL can be left at `4 hrs`
 - Enter in alias data: The output for the specific record from the apply (eg. `website_url`, `public_api_domain_name`, `device_api_domain_name`, `registration_api_domain_name`)
   - **Note: This is the value of the output, not the characters itself, so for website_url it may be "_d1nh34ynss96u1.cloudfront.net_" rather than "_website_url_"**
 - Wait for DNS propagation (Allegedly can take up to 48 hours, usually much faster (~2 minutes))
 - If DNS propagation isn't happening (The custom domain doesn't work), Ensure that you only have the **subdomain** input for squarespace, ommitting the full domain (ie. do "_tst_" instead of "_tst.trailcount.io_")

## Configuration Options

### CloudFront Settings

The CloudFront distribution is configured with:

- **Price Class**: `PriceClass_100` (US and EU edge locations only)
- **Geographic Restrictions**: Whitelist for US and CA only
- **Caching**:
  - Default: 1 hour TTL
  - `/content/immutable/*`: 1 year TTL (for static assets)
  - `/content/*`: 1 hour TTL
- **Error Handling**: 403 errors redirect to `/index.html` (for React Router)
- **HTTPS**: Always redirects HTTP to HTTPS
- **IPv6**: Enabled

## Important Notes

### Certificate Requirements

- **Must be in us-east-1 region** for CloudFront
- Can be requested in ACM or imported
- Must be validated before use
- Supports wildcard certificates (e.g., `*.example.com`)

### DNS Propagation

- DNS changes can take 24-48 hours to propagate globally, usually happens much faster (~2 minutes)
- Usually propagates within a few hours
- Use `dig` or `nslookup` to check propagation status

### CloudFront Deployment Time

- CloudFront distribution creation takes 15-20 minutes
- Updates to CloudFront can take 15-20 minutes to deploy
- Use `terraform apply` and wait for completion

### S3 Bucket Security

- S3 bucket is **private** (not publicly accessible)
- Only CloudFront can access the bucket via Origin Access Control
- This is the recommended production setup

### Cost Considerations

- **CloudFront**: Pay for data transfer and requests
- **ACM**: Free for public certificates
- **S3**: Standard storage and request costs
- **domain registrar**: Cost varies depending on used manager

## Troubleshooting

### CloudFront Distribution Not Accessible

1. Verify CloudFront distribution status in AWS Console
2. Wait 15-20 minutes after creation for full deployment
3. Check CloudFront logs for errors

### Custom Domain Not Working

1. Verify `acm_certificate_arn` is set
2. Check that certificate is in **us-east-1** region
3. Verify certificate is validated in ACM
4. Check custom domain cnames are configured at domain registrar
5. Wait for DNS propagation (use `dig your-domain.com` to check)

### SSL Certificate Issues

1. Ensure certificate is in **us-east-1** region
2. Verify certificate is validated and active
3. Check certificate covers your domain (e.g., `trailblazers-tst.adirondackwilderness.com`)
4. For wildcard certificates, ensure format is `*.adirondackwilderness.com`

### Cloudfront Site Not Updating After Changes Applied

Cloudfront caches the information from the bucket so that it doesn't need to query the bucket every time. When this happens you need to create an invalidation in the distribution to tell cloudfront to look at the bucket again.

To do this in the AWS Console (web application):
1. Navigate to the specific cloudfront distribution
2. Go to the invalidations tab and click _Create invalidation_
3. Set the path to /* and click _Create invalidation_

To do this in the command line:
If you are logged into the account with the distribution run the following command:

```aws cloudfront create-invalidation --distribution-id <DISTRIBUTION_ID> --paths "/*"```

If you are not logged into the account with the distribution, create a profile that is logged into the account and run:

```aws cloudfront create-invalidation --distribution-id <DISTRIBUTION_ID> --paths "/*" --profile <PROFILE_NAME>```

## Security Best Practices

1. **Always use CloudFront in production**
2. **Keep S3 bucket private** when using CloudFront
3. **Use custom domain with SSL** for production
4. **Enable geographic restrictions** (already configured for US/CA)
5. **Monitor CloudFront access logs** for security analysis
6. **Regularly update SSL certificates** before expiration