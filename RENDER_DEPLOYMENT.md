# Render Deployment Guide

This guide will help you deploy the House Price Predictor API to Render using GitHub.

## Prerequisites

1. **GitHub Account** - Your code should be in a GitHub repository
2. **Render Account** - Sign up at [render.com](https://render.com) (free tier available)
3. **Trained Model Files** - The model files should be committed to your repository OR the training script will run during build

## Step-by-Step Deployment

### Option 1: Using render.yaml (Recommended)

1. **Push your code to GitHub**:
   ```bash
   git add .
   git commit -m "Prepare for Render deployment"
   git push origin main
   ```

2. **Connect to Render**:
   - Go to [Render Dashboard](https://dashboard.render.com)
   - Click "New +" → "Blueprint"
   - Connect your GitHub repository
   - Render will automatically detect the `render.yaml` file

3. **Deploy**:
   - Render will automatically:
     - Install dependencies from `requirements.txt`
     - Run `python train_model.py` to train the model
     - Start the API using the command in `render.yaml`

### Option 2: Manual Setup via Render Dashboard

1. **Push your code to GitHub** (make sure all files are committed)

2. **Create a new Web Service**:
   - Go to [Render Dashboard](https://dashboard.render.com)
   - Click "New +" → "Web Service"
   - Connect your GitHub repository

3. **Configure the service**:
   - **Name**: `house-price-predictor-api` (or your preferred name)
   - **Environment**: `Python 3`
   - **Build Command**: 
     ```bash
     pip install -r requirements.txt && python train_model.py
     ```
   - **Start Command**: 
     ```bash
     uvicorn app:app --host 0.0.0.0 --port $PORT
     ```
   - **Plan**: Choose Starter (free) or higher

4. **Environment Variables** (if needed):
   - `PYTHON_VERSION`: `3.11.9`
   - `PORT`: Automatically set by Render (don't override)

5. **Health Check Path**: `/health`

6. **Click "Create Web Service"**

## Important Notes

### Model Training During Build

The build process will:
1. Install all dependencies from `requirements.txt`
2. Run `python train_model.py` to generate model files
3. Start the API server

**Make sure `Case Study 1 Data.xlsx` is in your repository** for the training to work.

### File Structure

Your repository should have:
```
.
├── app.py
├── train_model.py
├── requirements.txt
├── Case Study 1 Data.xlsx  # Required for training
├── render.yaml              # Optional, for automatic setup
├── Procfile                 # Alternative to render.yaml
└── README.md
```

### Port Configuration

The app automatically uses the `PORT` environment variable provided by Render. No manual configuration needed.

## After Deployment

1. **Get your API URL**:
   - Render will provide a URL like: `https://house-price-predictor-api.onrender.com`
   - This is your API base URL

2. **Test the API**:
   ```bash
   # Health check
   curl https://your-app-name.onrender.com/health
   
   # API Documentation
   https://your-app-name.onrender.com/docs
   ```

3. **Test a prediction**:
   ```bash
   curl -X POST https://your-app-name.onrender.com/predict \
     -H "Content-Type: application/json" \
     -d '{
       "Location": "CityA",
       "Size": 2400.0,
       "Bedrooms": 3.0,
       "Bathrooms": 2.0,
       "Year_Built": 2010,
       "Condition": "Good",
       "Type": "Single Family",
       "Date_Sold": "2024-01-15"
     }'
   ```

## Render Free Tier Limitations

- **Spins down after 15 minutes of inactivity**
- **First request after spin-down may take 30-60 seconds** (cold start)
- **512 MB RAM**
- **0.1 CPU**

For production use, consider upgrading to a paid plan.

## Troubleshooting

### Build Fails

1. **Check build logs** in Render dashboard
2. **Verify** `Case Study 1 Data.xlsx` is in the repository
3. **Check** Python version compatibility
4. **Verify** all dependencies in `requirements.txt`

### Model Not Loading

1. **Check** if training completed successfully in build logs
2. **Verify** model files (`*.pkl`) are generated
3. **Check** file paths in `app.py`

### API Not Responding

1. **Check** service logs in Render dashboard
2. **Verify** health check endpoint: `/health`
3. **Check** if service is running (not sleeping)

### Slow First Request

- This is normal on the free tier (cold start)
- Service spins down after 15 minutes of inactivity
- First request wakes it up (takes 30-60 seconds)

## Updating the API

1. **Make changes** to your code
2. **Commit and push** to GitHub:
   ```bash
   git add .
   git commit -m "Update API"
   git push origin main
   ```
3. **Render automatically deploys** the new version

## Custom Domain (Optional)

1. Go to your service settings in Render
2. Click "Custom Domains"
3. Add your domain
4. Follow DNS configuration instructions

## Monitoring

- **Logs**: Available in Render dashboard
- **Metrics**: Basic metrics available on paid plans
- **Alerts**: Configure in service settings

## Support

- Render Documentation: https://render.com/docs
- Render Community: https://community.render.com

---

**Your API will be available at**: `https://your-app-name.onrender.com`

**API Documentation**: `https://your-app-name.onrender.com/docs`

