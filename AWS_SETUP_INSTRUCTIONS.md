# AWS Console Setup Instructions

This document provides step-by-step instructions for setting up AWS services required for the Twitter Financial Sentiment Analysis application.

## Prerequisites

- An AWS account (create one at https://aws.amazon.com if you don't have one)
- Basic understanding of AWS IAM and services
- The application code running on Replit or your local environment

## Table of Contents

1. [Creating an IAM User](#creating-an-iam-user)
2. [Setting Up AWS Comprehend](#setting-up-aws-comprehend)
3. [Configuring Permissions](#configuring-permissions)
4. [Obtaining Access Keys](#obtaining-access-keys)
5. [Testing the Setup](#testing-the-setup)
6. [Troubleshooting](#troubleshooting)

---

## Creating an IAM User

1. **Sign in to AWS Console**
   - Go to https://console.aws.amazon.com
   - Sign in with your root account or IAM user

2. **Navigate to IAM**
   - In the AWS Console search bar, type "IAM"
   - Click on "IAM" from the results

3. **Create a New User**
   - Click "Users" in the left sidebar
   - Click "Add users" or "Create user"
   - Enter a username (e.g., `sentiment-analysis-app`)
   - Select "Access key - Programmatic access"
   - Click "Next: Permissions"

4. **Set Permissions**
   - Select "Attach policies directly"
   - Search for and select the following policies:
     - `ComprehendFullAccess` (for sentiment analysis)
     - `ComprehendReadOnly` (minimum required)
   - Click "Next: Tags"

5. **Add Tags (Optional)**
   - Add tags if needed for organization
   - Click "Next: Review"

6. **Review and Create**
   - Review the user details
   - Click "Create user"

7. **Save Credentials**
   - **IMPORTANT**: Download the CSV file or copy the Access Key ID and Secret Access Key
   - You will not be able to view the Secret Access Key again
   - Store these credentials securely

---

## Setting Up AWS Comprehend

### Enable AWS Comprehend Service

1. **Navigate to AWS Comprehend**
   - In the AWS Console search bar, type "Comprehend"
   - Click on "Amazon Comprehend" from the results

2. **Check Service Availability**
   - AWS Comprehend is available in specific regions
   - Recommended regions: `us-east-1`, `us-west-2`, `eu-west-1`
   - Make sure your account has access to Comprehend in your selected region

3. **Request Service Quota Increase (if needed)**
   - Go to "Service Quotas" in AWS Console
   - Search for "Comprehend"
   - Request quota increases if you plan to process high volumes

### Understanding AWS Comprehend Pricing

- **Free Tier**: 50,000 units of text (5M characters) per month for 12 months
- **Paid Tier**: $0.0001 per unit (100 characters) for sentiment analysis
- **Example**: Analyzing 1,000 tweets of 280 characters each = ~2,800 units = ~$0.28

---

## Configuring Permissions

### Create a Custom IAM Policy (Recommended for Production)

For better security, create a custom policy with minimum required permissions:

1. **Go to IAM > Policies**
   - Click "Create policy"
   - Click on the "JSON" tab

2. **Add the Following Policy**:

```json
{
    "Version": "2012-10-17",
    "Statement": [
        {
            "Effect": "Allow",
            "Action": [
                "comprehend:DetectSentiment",
                "comprehend:BatchDetectSentiment"
            ],
            "Resource": "*"
        }
    ]
}
```

3. **Name and Create**
   - Name the policy (e.g., `SentimentAnalysisPolicy`)
   - Add a description
   - Click "Create policy"

4. **Attach to User**
   - Go back to your IAM user
   - Click "Add permissions" > "Attach policies directly"
   - Search for your custom policy
   - Attach it to the user

---

## Obtaining Access Keys

### Create Access Keys

1. **Navigate to Your IAM User**
   - Go to IAM > Users
   - Click on your sentiment analysis user

2. **Create Access Key**
   - Click on "Security credentials" tab
   - Scroll down to "Access keys"
   - Click "Create access key"
   - Select "Application running outside AWS"
   - Click "Next"

3. **Download Credentials**
   - Download the CSV file or copy both:
     - **Access Key ID**: Looks like `AKIAXXXXXXXXXXXXXXXX`
     - **Secret Access Key**: Looks like a long random string
   - Click "Done"

### Add Credentials to Replit Secrets

1. **In Replit**
   - Go to your Replit project
   - Click on "Secrets" (lock icon) in the left sidebar
   - Add the following secrets:

   ```
   AWS_ACCESS_KEY_ID = your_access_key_id_here
   AWS_SECRET_ACCESS_KEY = your_secret_access_key_here
   AWS_REGION = us-east-1  (or your preferred region)
   ```

2. **Restart Your Application**
   - The application will automatically detect the new environment variables
   - AWS Comprehend will now be available

---

## Testing the Setup

### Verify AWS Connection

1. **Check Application Logs**
   - Look for messages like: `AWS clients initialized successfully`
   - If you see errors, check the troubleshooting section

2. **Test Sentiment Analysis**
   - Navigate to the dashboard
   - Click on a stock symbol
   - Check if sentiment analysis is working
   - Look for "AWS Status: Connected" indicator

3. **Monitor AWS Console**
   - Go to AWS Comprehend console
   - Check "Metrics" to see API calls
   - Verify that requests are being processed

### Test API Endpoints

You can test the AWS integration using these API endpoints:

```bash
# Get sentiment for a ticker
curl http://your-replit-url/api/sentiment/AAPL

# Check AWS availability
curl http://your-replit-url/api/status
```

---

## Troubleshooting

### Common Issues and Solutions

#### Issue 1: "SubscriptionRequiredException"

**Error**: `The AWS Access Key Id needs a subscription for the service`

**Solution**:
- AWS Comprehend requires you to be subscribed to the service
- Make sure your AWS account is in good standing
- Verify your payment method is added to AWS
- Some regions may not have Comprehend available - try `us-east-1`

#### Issue 2: "InvalidSignatureException"

**Error**: `The request signature we calculated does not match`

**Solution**:
- Check that your Secret Access Key is correct
- Verify there are no extra spaces in your credentials
- Make sure you're using the correct Access Key ID
- Try regenerating new access keys

#### Issue 3: "AccessDeniedException"

**Error**: `User is not authorized to perform: comprehend:DetectSentiment`

**Solution**:
- Verify the IAM policy is attached to your user
- Check that the policy includes `comprehend:DetectSentiment`
- Wait a few minutes for IAM changes to propagate

#### Issue 4: AWS Not Initializing

**Error**: `AWS credentials not configured`

**Solution**:
- Verify secrets are set in Replit:
  - `AWS_ACCESS_KEY_ID`
  - `AWS_SECRET_ACCESS_KEY`
- Restart the application after adding secrets
- Check logs for specific error messages

#### Issue 5: Rate Limiting

**Error**: `ThrottlingException`

**Solution**:
- AWS Comprehend has rate limits (20 requests per second by default)
- Implement caching (already done in this app)
- Request quota increase in Service Quotas
- Add delay between requests if needed

### Checking Logs

To view detailed AWS-related logs:

1. **In the Application**:
   - Check the workflow console logs
   - Look for messages from `aws_utils`
   - Error messages will indicate specific issues

2. **In AWS CloudWatch** (Optional):
   - Navigate to CloudWatch in AWS Console
   - Check Logs for any API errors
   - Set up alarms for failures

---

## Cost Management

### Monitor Your Usage

1. **AWS Cost Explorer**
   - Go to AWS Console > Cost Management > Cost Explorer
   - Filter by service: "Amazon Comprehend"
   - Monitor daily/monthly costs

2. **Set Up Billing Alerts**
   - Go to CloudWatch > Billing > Create Alarm
   - Set threshold (e.g., $5/month)
   - Enter your email for notifications

3. **Estimate Costs**
   - 1 tweet ≈ 280 characters ≈ 3 units
   - 1,000 tweets ≈ 3,000 units ≈ $0.30
   - Free tier covers ~16,600 tweets per month

### Optimization Tips

1. **Use Caching**
   - The app caches sentiment results for 5 minutes
   - Reduces duplicate API calls
   - Saves money and improves speed

2. **Limit Tweet Volume**
   - Adjust `TWEETS_PER_SYMBOL` in configuration
   - Only analyze recent/important tweets
   - Use scheduled batch processing

3. **Regional Selection**
   - Use the closest AWS region to reduce latency
   - Some regions may have lower costs

---

## Security Best Practices

### Protect Your Credentials

1. **Never commit credentials to Git**
   - Use environment variables only
   - Add `.env` files to `.gitignore`

2. **Rotate Access Keys Regularly**
   - Create new keys every 90 days
   - Delete old keys after rotation
   - Update Replit Secrets with new keys

3. **Use IAM Roles (for AWS Deployment)**
   - If deploying to EC2/ECS, use IAM roles instead of access keys
   - Roles are more secure than access keys

4. **Enable MFA**
   - Enable Multi-Factor Authentication on your AWS account
   - Protects against unauthorized access

### Monitoring Access

1. **CloudTrail**
   - Enable AWS CloudTrail to log all API calls
   - Review logs regularly for suspicious activity

2. **IAM Access Advisor**
   - Check when services were last accessed
   - Remove unnecessary permissions

---

## Additional Resources

### AWS Documentation

- [Amazon Comprehend Documentation](https://docs.aws.amazon.com/comprehend/)
- [IAM User Guide](https://docs.aws.amazon.com/IAM/latest/UserGuide/)
- [AWS SDK for Python (Boto3)](https://boto3.amazonaws.com/v1/documentation/api/latest/index.html)

### Helpful Links

- [AWS Free Tier](https://aws.amazon.com/free/)
- [Comprehend Pricing](https://aws.amazon.com/comprehend/pricing/)
- [Service Quotas](https://docs.aws.amazon.com/comprehend/latest/dg/limits.html)

---

## Support

If you encounter issues not covered in this guide:

1. Check AWS Service Health Dashboard
2. Review application logs for specific errors
3. Contact AWS Support (if you have a support plan)
4. Check the AWS Developer Forums

---

**Last Updated**: October 26, 2025
**Version**: 1.0

For questions about this application, please refer to the main README.md file.
