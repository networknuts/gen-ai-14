import requests
from mcp.server import MCPServer

mcp = MCPServer("Banking MCP Server")
BANKING_API_URL = "http://127.0.0.1:8081"

# HELPER FUNCTION TO CONNECT TO THE BANKING API
def call_banking_api(method,path,params=None,json=None):
    try:
        response = requests.request(
            method, f"{BANKING_API_URL}{path}", params=params, json=json, timeout=5
        )
        return response.json()
    except Exception as e:
        return {"Error": response.json()}

# MCP TOOL 1 - GET BALANCE

@mcp.tool()
def get_balance(account_id: str):
    """
    Get the balance, currency and account holder information
    for a bank account.
    """
    return call_banking_api("GET",f"/accounts/{account_id}/balance")

mcp.run(transport="streamable-http",json_response=True,port=8082)