import os

from dotenv import load_dotenv

load_dotenv()


def main() -> None:
    ANTHROPIC_KEY = os.getenv("ANTHROPIC_KEY", None)

    if ANTHROPIC_KEY is None:
        raise ValueError("ANTHROPIC_KEY is not set")


if __name__ == "__main__":
    main()
