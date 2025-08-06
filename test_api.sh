#!/bin/bash

# Test script for the Zenith Code Compiler API

API_URL="http://localhost:8000"

echo "🚀 Testing Zenith Code Compiler API"
echo "=================================="

# Test 1: Health Check
echo "1. Testing health check..."
curl -s "$API_URL/health" | python3 -m json.tool
echo ""

# Test 2: Supported Languages
echo "2. Getting supported languages..."
curl -s "$API_URL/languages" | python3 -m json.tool
echo ""

# Test 3: Python Hello World
echo "3. Testing Python execution..."
curl -s -X POST "$API_URL/compile" \
  -H "Content-Type: application/json" \
  -d '{
    "code": "print(\"Hello from Python!\")",
    "language": "python"
  }' | python3 -m json.tool
echo ""

# Test 4: Python with Input
echo "4. Testing Python with input..."
curl -s -X POST "$API_URL/compile" \
  -H "Content-Type: application/json" \
  -d '{
    "code": "name = input(\"Enter name: \")\nprint(f\"Hello, {name}!\")",
    "language": "python",
    "input": "World"
  }' | python3 -m json.tool
echo ""

# Test 5: C Hello World
echo "5. Testing C compilation and execution..."
curl -s -X POST "$API_URL/compile" \
  -H "Content-Type: application/json" \
  -d '{
    "code": "#include <stdio.h>\nint main() {\n    printf(\"Hello from C!\\n\");\n    return 0;\n}",
    "language": "c"
  }' | python3 -m json.tool
echo ""

# Test 6: C++ Hello World
echo "6. Testing C++ compilation and execution..."
curl -s -X POST "$API_URL/compile" \
  -H "Content-Type: application/json" \
  -d '{
    "code": "#include <iostream>\nusing namespace std;\nint main() {\n    cout << \"Hello from C++!\" << endl;\n    return 0;\n}",
    "language": "cpp"
  }' | python3 -m json.tool
echo ""

# Test 7: Java Hello World
echo "7. Testing Java compilation and execution..."
curl -s -X POST "$API_URL/compile" \
  -H "Content-Type: application/json" \
  -d '{
    "code": "public class Solution {\n    public static void main(String[] args) {\n        System.out.println(\"Hello from Java!\");\n    }\n}",
    "language": "java"
  }' | python3 -m json.tool
echo ""

# Test 8: JavaScript Hello World
echo "8. Testing JavaScript execution..."
curl -s -X POST "$API_URL/compile" \
  -H "Content-Type: application/json" \
  -d '{
    "code": "console.log(\"Hello from JavaScript!\");",
    "language": "javascript"
  }' | python3 -m json.tool
echo ""

# Test 9: Error Handling (Syntax Error)
echo "9. Testing error handling..."
curl -s -X POST "$API_URL/compile" \
  -H "Content-Type: application/json" \
  -d '{
    "code": "print(\"Missing quote)",
    "language": "python"
  }' | python3 -m json.tool
echo ""

# Test 10: Timeout Test
echo "10. Testing timeout handling..."
curl -s -X POST "$API_URL/compile" \
  -H "Content-Type: application/json" \
  -d '{
    "code": "import time\nwhile True:\n    time.sleep(1)",
    "language": "python",
    "timeout": 2
  }' | python3 -m json.tool
echo ""

echo "✅ All tests completed!"
