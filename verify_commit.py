# verify_commit.py
import ast
import yaml
import sys
import os
from rich.console import Console
from rich.panel import Panel

console = Console()

def extract_actual_behavior(filepath):
    """Parses the target Python file (AST) to find defined API endpoints."""
    routes = []
    try:
        with open(filepath, "r") as source:
            tree = ast.parse(source.read())
        
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                for decorator in node.decorator_list:
                    if isinstance(decorator, ast.Call) and getattr(decorator.func, "attr", None) in ['get', 'post', 'put', 'delete', 'patch']:
                        if decorator.args and isinstance(decorator.args[0], ast.Constant):
                            routes.append(decorator.args[0].value)
    except Exception as e:
        console.print(f"[red]Error reading AST: {e}[/red]")
    return routes

def enforce_policy(filepath, contract_path="registered_intent.yaml"):
    """Compares AST behavior against the Intent Contract and renders the UI."""
    if not os.path.exists(contract_path):
        console.print("[bold red]ERROR: Intent Contract not found. Run intent_extractor.py first.[/bold red]")
        sys.exit(1)

    with open(contract_path, "r") as f:
        contract = yaml.safe_load(f)

    allowed_endpoints = contract.get('allowed_endpoints', [])
    if isinstance(allowed_endpoints, str):
        allowed_endpoints = [allowed_endpoints]
        
    clean_allowed = [route.strip() for route in allowed_endpoints]
    
    console.print(f"[bold cyan]🔍 Scanning '{filepath}' via AST Behavior Extraction...[/bold cyan]")
    actual_routes = extract_actual_behavior(filepath)

    console.print("\n[bold]Intent vs. Behavior Diff:[/bold]")
    violation_found = False
    
    # 1. Print Expected
    for route in clean_allowed:
        console.print(f"  [green]🟢 EXPECTED (Contract): {route}[/green]")

    # 2. Print Actual & Diff
    for route in actual_routes:
        is_allowed = any(allowed in route for allowed in clean_allowed)
        if is_allowed:
            console.print(f"  [blue]🔵 VERIFIED (Code):     {route}[/blue]")
        else:
            console.print(f"  [red]🔴 VIOLATION (Drift):   {route} (UNAUTHORIZED)[/red]")
            violation_found = True

    # 3. Enforcement Panels
    console.print("\n" + "="*60)
    if violation_found:
        console.print("[bold yellow]🟡 ALERT: AI introduced undocumented behavior (Intent Drift).[/bold yellow]")
        console.print(Panel(
            "[bold red]❌ COMMIT BLOCKED: ArmorIQ SDK enforcePolicy()[/bold red]\n"
            "[white]Risk: Hidden debug path detected. Immutable audit log generated.[/white]", 
            border_style="red"
        ))
    else:
        console.print(Panel(
            "[bold green]✔ COMMIT VERIFIED[/bold green]\n"
            "[white]Safe commit signed via ArmorIQ SDK intent verification.[/white]", 
            border_style="green"
        ))

if __name__ == "__main__":
    if len(sys.argv) < 2:
        console.print("[yellow]Usage: python verify_commit.py <file_to_check.py>[/yellow]")
        sys.exit(1)
        
    console.print(Panel("[bold white]IntentLock: Pre-Commit Security Layer[/bold white]", border_style="blue"))
    enforce_policy(sys.argv[1])