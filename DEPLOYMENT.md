# Zenith Code Compiler API - Render Deployment Guide

This guide will help you deploy the Zenith Code Compiler API to Render.com for your club's coding assignment system.

## 🚀 Quick Deploy to Render

### Option 1: Deploy with Docker (Recommended)

1. **Push to GitHub**
   ```bash
   # Initialize git repository if not already done
   git init
   git add .
   git commit -m "Initial commit: Zenith Code Compiler API"
   git branch -M main
   git remote add origin https://github.com/YOUR_USERNAME/zenith-compiler.git
   git push -u origin main
   ```

2. **Create Render Service**
   - Go to [Render Dashboard](https://dashboard.render.com)
   - Click "New +" → "Web Service"
   - Connect your GitHub repository
   - Select the repository containing this compiler code

3. **Configure Service Settings**
   ```yaml
   Name: zenith-code-compiler
   Environment: Docker
   Region: Choose closest to your users
   Branch: main
   Dockerfile Path: ./Dockerfile
   
   Instance Type: Starter ($7/month) or Professional ($25/month)
   ```

4. **Environment Variables** (Optional)
   ```
   PORT=8000
   PYTHONUNBUFFERED=1
   ```

5. **Deploy**
   - Click "Create Web Service"
   - Wait for build and deployment (5-10 minutes)
   - Your API will be available at: `https://zenith-code-compiler.onrender.com`

### Option 2: Deploy with Node.js

If you prefer the Node.js implementation:

1. **Service Configuration**
   ```yaml
   Name: zenith-compiler-node
   Environment: Node
   Build Command: npm install
   Start Command: npm start
   Node Version: 18
   ```

2. **Environment Variables**
   ```
   NODE_ENV=production
   PORT=8000
   ```

## 🔧 Integration with Your Zenith App

### 1. Update Environment Variables

In your main Zenith project, add to `.env.local`:

```env
# Compiler Service URL (replace with your actual Render URL)
NEXT_PUBLIC_COMPILER_API_URL=https://zenith-code-compiler.onrender.com
```

### 2. Update CodeEditor Component

Replace the mock execution in your `CodeEditor.tsx`:

```tsx
// Replace this mock implementation:
const handleRun = async () => {
  setIsRunning(true);
  setOutput('');
  setError('');
  
  try {
    // Simulate code execution - replace with actual API call
    await new Promise(resolve => setTimeout(resolve, 2000));
    setOutput('Code executed successfully!\nOutput: Hello, World!');
    onRun(code, selectedLanguage);
  } catch (err) {
    setError('Execution failed: ' + (err as Error).message);
  } finally {
    setIsRunning(false);
  }
};

// With this real implementation:
const handleRun = async () => {
  setIsRunning(true);
  setOutput('');
  setError('');
  
  try {
    const response = await fetch(`${process.env.NEXT_PUBLIC_COMPILER_API_URL}/compile`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        code,
        language: selectedLanguage,
        input: '', // Add input field if needed
        testCases: question.testCases || []
      })
    });
    
    const result = await response.json();
    
    if (result.success) {
      setOutput(result.output);
      if (result.testResults && result.testResults.length > 0) {
        // Handle test case results
        const passedTests = result.testResults.filter(t => t.passed).length;
        setOutput(prev => `${prev}\n\nTest Results: ${passedTests}/${result.testResults.length} passed`);
      }
    } else {
      setError(result.error);
    }
    
    onRun(code, selectedLanguage);
  } catch (err) {
    setError('Execution failed: ' + (err as Error).message);
  } finally {
    setIsRunning(false);
  }
};
```

### 3. Update Assignment Results API

In your `results/route.ts`, replace the mock test case execution:

```typescript
// Replace the mock test case checking:
} else if (question.type === 'coding') {
  // For coding questions, check test cases
  const testCases = JSON.parse(question.test_cases || '[]');
  const testCaseResults = testCases.map((testCase: any) => {
    // In a real implementation, you would execute the code and check outputs
    // For now, we'll simulate this
    const passed = Math.random() > 0.3; // Simulate test case results
    return {
      id: testCase.id,
      input: testCase.input,
      expectedOutput: testCase.expectedOutput,
      actualOutput: passed ? testCase.expectedOutput : 'Error or wrong output',
      passed
    };
  });

// With this real implementation:
} else if (question.type === 'coding') {
  // For coding questions, execute code against test cases
  const testCases = JSON.parse(question.test_cases || '[]');
  let testCaseResults = [];
  
  try {
    const response = await fetch(`${process.env.COMPILER_API_URL}/compile`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        code: userAnswer,
        language: question.codeLanguage || 'python',
        testCases: testCases.map(tc => ({
          input: tc.input,
          expectedOutput: tc.expectedOutput
        }))
      })
    });
    
    const result = await response.json();
    testCaseResults = result.testResults || [];
  } catch (error) {
    console.error('Code execution failed:', error);
    testCaseResults = testCases.map(tc => ({
      id: tc.id,
      input: tc.input,
      expectedOutput: tc.expectedOutput,
      actualOutput: 'Execution service unavailable',
      passed: false
    }));
  }
```

## 🔒 Security Configuration

### Production CORS Settings

Update the CORS configuration in your deployed API:

```python
# In main.py, update CORS middleware:
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://your-zenith-app.vercel.app",  # Your main app domain
        "https://your-custom-domain.com",      # Custom domain if any
        "http://localhost:3000"                # For local development
    ],
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)
```

### Rate Limiting

The API includes built-in rate limiting:
- 100 requests per 15 minutes per IP
- Adjustable in the code if needed

## 📊 Monitoring

### Health Checks

Render automatically monitors your service using the health endpoint:
- `GET /health` - Returns service status
- Automatic restarts if unhealthy

### Logs

View logs in Render Dashboard:
- Real-time log streaming
- Error tracking and debugging
- Performance monitoring

## 🧪 Testing Your Deployment

### 1. Test API Endpoints

```bash
# Replace with your actual Render URL
API_URL="https://zenith-code-compiler.onrender.com"

# Test health
curl $API_URL/health

# Test supported languages
curl $API_URL/languages

# Test code execution
curl -X POST $API_URL/compile \
  -H "Content-Type: application/json" \
  -d '{
    "code": "print(\"Hello from Render!\")",
    "language": "python"
  }'
```

### 2. Test from Your Frontend

Update your test client to use the production URL:

```javascript
// Test in browser console
const testCompiler = async () => {
  const response = await fetch('https://zenith-code-compiler.onrender.com/compile', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      code: 'console.log("Hello from Zenith!");',
      language: 'javascript'
    })
  });
  
  const result = await response.json();
  console.log(result);
};

testCompiler();
```

## 🔄 Updating Your Deployment

### Automatic Deployments

Render automatically redeploys when you push to your main branch:

```bash
# Make changes to your code
git add .
git commit -m "Update compiler service"
git push origin main

# Render will automatically rebuild and deploy
```

### Manual Deployments

In Render Dashboard:
1. Go to your service
2. Click "Manual Deploy"
3. Select "Deploy latest commit"

## 💰 Cost Optimization

### Starter Plan ($7/month)
- Good for development and small clubs
- 512MB RAM, 0.1 CPU cores
- Free SSL certificate
- 100GB bandwidth

### Professional Plan ($25/month)
- Better for production use
- 2GB RAM, 1 CPU core
- Higher performance and reliability
- 1TB bandwidth

### Free Tier Limitations
- Render has a free tier with limitations:
  - Service spins down after 15 minutes of inactivity
  - Cold start delays (30+ seconds)
  - Not recommended for production

## 🚨 Troubleshooting

### Common Issues

1. **Build Failures**
   - Check Dockerfile syntax
   - Verify all dependencies in requirements.txt
   - Check build logs in Render Dashboard

2. **Runtime Errors**
   - Check application logs
   - Verify environment variables
   - Test locally first

3. **Slow Response Times**
   - Cold start issue (free tier)
   - Upgrade to paid plan
   - Implement keep-alive requests

### Debug Commands

```bash
# Local testing with Docker
docker build -t zenith-compiler .
docker run -p 8000:8000 zenith-compiler

# Check health
curl http://localhost:8000/health
```

## 📈 Next Steps

1. **Deploy to Render** using this guide
2. **Update your Zenith app** to use the new API
3. **Test thoroughly** with real coding assignments
4. **Monitor performance** and adjust as needed
5. **Scale up** if needed based on usage

Your Zenith Code Compiler API is now ready for production use! 🎉
