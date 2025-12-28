import docker
import docker.errors

class Sandbox:
    def __init__(self):
        try:
            self.client = docker.from_env()
            self.container = None
            print("✅ Connected to Docker Desktop.")
        except docker.errors.DockerException as e:
            print(f"❌ Error connecting to Docker. Is Docker Desktop running? \n{e}")
            raise e

    def start_container(self):
        print("⏳ Starting sandbox container...")
        try:
            # 1. Start the empty Alpine Linux container
            self.container = self.client.containers.run(
                "alpine", 
                detach=True, 
                tty=True
            )
            print(f"✅ Container started! ID: {self.container.short_id}")
            
            # 2. INSTALL PYTHON (Critical Fix)
            print("📦 Installing Python inside sandbox (this takes 5s)...")
            self.container.exec_run("apk add --no-cache python3")
            print("✅ Python installed.")
            
        except docker.errors.ImageNotFound:
            print("⬇️  Alpine image not found. Downloading...")
            self.client.images.pull("alpine")
            self.start_container() 

    def execute(self, command):
        if not self.container:
            return "❌ Error: Container is not running."
        
        print(f"👉 Executing: {command}")
        
        # We wrap commands in /bin/sh to support > and << and |
        safe_cmd = command.replace("'", "'\\''")
        wrapped_cmd = f"/bin/sh -c '{safe_cmd}'"

        exec_result = self.container.exec_run(
            wrapped_cmd,
            stdout=True,
            stderr=True,  # Capture errors (like SyntaxErrors)
            demux=False   # Combine them
        )
        
        output = exec_result.output.decode("utf-8", errors="replace").strip()
        
        if output:
            print(f"   (Output: {output[:60]}...)")
        else:
            print("   (⚠️ Warning: Command returned no output)")
            
        return output

    def teardown(self):
        if self.container:
            print("🧹 Cleaning up...")
            self.container.stop()
            self.container.remove()
            print("✅ Container destroyed.")

# --- Test Block ---
if __name__ == "__main__":
    box = Sandbox()
    try:
        box.start_container()
        
        # Test: Verify Python exists now
        print("🧪 Testing Python installation...")
        result = box.execute("python3 --version")
        print(f"🖥️  Python Version: {result}")
        
    finally:
        box.teardown()