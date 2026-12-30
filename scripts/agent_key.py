from scripts.abstraction import IScript
from utilities.security.key import KeyUtility


# Makes a key for an agent or for the MCP server. The key is shown once: give it to the MCP
# server and put only the hash in configs/auth/agent/config.json.
class AgentKey(IScript):
    def run(self) -> None:
        utility = KeyUtility()
        key = utility.generate()
        print(f"key       {key}")
        print(f"key_hash  {utility.hash(key)}")


def main() -> None:
    AgentKey().run()


if __name__ == "__main__":
    main()
