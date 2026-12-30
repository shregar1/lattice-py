"""Define agent key behavior for IScript.

Run python -m scripts.agent_key from the repository root.

Class:
    AgentKey: Define agent key behavior for IScript.

Method:
    main() (None): Run the agent key command using the supplied command-line options.

Var:
    None.

Example:
    >>> from scripts.agent_key import AgentKey
    >>> callable(AgentKey.run)
    True
"""

from constants.layer.utility import Utility
from dependencies.utility import UtilityDependency
from scripts.abstraction import IScript


# Makes a key for an agent or for the MCP server. The key is shown once: give it to the MCP
# server and put only the hash in configs/auth/agent/config.json.
class AgentKey(IScript):
    """Define agent key behavior for IScript.

    Attributes:
        None.

    Methods:
        run() (None): Run the agent key operation.

    Example:
        >>> from scripts.agent_key import AgentKey
        >>> callable(AgentKey.run)
        True
    """

    def run(self) -> None:
        """Run the agent key operation.

        Args:
            None.

        Returns:
            None.

        Raises:
            None.
        """
        utility = UtilityDependency(Utility.KEY).resolve()
        key = utility.generate()
        print(f"key       {key}")
        print(f"key_hash  {utility.hash(key)}")


def main() -> None:
    """Run the agent key command using the supplied command-line options.

    Args:
        None.

    Returns:
        None.

    Raises:
        None.
    """
    AgentKey().run()


if __name__ == "__main__":
    main()
