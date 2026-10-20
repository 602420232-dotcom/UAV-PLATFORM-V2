import subprocess
import sys

# Run docker to get the full file content
result = subprocess.run(
    ['docker', 'run', '--rm', '--entrypoint', 'sh', 'nacos/nacos-server:v3.2.0', '-c', 'cat /home/nacos/conf/mysql-schema.sql'],
    capture_output=True, text=True
)

if result.returncode != 0:
    print(f"Error: {result.stderr}", file=sys.stderr)
    sys.exit(1)

with open(r'D:\Developer\workplace\py\iteam\trae\uav-platform-v2\scripts\nacos-mysql-schema.sql', 'w', encoding='utf-8') as f:
    f.write(result.stdout)

print(f"Downloaded {len(result.stdout)} bytes")
