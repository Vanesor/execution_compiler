from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import subprocess
import tempfile
import os
import uuid
import time
import signal
from typing import Optional, Dict, Any
import asyncio
import shutil

app = FastAPI(title="Zenith Code Compiler API", version="1.0.0")

# CORS middleware to allow requests from your main website
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://your-zenith-app.vercel.app",  # Replace with your actual domain
        "https://your-custom-domain.com",     # Add your custom domain if any
        "http://localhost:3000",              # For local development
        "*"  # Remove this in production for security
    ],
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)

class CodeExecutionRequest(BaseModel):
    code: str
    language: str
    input: Optional[str] = ""
    timeout: Optional[int] = 10  # seconds
    testCases: Optional[list] = []  # For running against test cases

class TestCaseResult(BaseModel):
    input: str
    expectedOutput: str
    actualOutput: str
    passed: bool
    executionTime: float

class CodeExecutionResponse(BaseModel):
    success: bool
    output: str
    error: str
    execution_time: float
    memory_used: Optional[int] = None
    testResults: Optional[list[TestCaseResult]] = []  # Test case results

# Language configurations - optimized for Zenith platform
LANGUAGE_CONFIG = {
    "python": {
        "extension": ".py",
        "compile_cmd": None,
        "run_cmd": "python3 {filename}",
        "timeout": 10
    },
    "c": {
        "extension": ".c",
        "compile_cmd": "gcc -o {executable} {filename} -std=c99 -lm -O2",
        "run_cmd": "./{executable}",
        "timeout": 10
    },
    "cpp": {
        "extension": ".cpp",
        "compile_cmd": "g++ -o {executable} {filename} -std=c++17 -O2",
        "run_cmd": "./{executable}",
        "timeout": 10
    },
    "java": {
        "extension": ".java",
        "compile_cmd": "javac {filename}",
        "run_cmd": "java {classname}",
        "timeout": 15
    },
    "javascript": {
        "extension": ".js",
        "compile_cmd": None,
        "run_cmd": "node {filename}",
        "timeout": 10
    }
}

def create_temp_file(code: str, language: str) -> tuple:
    """Create a temporary file with the code"""
    config = LANGUAGE_CONFIG.get(language)
    if not config:
        raise ValueError(f"Unsupported language: {language}")
    
    # Create unique filename
    unique_id = str(uuid.uuid4())[:8]
    
    if language == "java":
        # Java requires specific class name
        class_name = f"Solution{unique_id}"
        code = code.replace("public class Solution", f"public class {class_name}")
        code = code.replace("class Solution", f"class {class_name}")
        filename = f"{class_name}{config['extension']}"
    else:
        filename = f"solution_{unique_id}{config['extension']}"
    
    # Create temporary directory
    temp_dir = tempfile.mkdtemp()
    file_path = os.path.join(temp_dir, filename)
    
    # Write code to file
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(code)
    
    return temp_dir, filename, file_path

async def run_command_with_timeout(cmd: str, input_data: str, timeout: int, cwd: str) -> tuple:
    """Run command with timeout and capture output"""
    try:
        process = await asyncio.create_subprocess_shell(
            cmd,
            stdin=asyncio.subprocess.PIPE,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
            cwd=cwd,
            preexec_fn=os.setsid if os.name != 'nt' else None
        )
        
        start_time = time.time()
        
        try:
            stdout, stderr = await asyncio.wait_for(
                process.communicate(input=input_data.encode() if input_data else None),
                timeout=timeout
            )
            execution_time = time.time() - start_time
            
            return (
                stdout.decode('utf-8', errors='replace'),
                stderr.decode('utf-8', errors='replace'),
                process.returncode,
                execution_time
            )
            
        except asyncio.TimeoutError:
            # Kill the process group
            if os.name != 'nt':
                os.killpg(os.getpgid(process.pid), signal.SIGTERM)
            else:
                process.terminate()
            
            try:
                await process.wait()
            except:
                pass
                
            return "", "Time Limit Exceeded", -1, timeout
            
    except Exception as e:
        return "", f"Execution error: {str(e)}", -1, 0

@app.get("/")
async def root():
    return {
        "message": "Zenith Code Compiler API",
        "status": "running",
        "supported_languages": list(LANGUAGE_CONFIG.keys())
    }

