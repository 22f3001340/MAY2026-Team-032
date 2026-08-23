import subprocess
import os
import re
import ast
import json
import glob
import sys

def extract_string(node):
    if isinstance(node, ast.Constant):
        return str(node.value)
    elif isinstance(node, ast.JoinedStr):
        res = ""
        for v in node.values:
            if isinstance(v, ast.Constant):
                res += str(v.value)
        return res
    return ""

def parse_test_files():
    api_to_source = {}
    test_files = glob.glob('tests/test_*.py')
    for tf in test_files:
        with open(tf, 'r', encoding='utf-8') as f:
            source = f.read()
            tree = ast.parse(source)
            for node in ast.walk(tree):
                if isinstance(node, ast.FunctionDef):
                    func_source = ast.get_source_segment(source, node)
                    for child in ast.walk(node):
                        if isinstance(child, ast.Call) and isinstance(child.func, ast.Name):
                            if child.func.id == 'print_test_result':
                                if child.args:
                                    api_str = extract_string(child.args[0])
                                    if api_str:
                                        api_to_source[api_str] = func_source
                            elif child.func.id == 'print_report':
                                if len(child.args) >= 2:
                                    api_str = extract_string(child.args[0])
                                    method_str = extract_string(child.args[1])
                                    if api_str and method_str:
                                        api_to_source[f"{method_str} {api_str}"] = func_source
    return api_to_source

def run_tests_and_capture():
    print("Running pytest...")
    # Use sys.executable to run pytest in the current virtual environment
    result = subprocess.run([sys.executable, "-m", "pytest", "tests/", "-s"], capture_output=True, text=True)
    print("Pytest finished with return code", result.returncode)
    return result.stdout

def extract_tests_from_stdout(stdout):
    # Split by ==================================================
    parts = re.split(r'={50,}', stdout)
    
    tests = []
    
    for part in parts:
        part = part.strip()
        if not part.startswith('API being tested:'):
            continue
            
        lines = part.split('\n')
        
        # We need to extract the sections correctly because JSON can span multiple lines.
        api = None
        exp_status = ""
        act_status = ""
        inputs_str = ""
        expected_str = ""
        actual_str = ""
        result = None
        
        current_section = None
        
        for line in lines:
            line_str = line.strip()
            if line.startswith('API being tested: '):
                api = line.replace('API being tested: ', '').strip()
                continue
            elif line.startswith('Expected Status: '):
                exp_status = line.replace('Expected Status: ', '').strip()
                continue
            elif line.startswith('Actual Status: '):
                act_status = line.replace('Actual Status: ', '').strip()
                continue
            elif line.startswith('Inputs:'):
                current_section = 'inputs'
                continue
            elif line.startswith('Expected output:'):
                current_section = 'expected'
                continue
            elif line.startswith('Actual Output:'):
                current_section = 'actual'
                continue
            elif line.startswith('Result- '):
                result = line.replace('Result- ', '').strip()
                current_section = None
                continue
            
            if current_section == 'inputs':
                inputs_str += line + '\n'
            elif current_section == 'expected':
                expected_str += line + '\n'
            elif current_section == 'actual':
                actual_str += line + '\n'
                
        # Format the strings properly
        inputs_str = inputs_str.strip()
        expected_str = expected_str.strip()
        actual_str = actual_str.strip()
        
        tests.append({
            'api': api,
            'exp_status': exp_status,
            'act_status': act_status,
            'inputs': inputs_str,
            'expected': expected_str,
            'actual': actual_str,
            'result': result
        })
        
    return tests

def generate_report(tests, api_to_source):
    with open('Milestone_3_Test_Report.md', 'w', encoding='utf-8') as f:
        f.write("# Milestone 3 Test Report\n\n")
        
        f.write("## Section 1: Summary Table\n\n")
        f.write("| Endpoint | Scenario | Input / Params | Expected Output | Actual Output | Exp. Status | Act. Status | Result |\n")
        f.write("|----------|----------|----------------|-----------------|---------------|-------------|-------------|--------|\n")
        
        for t in tests:
            api = t['api']
            # Parse API and Scenario
            match = re.match(r'(.*?)\s*\((.*?)\)', api)
            if match:
                endpoint = match.group(1).strip()
                scenario = match.group(2).strip()
            else:
                endpoint = api
                scenario = ""
            
            exp_status = t['exp_status']
            act_status = t['act_status']
                
            # Inputs parsing
            inputs_display = t['inputs'].replace('\n', '<br>')
            if len(inputs_display) > 50:
                inputs_display = inputs_display[:47] + "..."
                
            # Result formatting
            if str(exp_status) == str(act_status):
                res_status = "Passed"
            else:
                res_status = "Failed"
                
            exp_display = t['expected'].replace('\n', '<br>')
            act_display = t['actual'].replace('\n', '<br>')
            
            f.write(f"| {endpoint} | {scenario} | `{inputs_display}` | `{exp_display}` | `{act_display}` | {exp_status} | {act_status} | {res_status} |\n")
            
        f.write("\n## Section 2: Detailed Breakdown\n\n")
        
        for t in tests:
            api = t['api']
            match = re.match(r'(.*?)\s*\((.*?)\)', api)
            if match:
                endpoint = match.group(1).strip()
                scenario = match.group(2).strip()
                heading = f"### {endpoint} - {scenario}"
            else:
                endpoint = api
                scenario = ""
                heading = f"### {api}"
                
            exp_status = t['exp_status']
            act_status = t['act_status']
                
            if str(exp_status) == str(act_status):
                res_status = "Passed"
            else:
                res_status = "Failed"
            
            source = api_to_source.get(api, "# Source code not found")
            
            f.write(f"{heading}\n")
            f.write(f"**Input**:\n```json\n{t['inputs']}\n```\n\n")
            f.write(f"**Expected Output**:\n```json\n{t['expected']}\n```\n\n")
            f.write(f"**Actual Output**:\n```json\n{t['actual']}\n```\n\n")
            f.write(f"**Result**: {res_status}\n")
            f.write(f"**Status Code**: Expected {exp_status} vs Actual {act_status}\n\n")
            f.write(f"**Pytest Code**:\n```python\n{source}\n```\n\n")

if __name__ == '__main__':
    api_to_source = parse_test_files()
    stdout = run_tests_and_capture()
    tests = extract_tests_from_stdout(stdout)
    generate_report(tests, api_to_source)
    print("Report generated: Milestone_3_Test_Report.md")
