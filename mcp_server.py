from mcp.server.fastmcp import FastMCP
from evidence import verify_transaction
server = FastMCP("onchain-evidence")
@server.tool()
def verify_onchain_transaction(tx_hash: str, chain: str = "ethereum") -> dict:
    """Compare supported EVM transaction receipt observations. No signing, no finality proof."""
    return verify_transaction(tx_hash, chain)
if __name__ == "__main__":
    server.run(transport="stdio")