@app.get("/languages")
async def get_supported_languages():
    """Get list of supported programming languages"""
    return {
        "languages": [
            {
                "name": lang,
                "extension": config["extension"],
                "timeout": config["timeout"]
            }
            for lang, config in LANGUAGE_CONFIG.items()
        ]
    }

@app.post("/compile", response_model=CodeExecutionResponse)
async def compile_code(request: CodeExecutionRequest):
    """Compile and execute code with optional test case validation"""
    
    if request.language not in LANGUAGE_CONFIG:
        raise HTTPException(
            status_code=400, 
            detail=f"Unsupported language: {request.language}. Supported: {list(LANGUAGE_CONFIG.keys())}"
        )
    
    config = LANGUAGE_CONFIG[request.language]
    temp_dir = None
    test_results = []
    
    try:
        # Create temporary file
        temp_dir, filename, file_path = create_temp_file(request.code, request.language)
        
        # Compilation step (if needed)
        if config["compile_cmd"]:
            executable_name = filename.rsplit('.', 1)[0]
            
            if request.language == "java":
                class_name = filename.rsplit('.', 1)[0]
                compile_cmd = config["compile_cmd"].format(filename=filename)
                run_cmd = config["run_cmd"].format(classname=class_name)
            else:
                compile_cmd = config["compile_cmd"].format(
                    filename=filename, 
                    executable=executable_name
                )
                run_cmd = config["run_cmd"].format(executable=executable_name)
            
            # Compile
            compile_stdout, compile_stderr, compile_code, compile_time = await run_command_with_timeout(
                compile_cmd, "", 30, temp_dir
            )
            
            if compile_code != 0:
                return CodeExecutionResponse(
                    success=False,
                    output="",
                    error=f"Compilation Error:\n{compile_stderr}",
                    execution_time=compile_time,
                    testResults=[]
                )
        else:
            # No compilation needed
            run_cmd = config["run_cmd"].format(filename=filename)
        
        # If test cases provided, run against each test case
        if request.testCases:
            all_passed = True
            total_execution_time = 0
            
            for i, test_case in enumerate(request.testCases):
                test_input = test_case.get("input", "")
                expected_output = test_case.get("expectedOutput", "").strip()
                
                # Execute with test input
                stdout, stderr, return_code, exec_time = await run_command_with_timeout(
                    run_cmd,
                    test_input,
                    request.timeout or config["timeout"],
                    temp_dir
                )
                
                total_execution_time += exec_time
                actual_output = stdout.strip()
                test_passed = (return_code == 0 and 
                             actual_output == expected_output and 
                             "Time Limit Exceeded" not in stderr)
                
                if not test_passed:
                    all_passed = False
                
                test_results.append(TestCaseResult(
                    input=test_input,
                    expectedOutput=expected_output,
                    actualOutput=actual_output if return_code == 0 else f"Error: {stderr}",
                    passed=test_passed,
                    executionTime=exec_time
                ))
            
            return CodeExecutionResponse(
                success=all_passed,
                output=f"Executed {len(test_results)} test cases. {sum(1 for t in test_results if t.passed)} passed.",
                error="" if all_passed else "Some test cases failed",
                execution_time=total_execution_time,
                testResults=test_results
            )
        
        else:
            # Execute with provided input (or no input)
            stdout, stderr, return_code, execution_time = await run_command_with_timeout(
                run_cmd,
                request.input or "",
                request.timeout or config["timeout"],
                temp_dir
            )
            
            # Determine success
            success = return_code == 0 and "Time Limit Exceeded" not in stderr
            
            return CodeExecutionResponse(
                success=success,
                output=stdout,
                error=stderr,
                execution_time=execution_time,
                testResults=[]
            )
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        return CodeExecutionResponse(
            success=False,
            output="",
            error=f"Internal server error: {str(e)}",
            execution_time=0,
            testResults=[]
        )
    finally:
        # Cleanup
        if temp_dir and os.path.exists(temp_dir):
            try:
                shutil.rmtree(temp_dir)
            except:
                pass

@app.post("/execute", response_model=CodeExecutionResponse)
async def execute_code(request: CodeExecutionRequest):
    """Legacy endpoint - same as compile"""
    return await compile_code(request)

@app.post("/test", response_model=CodeExecutionResponse)
async def test_code(request: CodeExecutionRequest):
    """Test code against provided test cases - alias for compile with test cases"""
    return await compile_code(request)

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "timestamp": time.time()}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app", 
        host="0.0.0.0", 
        port=int(os.environ.get("PORT", 8000)),
        reload=True
    )
