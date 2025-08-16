#!/usr/bin/env python3
"""
Test script for DaVinci Resolve MCP Server
"""
import json
import subprocess
import sys

def send_request(server_process, request):
    """Send a JSON-RPC request to the server and get response"""
    json_str = json.dumps(request) + '\n'
    server_process.stdin.write(json_str.encode())
    server_process.stdin.flush()
    
    # Read response
    response_line = server_process.stdout.readline()
    if response_line:
        return json.loads(response_line.decode().strip())
    return None

def main():
    # Start the server process
    server_process = subprocess.Popen(
        [sys.executable, 'src/main.py'],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        env={'MCP_DEV_MODE': '1'}
    )
    
    try:
        # Initialize
        init_request = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "initialize",
            "params": {
                "protocolVersion": "2024-11-05",
                "capabilities": {},
                "clientInfo": {"name": "test", "version": "1.0"}
            }
        }
        
        print("Sending initialize request...")
        response = send_request(server_process, init_request)
        print("Initialize response:", json.dumps(response, indent=2))
        
        # Send initialized notification
        initialized_notification = {
            "jsonrpc": "2.0",
            "method": "notifications/initialized",
            "params": {}
        }
        
        print("\nSending initialized notification...")
        # Notifications don't expect responses
        json_str = json.dumps(initialized_notification) + '\n'
        server_process.stdin.write(json_str.encode())
        server_process.stdin.flush()
        
        # List tools
        tools_request = {
            "jsonrpc": "2.0",
            "id": 2,
            "method": "tools/list",
            "params": {}
        }
        
        print("\nSending tools/list request...")
        response = send_request(server_process, tools_request)
        print("Tools response:", json.dumps(response, indent=2))
        
        # Test a simple tool - switch_page
        switch_page_request = {
            "jsonrpc": "2.0",
            "id": 3,
            "method": "tools/call",
            "params": {
                "name": "switch_page",
                "arguments": {
                    "page": "media"
                }
            }
        }
        
        print("\nSending switch_page request...")
        response = send_request(server_process, switch_page_request)
        print("Switch page response:", json.dumps(response, indent=2))
        
    finally:
        server_process.terminate()
        server_process.wait()

if __name__ == "__main__":
    main()
