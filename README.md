# Zenith Code Compiler API

# Zenith Code Compiler API

A secure, production-ready code compilation and e## 📋 Supported Languages

| Language   | Extension | Compiler/Runtime | Optimizations |
|------------|-----------|------------------|---------------|
| Python     | .py       | Python 3.11      | Built-in      |
| C          | .c        | GCC -O2          | Optimized     |
| C++        | .cpp      | G++ -O2          | Optimized     |
| Java       | .java     | OpenJDK 17       | Standard      |
| JavaScript | .js       | Node.js          | Built-in      |service for the Zenith platform. This FastAPI-based service allows students to submit code in multiple programming languages and receive execution results with test case validation.

## 🚀 Features

- **Multi-Language Support**: Python, C, C++, Java, JavaScript
- **Test Case Validation**: Automatic testing against provided test cases
- **Secure Execution**: Sandboxed environment with timeout protection
- **Docker Ready**: Production-ready containerization
- **Rate Limited**: Built-in protection against abuse
- **RESTful API**: Clean JSON-based endpoints
- **Real-time Results**: Fast compilation and execution (< 10s)
- **Memory Efficient**: Optimized for cloud deployment

## Quick Start

### Option 1: Docker (Recommended for Production)

```bash
# Clone and navigate to the project
cd /path/to/compiler

# Build and run with Docker Compose
docker-compose up -d

# The API will be available at http://localhost:8000
```

### Option 2: Local Development

```bash
# Install Python dependencies
pip install -r requirements.txt

# Run using the start script
./start.sh

# Or manually
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

### Using Docker

```bash
# Build and run with Docker Compose
docker-compose up --build

# Or build and run manually
docker build -t zenith-compiler .
docker run -p 8000:8000 zenith-compiler
```

## API Endpoints

### POST `/compile`
Execute code in supported languages.

**Request Body:**
```http
POST /compile
Content-Type: application/json

{
  "code": "print('Hello, World!')",
  "language": "python",
  "input": "optional input data",
  "timeout": 10,
  "testCases": [
    {
      "input": "test input",
      "expectedOutput": "expected result"
    }
  ]
}
```

**Response:**
```json
{
  "success": true,
  "output": "Hello, World!",
  "error": "",
  "execution_time": 0.234,
  "testResults": [
    {
      "input": "test input",
      "expectedOutput": "expected result",
      "actualOutput": "expected result",
      "passed": true,
      "executionTime": 0.123
    }
  ]
}
```

### GET `/languages`
Get list of supported programming languages.

**Response:**
```json
```json
{
  "languages": [
    {"name": "python", "extension": ".py", "timeout": 10},
    {"name": "c", "extension": ".c", "timeout": 10},
    {"name": "cpp", "extension": ".cpp", "timeout": 10},
    {"name": "java", "extension": ".java", "timeout": 15},
    {"name": "javascript", "extension": ".js", "timeout": 10}
  ]
}
```
```

### GET `/health`
Health check endpoint for monitoring.

## Supported Languages

| Language   | Extension | Compiler/Runtime |
|------------|-----------|------------------|
| Python     | `.py`     | Python 3         |
| C          | `.c`      | GCC              |
| C++        | `.cpp`    | G++              |
| Java       | `.java`   | OpenJDK 17       |
| JavaScript | `.js`     | Node.js          |

## Example Usage

### Python Code
```bash
curl -X POST "http://localhost:8000/compile" \
  -H "Content-Type: application/json" \
  -d '{
    "code": "name = input()\nprint(f\"Hello, {name}!\")",
    "language": "python",
    "input": "World"
  }'
```

### C Code
```bash
curl -X POST "http://localhost:8000/compile" \
  -H "Content-Type: application/json" \
  -d '{
    "code": "#include <stdio.h>\nint main() {\n    printf(\"Hello, World!\\n\");\n    return 0;\n}",
    "language": "c"
  }'
```

### Java Code
```bash
curl -X POST "http://localhost:8000/compile" \
  -H "Content-Type: application/json" \
  -d '{
    "code": "public class Solution {\n    public static void main(String[] args) {\n        System.out.println(\"Hello, World!\");\n    }\n}",
    "language": "java"
  }'
```

## Deploy to Render

1. **Create a new Web Service** on [Render](https://render.com)

2. **Connect your repository** containing this code

3. **Configure the service:**
   - **Environment**: Docker
   - **Region**: Choose your preferred region
   - **Instance Type**: Starter (for testing) or Standard

4. **Environment Variables** (optional):
   ```
   PORT=8000
   ```

5. **Deploy**: Render will automatically build and deploy your service

6. **Access your API**: Your service will be available at `https://your-service-name.onrender.com`

## Integration with Your Website

### JavaScript/TypeScript Example

```typescript
const compileCode = async (code: string, language: string, input?: string) => {
  const response = await fetch('https://your-compiler-api.onrender.com/compile', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      code,
      language,
      input: input || '',
      timeout: 10
    })
  });
  
  const result = await response.json();
  return result;
};

// Usage
const result = await compileCode(
  'print("Hello from Python!")', 
  'python'
);
console.log(result.output); // "Hello from Python!"
```

### React Integration

```tsx
import { useState } from 'react';

const CodeEditor = () => {
  const [code, setCode] = useState('');
  const [language, setLanguage] = useState('python');
  const [output, setOutput] = useState('');
  const [loading, setLoading] = useState(false);

  const executeCode = async () => {
    setLoading(true);
    try {
      const response = await fetch('https://your-compiler-api.onrender.com/compile', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ code, language })
      });
      
      const result = await response.json();
      setOutput(result.success ? result.output : result.error);
    } catch (error) {
      setOutput('Error: ' + error.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div>
      <select value={language} onChange={(e) => setLanguage(e.target.value)}>
        <option value="python">Python</option>
        <option value="c">C</option>
        <option value="cpp">C++</option>
        <option value="java">Java</option>
        <option value="javascript">JavaScript</option>
      </select>
      
      <textarea
        value={code}
        onChange={(e) => setCode(e.target.value)}
        placeholder="Enter your code here..."
      />
      
      <button onClick={executeCode} disabled={loading}>
        {loading ? 'Running...' : 'Run Code'}
      </button>
      
      <pre>{output}</pre>
    </div>
  );
};
```

## Security Features

- **Sandboxed Execution**: Code runs in isolated temporary directories
- **Timeout Protection**: Automatic termination of long-running processes
- **Resource Limits**: Memory and CPU usage monitoring
- **Input Validation**: Sanitized code input and language validation
- **Process Cleanup**: Automatic cleanup of temporary files and processes

## Performance

- **Fast Startup**: Optimized Docker image with pre-installed compilers
- **Concurrent Execution**: Async processing for multiple requests
- **Memory Efficient**: Automatic cleanup of temporary resources
- **Scalable**: Stateless design for horizontal scaling

## Monitoring

The API includes built-in monitoring endpoints:

- `/health` - Basic health check
- `/` - Service status and supported languages
- `/languages` - Available programming languages

## Troubleshooting

### Common Issues

1. **Compilation Errors**: Check the error field in the response
2. **Timeout Issues**: Increase the timeout value or optimize your code
3. **Memory Issues**: Use smaller input data or simpler algorithms
4. **Language Not Supported**: Check `/languages` endpoint for supported languages

### Development Tips

1. **Test locally first** before deploying
2. **Use appropriate timeouts** for different types of problems
3. **Handle errors gracefully** in your frontend
4. **Monitor resource usage** in production

## License

MIT License - feel free to use and modify for your projects.

## Support

For issues and questions, please create an issue in the repository or contact the development team.
