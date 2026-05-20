# verifier.py
import ast
import yaml
import sys
import os

def extract_routes_from_code(filepath):
    """
    Phase 3a: BEHAVIOR EXTRACTOR
    Parses the target Python file (AST) to find defined API endpoints.
    """
    routes = []
    try:
        with open(filepath, "r") as source:
            tree = ast.parse(source.read())
        
        for node in ast.walk(tree):
            # FASTAPI FIX: Check for both standard 'def' AND 'async def'
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                for decorator in node.decorator_list:
                    if isinstance(decorator, ast.Call) and getattr(decorator.func, "attr", None) in ['get', 'post', 'put', 'delete', 'patch']:
                        if decorator.args and isinstance(decorator.args[0], ast.Constant):
                            routes.append(decorator.args[0].value)
    except Exception as e:
        print(f"Error reading AST: {e}")
    
    return routes

def check_for_drift(filepath, contract_path="registered_intent.yaml"):
    """
    Phase 3b: VERIFICATION ENGINE
    Loads the contract and compares it against the extracted AST behavior.
    """
    if not os.path.exists(contract_path):
        print("ERROR: Intent Contract not found. Run intent_extractor.py first.")
        sys.exit(1)

    # 1. Load the signed Intent Contract
    with open(contract_path, "r") as f:
        contract = yaml.safe_load(f)

    allowed_endpoints = contract.get('allowed_endpoints', [])
    if isinstance(allowed_endpoints, str):
        allowed_endpoints = [allowed_endpoints]
        
    # FIX: Don't strip hyphens, just clean up any whitespace
    clean_allowed = [route.strip() for route in allowed_endpoints]

    # 2. Extract actual behavior
    actual_routes = extract_routes_from_code(filepath)

    # 3. Detect Violations
    violations = []
    for route in actual_routes:
        # If the actual route is not in the allowed list, it's a violation
        if not any(allowed in route for allowed in clean_allowed):
            violations.append(route)

    return clean_allowed, actual_routes, violations

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python verifier.py <file_to_check.py>")
        sys.exit(1)
        
    target_file = sys.argv[1]
    
    print(f"\n--- Phase 3: Verifying {target_file} ---")
    
    expected, actual, violations_found = check_for_drift(target_file)
    
    print(f"Expected Routes (from Contract): {expected}")
    print(f"Actual Routes (from AST):        {actual}")
    print("-" * 40)
    
    if violations_found:
        print(f"🚨 VIOLATIONS DETECTED: {violations_found}")
    else:
        print("✅ No violations. Code behavior matches intent.")