# Example client code for integrating with the Zenith Code Compiler API

import requests
import json
from typing import Optional, Dict, Any

class ZenithCompiler:
    """Client for the Zenith Code Compiler API"""
    
    def __init__(self, api_url: str = "http://localhost:8000"):
        self.api_url = api_url.rstrip('/')
    
    def compile_and_run(
        self, 
        code: str, 
        language: str, 
        input_data: Optional[str] = None,
        timeout: Optional[int] = 10
    ) -> Dict[str, Any]:
        """
        Compile and execute code
        
        Args:
            code: Source code to execute
            language: Programming language (python, c, cpp, java, javascript)
            input_data: Optional input for the program
            timeout: Execution timeout in seconds
            
        Returns:
            Dictionary with execution results
        """
        payload = {
            "code": code,
            "language": language,
            "timeout": timeout
        }
        
        if input_data:
            payload["input"] = input_data
        
        try:
            response = requests.post(
                f"{self.api_url}/compile",
                json=payload,
                timeout=timeout + 5  # Add buffer for network delay
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            return {
                "success": False,
                "output": "",
                "error": f"API Error: {str(e)}",
                "execution_time": 0
            }
    
    def get_supported_languages(self) -> Dict[str, Any]:
        """Get list of supported programming languages"""
        try:
            response = requests.get(f"{self.api_url}/languages")
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            return {"error": f"API Error: {str(e)}"}
    
    def health_check(self) -> Dict[str, Any]:
        """Check if the API is healthy"""
        try:
            response = requests.get(f"{self.api_url}/health")
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            return {"error": f"API Error: {str(e)}"}

# Example usage
if __name__ == "__main__":
    # Initialize compiler client
    compiler = ZenithCompiler("https://your-compiler-api.onrender.com")
    
    # Test Python code
    python_code = """
name = input("Enter your name: ")
print(f"Hello, {name}!")
for i in range(3):
    print(f"Count: {i}")
"""
    
    result = compiler.compile_and_run(
        code=python_code,
        language="python",
        input_data="Alice"
    )
    
    print("Python Result:")
    print(f"Success: {result['success']}")
    print(f"Output: {result['output']}")
    if result['error']:
        print(f"Error: {result['error']}")
    print(f"Execution Time: {result['execution_time']:.3f}s")
    print()
    
    # Test C code
    c_code = """
#include <stdio.h>
#include <math.h>

int main() {
    int n;
    printf("Enter a number: ");
    scanf("%d", &n);
    
    int factorial = 1;
    for(int i = 1; i <= n; i++) {
        factorial *= i;
    }
    
    printf("Factorial of %d is %d\\n", n, factorial);
    return 0;
}
"""
    
    result = compiler.compile_and_run(
        code=c_code,
        language="c",
        input_data="5"
    )
    
    print("C Result:")
    print(f"Success: {result['success']}")
    print(f"Output: {result['output']}")
    if result['error']:
        print(f"Error: {result['error']}")
    print(f"Execution Time: {result['execution_time']:.3f}s")
    print()
    
    # Test Java code
    java_code = """
import java.util.Scanner;

public class Solution {
    public static void main(String[] args) {
        Scanner scanner = new Scanner(System.in);
        System.out.print("Enter two numbers: ");
        int a = scanner.nextInt();
        int b = scanner.nextInt();
        
        System.out.println("Sum: " + (a + b));
        System.out.println("Product: " + (a * b));
        
        scanner.close();
    }
}
"""
    
    result = compiler.compile_and_run(
        code=java_code,
        language="java",
        input_data="10 20"
    )
    
    print("Java Result:")
    print(f"Success: {result['success']}")
    print(f"Output: {result['output']}")
    if result['error']:
        print(f"Error: {result['error']}")
    print(f"Execution Time: {result['execution_time']:.3f}s")
    print()
    
    # Get supported languages
    languages = compiler.get_supported_languages()
    print("Supported Languages:")
    print(json.dumps(languages, indent=2))
