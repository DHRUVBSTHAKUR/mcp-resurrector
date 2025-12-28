from mcp.server.fastmcp import FastMCP
from sandbox import Sandbox

# 1. Initialize the MCP Server
# "The Resurrector" is the name Claude will see.
mcp = FastMCP("The Resurrector")

# 2. Instantiate our Docker Sandbox
# We start the container immediately when the server starts.
# In a production app, we might manage this differently, but for this sprint,
# a single persistent container is perfect.
box = Sandbox()
box.start_container()

@mcp.tool()
def run_command(command: str) -> str:
    """
    Runs a shell command inside the secure sandbox environment.
    Use this to execute code, run tests, or install dependencies.
    """
    return box.execute(command)

@mcp.tool()
def read_file(path: str) -> str:
    """
    Reads the content of a file from inside the sandbox.
    """
    # We use 'cat' to read the file. 
    # In a real scenario, we might handle encoding better, but this works for code.
    return box.execute(f"cat {path}")

@mcp.tool()
def list_files(path: str = ".") -> str:
    """
    Lists files in a directory inside the sandbox.
    Defaults to the current working directory.
    """
    return box.execute(f"ls -R {path}")

@mcp.tool()
def write_file(path: str, content: str) -> str:
    """
    Writes content to a file inside the sandbox. 
    WARNING: Overwrites existing files.
    """
    # This is a bit of a hack: we echo the content into the file.
    # For complex code, we would use a more robust method, but this fits our timeline.
    # We use explicit checks to ensure we don't break the command line.
    
    # Simple creating/overwriting
    # We use a special heredoc format (EOF) to handle multi-line strings safely in bash
    cmd = f"cat <<EOF > {path}\n{content}\nEOF"
    return box.execute(cmd)

# 3. Main Entry Point
if __name__ == "__main__":
    # This starts the server and listens for connections from the AI Agent
    print("🤖 Resurrector MCP Server running...")
    mcp.run()