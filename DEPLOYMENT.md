# Deployment Guide: Kids Activity Finder

This guide walks through deploying both the backend (AWS Lambda + API Gateway) and frontend (S3 + CloudFront).

## Prerequisites

1. **AWS Account** — with appropriate permissions
2. **AWS CLI** — installed and configured with credentials
3. **Node.js** — v16+ (for building React)
4. **Python** — 3.9+ (for backend)
5. **Serverless Framework** — for Lambda deployment

## Part 1: Frontend Setup & Build

### Step 1: Install Dependencies

```bash
cd frontend
npm install
```

**What this does:**
- `npm install` reads `package.json`
- Downloads all React dependencies (React, ReactDOM, build tools)
- Creates `node_modules/` folder with thousands of files
- Creates `package-lock.json` (locks specific versions)

### Step 2: Create Environment File

```bash
cp .env.example .env.local
```

Then edit `.env.local`:
```
REACT_APP_API_URL=http://localhost:8000  # For local development
```

Later, for production:
```
REACT_APP_API_URL=https://your-api-gateway-url.com
```

### Step 3: Build for Production

```bash
npm run build
```

**What this does:**
- Bundles all React code into optimized files
- Minifies JavaScript and CSS
- Creates `build/` folder with static files ready for hosting
- Optimizes images and assets

## Part 2: Backend Setup & Deployment

### Step 1: Install Serverless Framework

```bash
npm install -g serverless
```

**What this does:**
- Installs Serverless CLI globally
- Allows you to deploy infrastructure as code
- Manages Lambda functions, API Gateway, environment variables

### Step 2: Configure AWS Credentials

```bash
aws configure
```

Enter:
- AWS Access Key ID
- AWS Secret Access Key
- Default region (us-east-1)
- Default output format (json)

### Step 3: Deploy Backend to Lambda

```bash
cd backend
serverless deploy
```

**What this does:**
1. Reads `serverless.yml` configuration
2. Packages Python code
3. Creates Lambda function
4. Sets up API Gateway
5. Returns API endpoint URL (save this!)

**Output example:**
```
endpoints:
  ANY - https://abc123.execute-api.us-east-1.amazonaws.com/dev/{proxy+}
```

### Step 4: Set Environment Variables

In AWS Lambda console:
1. Go to your function
2. Configuration → Environment variables
3. Add:
   - `TAVILY_API_KEY` = your key
   - `ANTHROPIC_API_KEY` = your key

## Part 3: Deploy Frontend to S3 + CloudFront

### Step 1: Create S3 Bucket

```bash
aws s3 mb s3://kids-activity-finder-yourname --region us-east-1
```

### Step 2: Upload Build to S3

```bash
aws s3 sync frontend/build/ s3://kids-activity-finder-yourname/ --delete
```

**What this does:**
- Uploads all files from `build/` to S3
- `--delete` removes files from S3 that aren't in build/

### Step 3: Create CloudFront Distribution

Go to CloudFront console:
1. Create distribution
2. Origin: your S3 bucket
3. Default root object: `index.html`
4. Allow all HTTP methods
5. Enable caching
6. Create

You'll get a CloudFront URL like: `https://d123abc.cloudfront.net`

### Step 4: Update Frontend API URL

Update API calls to use your API Gateway endpoint:

`.env.production`:
```
REACT_APP_API_URL=https://your-api-gateway-url.com
```

Rebuild and redeploy:
```bash
npm run build
aws s3 sync frontend/build/ s3://kids-activity-finder-yourname/ --delete
```

## Part 4: Testing Deployment

### Test Backend

```bash
curl -X POST https://your-api-gateway-url.com/search \
  -H "Content-Type: application/json" \
  -d '{
    "zip_code": "94102",
    "radius_miles": 10,
    "age_range": "ages 5-8"
  }'
```

### Test Frontend

Visit: `https://your-cloudfront-url.com`

Try a search and verify results appear.

## Cost Estimates (Monthly)

- **Lambda**: ~$1 (includes 1M free requests/month)
- **API Gateway**: ~$3.50 (per 1M requests)
- **S3**: <$1 (minimal storage)
- **CloudFront**: ~$0.085 per GB (plus data transfer)

**Total**: ~$5-10/month for typical usage

## Troubleshooting

**Blank page after deploy:**
- Check browser console for errors (F12)
- Verify `REACT_APP_API_URL` is correct
- Rebuild: `npm run build && aws s3 sync...`

**API returning 403:**
- Check CORS settings in API Gateway
- Verify Lambda has environment variables set
- Check CloudWatch logs in Lambda

**Slow API responses:**
- Increase Lambda memory size (affects CPU)
- Check Tavily API rate limits
- Add CloudFront caching

## Local Development

### Backend

```bash
cd backend
source venv/bin/activate
python -m uvicorn app.main:app --reload
```

Visit: `http://localhost:8000/docs` (interactive API docs!)

### Frontend

```bash
cd frontend
npm start
```

Visit: `http://localhost:3000`

Make changes, see updates instantly (hot reload).

## Continuous Deployment

For automatic deployments when you push to GitHub:

Create `.github/workflows/deploy.yml`:
```yaml
name: Deploy
on:
  push:
    branches: [main]
jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Deploy to AWS
        run: |
          npm install --prefix frontend
          npm run build --prefix frontend
          aws s3 sync frontend/build/ s3://your-bucket --delete
```

## Next Steps

1. Update resume with deployment details
2. Add project link to portfolio
3. Practice explaining architecture in interviews
4. Monitor costs and performance
