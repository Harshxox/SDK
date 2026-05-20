# intent_extractor.py
import os
import google.generativeai as genai
from dotenv import load_dotenv
from rich.console import Console
from rich.panel import Panel
from rich.syntax import Syntax

# Initialize console for beautiful terminal output
console = Console()

# Load API keys from .env
load_dotenv()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

if not GEMINI_API_KEY or GEMINI_API_KEY == "your_gemini_api_key_here":
    console.print("[bold red]ERROR: Please set your GEMINI_API_KEY in the .env file.[/bold red]")
    exit(1)

# Configure Gemini
genai.configure(api_key=GEMINI_API_KEY)
# Using gemini-2.5-flash for speed during the demo
model = genai.GenerativeModel('gemini-2.5-flash')

def generate_intent_contract(developer_prompt: str) -> str:
    """Uses Gemini to convert a natural language prompt into a YAML Intent Contract."""
    
    system_instruction = """
    You are IntentLock, an AI-security primitive. 
    Convert the developer's request into a strict YAML Intent Contract.
    You MUST output ONLY valid YAML. Do not include markdown formatting like ```yaml.
    
    The YAML must contain:
    - intent_name: A short name for the task
    - allowed_endpoints: List of specific API routes allowed
    - allowed_methods: List of allowed HTTP methods (e.g., POST, GET)
    - database_access: Description of allowed DB actions
    - network_calls_allowed: boolean
    """
    
    full_prompt = f"{system_instruction}\n\nDeveloper Request: {developer_prompt}"
    
    with console.status("[bold cyan]Extracting Intent Contract via Gemini...", spinner="dots"):
        response = model.generate_content(full_prompt)
    
    # Clean up the response in case Gemini adds markdown blocks anyway
    yaml_output = response.text.replace("```yaml", "").replace("```", "").strip()
    return yaml_output

def simulate_armoriq_registration(yaml_contract: str):
    """Mocks the ArmorIQ SDK registerIntent() function for the 90-second demo."""
    
    # In a real app, this would be: armoriq.registerIntent(contract=yaml_contract)
    console.print("\n[bold magenta]ArmorIQ SDK invoked: armoriq.registerIntent()[/bold magenta]")
    
    # Save it locally to simulate immutable storage for the next phase
    with open("registered_intent.yaml", "w") as f:
        f.write(yaml_contract)
    
    console.print("[bold green]✔ Intent Contract cryptographically signed and stored immutably.[/bold green]\n")

if __name__ == "__main__":
    console.print(Panel.fit("[bold white]IntentLock: Phase 2 - Intent Extraction[/bold white]", border_style="cyan"))
    
    # The prompt we will use for the demo
    dev_prompt = "Build a password reset API endpoint at /api/v1/auth/reset-password that takes an email and new password. It should update the database. No other functionality is needed."
    
    console.print(f"[bold yellow]Developer Prompt:[/bold yellow] {dev_prompt}\n")
    
    # 1. Generate the contract
    contract = generate_intent_contract(dev_prompt)
    
    # 2. Display it
    console.print("[bold green]Generated Intent Contract:[/bold green]")
    syntax = Syntax(contract, "yaml", theme="monokai", line_numbers=True)
    console.print(syntax)
    
    # 3. Lock it in via ArmorIQ
    simulate_armoriq_registration(contract)